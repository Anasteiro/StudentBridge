"""The adapter: takes a Document and a Profile, fills in the adapted wording, section key points and glossaries.

With a language model: each block is rewritten, checked by guards.py, retried once with feedback, and kept as
the original if it still fails. Without one: rule-based changes only (one sentence per line, long sentences cut
at safe points), so the tool always produces something useful - just more conservative.
"""
from __future__ import annotations

import json
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Callable, Protocol

from . import greek, lexicon
from .formulas import PLACEHOLDER_RULE, mask_formulas, unmask_formulas
from .guards import check_rewrite, clean_model_text, grounded
from .model import Block, Document, Section
from .profiles import ALT_PROMPT, EXPLAIN_PROMPT, GLOSSARY_PROMPT, PROMPT_VERSION, SUMMARY_PROMPT, Profile

log = logging.getLogger("unibridge.adapter")

MIN_WORDS_TO_REWRITE = 9        # short lines (slide bullets) are usually already simple


class LLM(Protocol):
    def chat(self, system: str, user: str, *, as_json: bool = False, temperature: float = 0.2,
             images: list[str] | None = None, model: str | None = None, tag: str = "") -> str: ...


class Cancelled(Exception):
    pass


@dataclass
class Report:
    mode: str = "rules"                     # "ai" or "rules"
    blocks_total: int = 0
    rewritten_ai: int = 0
    rewritten_rules: int = 0
    kept_original: int = 0
    guard_notes: list[str] = field(default_factory=list)
    images_described: int = 0
    images_missing: int = 0
    before: dict = field(default_factory=dict)
    after: dict = field(default_factory=dict)
    events: list[dict] = field(default_factory=list)     # every AI decision, for the quality page


ProgressFn = Callable[[int, int, str], None]


class Adapter:
    def __init__(self, llm: LLM | None, *, vision_model: str = "", should_stop: Callable[[], bool] = lambda: False,
                 parallel: int = 1):
        self.llm, self.vision_model, self.should_stop = llm, vision_model, should_stop
        self.parallel = max(1, parallel)
        self._rep_lock = threading.Lock()

    # ------------------------------------------------------------------ public
    def adapt(self, doc: Document, profile: Profile, progress: ProgressFn | None = None) -> Report:
        rep = Report(mode="ai" if self.llm else "rules")
        steps = self._plan(doc, profile)
        rep.blocks_total = sum(1 for kind, *_ in steps if kind == "block")
        orig_text = "\n".join(b.plain() for b in doc.blocks() if b.kind in ("paragraph", "list", "notes")
                              and not b.literal)
        rep.before = greek.readability(orig_text)
        rep.before["rare_pct"] = lexicon.rare_pct(orig_text)
        done = [0]
        lock = threading.Lock()

        def run(step):
            kind, sec, block = step
            if self.should_stop():
                raise Cancelled()
            try:
                if kind == "block":
                    self._block(block, sec, profile, rep)
                elif kind == "summary":
                    self._summary(sec)
                elif kind == "glossary":
                    self._glossary(sec)
                elif kind == "image":
                    self._image(block, sec, rep)
            except Cancelled:
                raise
            except Exception as e:      # one bad block must never sink the whole document
                log.exception("step %s failed", kind)
                if block is not None:
                    block.adapt_status, block.adapt_note = "kept", f"σφάλμα: {e.__class__.__name__}"
            with lock:
                done[0] += 1
                if progress:
                    progress(done[0], len(steps), _label(kind, sec))

        if progress:
            progress(0, len(steps), "Ξεκινά")
        # Paragraphs first (in parallel if the model server allows), then the per-section extras.
        blocks = [st for st in steps if st[0] == "block"]
        extras = [st for st in steps if st[0] != "block"]
        for group in (blocks, extras):
            if self.parallel > 1 and len(group) > 1:
                with ThreadPoolExecutor(max_workers=self.parallel) as pool:
                    for fut in [pool.submit(run, st) for st in group]:
                        fut.result()
            else:
                for st in group:
                    run(st)
        if progress:
            progress(len(steps), len(steps), "Ολοκληρώθηκε")
        rep.images_missing = sum(1 for b in doc.blocks() if b.kind == "image" and b.alt_status == "missing")
        after_text = "\n".join(_shown_text(b) for b in doc.blocks() if b.kind in ("paragraph", "list", "notes")
                               and not b.literal)
        rep.after = greek.readability(after_text)
        rep.after["rare_pct"] = lexicon.rare_pct(after_text)
        return rep

    def explain(self, text: str, context: str = "") -> str | None:
        """«Εξήγησέ μου»: a short, simple explanation of a selected passage. None if it fails the checks."""
        if not self.llm or not text.strip():
            return None
        raw = self.llm.chat(EXPLAIN_PROMPT, f"Θέμα: {context}\n\nΚομμάτι:\n{text[:1500]}", tag=f"{PROMPT_VERSION}:explain")
        out = clean_model_text(raw)
        if not out or greek.greek_ratio(out) < 0.5 or not grounded(out, text + " " + context):
            return None
        return out

    # ------------------------------------------------------------------ planning
    def _plan(self, doc: Document, profile: Profile):
        steps = []
        for sec in doc.sections:
            if profile.rewrite:
                for b in sec.blocks:
                    if b.kind in ("paragraph", "list", "notes") and not b.literal:
                        steps.append(("block", sec, b))
            if self.llm and profile.summary and _section_words(sec) >= 40:
                steps.append(("summary", sec, None))
            if self.llm and profile.glossary and lexicon.rare_words(_section_text(sec)):
                steps.append(("glossary", sec, None))
            if self.llm and self.vision_model and profile.describe_images:
                for b in sec.blocks:
                    if b.kind == "image" and b.image and b.alt_status in ("missing", "draft"):
                        steps.append(("image", sec, b))
        return steps

    # ------------------------------------------------------------------ blocks
    def _block(self, b: Block, sec: Section, profile: Profile, rep: Report) -> None:
        if b.kind == "list":
            self._list(b, sec, profile, rep)
            return
        text = b.text
        n_words = len(greek.words(text))
        # Turning a paragraph into points only pays off for real paragraphs.
        if n_words < (20 if profile.rewrite == "bullets" else MIN_WORDS_TO_REWRITE):
            b.adapt_status = "skipped"
            return
        if not self.llm:
            self._rules(b, profile, rep)
            return
        result, note = self._rewrite(text, sec.title, profile)
        self._event(rep, profile, "rewrite", "kept" if result is None else "accepted", note)
        if result is None:
            b.adapt_status, b.adapt_note = "kept", note
            with self._rep_lock:
                rep.kept_original += 1
                rep.guard_notes.append(f"{sec.title}: {note}")
            return
        lines = [ln for ln in result.splitlines() if ln.strip()]
        if greek.norm(" ".join(lines)) == greek.norm(text):
            b.adapt_status = "skipped"      # the model changed nothing: don't label it as an AI adaptation
            return
        if profile.rewrite == "bullets" and len(lines) >= 2:
            b.adapted_items = dedupe_points(lines)
        else:
            b.adapted_text = "\n".join(lines)
        b.adapt_status = "ai"
        with self._rep_lock:
            rep.rewritten_ai += 1

    def _event(self, rep: Report, profile: Profile, kind: str, outcome: str, note: str = "") -> None:
        with self._rep_lock:
            rep.events.append({"profile": profile.id, "kind": kind, "outcome": outcome, "note": note[:300]})

    def _list(self, b: Block, sec: Section, profile: Profile, rep: Report) -> None:
        long_items = [it for it in b.items if len(greek.words(it)) >= MIN_WORDS_TO_REWRITE + 3]
        if not long_items:
            b.adapt_status = "skipped"
            return
        new_items: list[str] = []
        changed = kept = 0
        for it in b.items:
            prefix = it[: len(it) - len(it.lstrip("– "))]
            body = it[len(prefix):]
            from .readers import is_literal
            if len(greek.words(body)) < MIN_WORDS_TO_REWRITE + 3 or is_literal(body):
                new_items.append(it)
                continue
            if not self.llm:
                new_items.append(prefix + " ".join(greek.rule_simplify(body)))
                changed += 1
                continue
            p = profile if profile.rewrite != "bullets" else _as_sentences(profile)
            result, note = self._rewrite(body, sec.title, p)
            self._event(rep, profile, "rewrite-item", "kept" if result is None else "accepted", note)
            if result is None:
                new_items.append(it)
                kept += 1
                rep.guard_notes.append(f"{sec.title}: {note}")
            else:
                new_items.append(prefix + " ".join(result.splitlines()))
                changed += 1
        if changed:
            b.adapted_items = new_items
            b.adapt_status = "ai" if self.llm else "rules"
            if self.llm:
                rep.rewritten_ai += 1
            else:
                rep.rewritten_rules += 1
        else:
            b.adapt_status = "kept"
            rep.kept_original += 1
        if kept:
            b.adapt_note = f"{kept} σημεία κράτησαν το πρωτότυπο (έλεγχος ακρίβειας)"

    def _rules(self, b: Block, profile: Profile, rep: Report) -> None:
        parts = greek.rule_simplify(b.text)
        if profile.rewrite == "bullets" and len(parts) >= 2:
            b.adapted_items = parts
        elif len(parts) >= 2:
            b.adapted_text = "\n".join(parts)
        else:
            b.adapt_status = "skipped"
            return
        b.adapt_status = "rules"
        rep.rewritten_rules += 1

    protect_formulas = True     # review R1-2: formulas are cut out before rewriting and put back byte-identical

    def _rewrite(self, text: str, context: str, profile: Profile) -> tuple[str | None, str]:
        if self.protect_formulas:
            masked, spans = mask_formulas(text)
            if spans:
                out, note = self._rewrite_masked(text, masked, spans, context, profile)
                if out is not None:
                    return out, note
                # The model lost a placeholder or a guard refused: one more chance the old way (also fully guarded).
                out2, note2 = self._rewrite_plain(text, context, profile)
                return (out2, note2) if out2 is not None else (None, note)
        return self._rewrite_plain(text, context, profile)

    def _rewrite_masked(self, text: str, masked: str, spans: list[str], context: str,
                        profile: Profile) -> tuple[str | None, str]:
        """Only the Greek prose is rewritten; every formula span stays a placeholder (@1@…) the model must keep, then
        goes back exactly as written. The usual guards then check the restored text against the original."""
        system = profile.system_prompt() + "\n" + PLACEHOLDER_RULE
        user = f"Θέμα ενότητας: {context}\n\nΚείμενο:\n{masked}"
        growth = 3.2 if profile.rewrite == "easy" else 2.2
        last_note = ""
        for attempt in range(2):
            raw = self.llm.chat(system, user, tag=f"{PROMPT_VERSION}:{profile.id}:rewrite-masked:{attempt}")
            out = clean_model_text(raw)
            restored, problem = unmask_formulas(out, spans)
            if problem:
                last_note = problem
                user = (f"Θέμα ενότητας: {context}\n\nΠροσοχή: {problem} Κάθε @αριθμός@ πρέπει να εμφανίζεται "
                        f"ακριβώς μία φορά.\n\nΚείμενο:\n{masked}")
                continue
            verdict = check_rewrite(text, restored, max_growth=growth)
            if verdict.ok:
                return restored, ""
            last_note = verdict.note()
            user = (f"Θέμα ενότητας: {context}\n\nΠροσοχή: " + " ".join(verdict.problems[:3]) +
                    f"\n\nΚείμενο:\n{masked}")
        return None, "Κρατήθηκε το πρωτότυπο (" + last_note + ")"

    def _rewrite_plain(self, text: str, context: str, profile: Profile) -> tuple[str | None, str]:
        system = profile.system_prompt()
        user = f"Θέμα ενότητας: {context}\n\nΚείμενο:\n{text}"
        growth = 3.2 if profile.rewrite == "easy" else 2.2
        last_note = ""
        for attempt in range(2):
            raw = self.llm.chat(system, user, tag=f"{PROMPT_VERSION}:{profile.id}:rewrite:{attempt}")
            out = clean_model_text(raw)
            verdict = check_rewrite(text, out, max_growth=growth)
            if verdict.ok:
                return out, ""
            last_note = verdict.note()
            fix = []
            if verdict.missing:
                fix.append("Η προηγούμενη απάντηση έχασε αυτά, που ΠΡΕΠΕΙ να υπάρχουν αυτούσια: "
                           + ", ".join(verdict.missing[:10]))
            fix.extend(verdict.problems)
            user = (f"Θέμα ενότητας: {context}\n\nΠροσοχή: " + " ".join(fix) +
                    f"\n\nΚείμενο:\n{text}")
        return None, "Κρατήθηκε το πρωτότυπο (" + last_note + ")"

    # ------------------------------------------------------------------ section extras
    def _summary(self, sec: Section) -> None:
        source = _section_text(sec)
        data = self._json(SUMMARY_PROMPT, f"Ενότητα: {sec.title}\n\n{source}", "summary")
        points = [clean_model_text(p) for p in (data.get("points") or []) if isinstance(p, str)]
        # A key point must be short and may only use facts (numbers, terms) that are in the section.
        sec.summary = [p for p in points if p and len(greek.words(p)) <= 30
                       and grounded(p, source + " " + sec.title)][:3]

    def _glossary(self, sec: Section) -> None:
        source = _section_text(sec)
        candidates = lexicon.rare_words(source)[:12]
        if not candidates:
            return
        data = self._json(GLOSSARY_PROMPT, "Υποψήφιες λέξεις (διάλεξε ΜΟΝΟ από αυτές): " + ", ".join(candidates)
                          + "\n\nΚείμενο:\n" + source, "glossary")
        out, seen = [], set()
        src_norm = greek.norm(source)
        allowed = {greek.norm(c) for c in candidates}
        for t in data.get("terms") or []:
            if not isinstance(t, dict):
                continue
            term, expl = str(t.get("term", "")).strip(), clean_model_text(str(t.get("explanation", "")))
            if not term or not expl or greek.norm(term) in seen:
                continue
            # The term must really be in the text, and the explanation may not bring in numbers/terms from nowhere
            # (except the term itself).
            if greek.norm(term) not in allowed or greek.norm(term) not in src_norm or not grounded(expl.replace(term, ""), source):
                continue
            seen.add(greek.norm(term))
            out.append((term, expl))
        sec.glossary = out[:5]

    def _image(self, b: Block, sec: Section, rep: Report) -> None:
        b64 = b.image.split(",", 1)[1] if "," in b.image else ""
        if not b64 or b.image.startswith("data:image/svg"):
            return
        prompt = ALT_PROMPT.replace("{context}", sec.title)
        raw = self.llm.chat(prompt, "Περίγραψε την εικόνα.", images=[b64], model=self.vision_model,
                            tag=f"{PROMPT_VERSION}:alt")
        text = clean_model_text(raw).replace("\n", " ")
        if not text:
            return
        if "ΔΙΑΚΟΣΜΗΤΙΚΗ" in text.upper():
            b.alt, b.alt_status = "", "decorative"
        elif greek.greek_ratio(text) >= 0.5:
            b.alt, b.alt_status = text[:400], "draft"
            rep.images_described += 1

    def _json(self, system: str, user: str, tag: str) -> dict:
        raw = self.llm.chat(system, user, as_json=True, tag=f"{PROMPT_VERSION}:{tag}")
        try:
            data = json.loads(raw)
            return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}


# ---------------------------------------------------------------------- helpers

def _as_sentences(profile: Profile) -> Profile:
    from .profiles import PROFILES
    return PROFILES["dyslexia"] if profile.rewrite == "bullets" else profile


def _section_text(sec: Section) -> str:
    return "\n".join(b.plain() for b in sec.blocks if b.kind in ("heading", "paragraph", "list", "notes", "table"))


def _section_words(sec: Section) -> int:
    return len(greek.words(_section_text(sec)))


def _shown_text(b: Block) -> str:
    if b.adapted_items:
        return "\n".join(b.adapted_items)
    if b.adapted_text:
        return b.adapted_text
    return b.plain()


def _label(kind: str, sec: Section) -> str:
    return {"block": "Προσαρμογή κειμένου", "summary": "Βασικά σημεία", "glossary": "Εξήγηση όρων",
            "image": "Περιγραφή εικόνας"}[kind] + f" · {sec.title}"


def dedupe_points(lines: list[str]) -> list[str]:
    """Drop a bullet that only repeats an earlier one (seen with Krikri: 6 points from 3 sentences, two restated).
    A point goes only if >= 70 % of its content words are already in ONE earlier kept point and every number,
    term and formula it carries is already shown, so nothing the guard protected can disappear."""
    from .guards import protected_items
    from .lessons import content_words
    kept: list[str] = []
    for ln in lines:
        mine = content_words(ln)
        shown = greek.norm(" ".join(kept))
        items_shown = all(greek.norm(it) in shown for it in protected_items(ln))
        repeat = mine and any(len(mine & content_words(k)) >= 0.7 * len(mine) for k in kept)
        if repeat and items_shown:
            continue
        kept.append(ln)
    return kept
