"""Ρώτα τη διάλεξη: a student asks a question; the answer comes ONLY from this lecture, with its sources.

1. Retrieval (no model, no new dependency): the lecture is cut into passages (caption windows of ~25 s, slide/notes
   blocks) and ranked with BM25 over Greek stems (lessons.stem: accents folded, one ending dropped).
2. The local model (Krikri via Ollama) gets the top passages, numbered, and must answer in plain Greek, citing
   [n] after every sentence, or say it is not in the lecture.
3. Code checks the answer, the same way ClearNotes guards check a rewrite: every sentence cites a passage that was
   given; every number, Latin term, acronym and formula in the answer appears in the passages it cites. One retry
   with the exact problem; if it still fails the student gets the passages themselves, never an unchecked answer.
4. No model (Ollama off, slow, error): the passages are returned as "what the lecture says" (extractive), so the
   feature still helps offline and never pretends.
Nothing leaves the computer: the model is on 127.0.0.1.
"""
from __future__ import annotations

import math
import re
import time
from collections import Counter
from dataclasses import dataclass, field

from .greek import norm, split_sentences
from .guards import _NUMBER, _present, clean_model_text, protected_items
from .lessons import STOP, _WORD, _fold, stem

WINDOW_SECONDS = 25.0
TOP_K = 6
CUE_SLOTS = 2           # of the TOP_K passages, places kept for the best moments of the lecture itself
MAX_PASSAGE_CHARS = 700
NOT_FOUND = "Δεν το βρίσκω σε αυτή τη διάλεξη ή στις σημειώσεις της."
# Owner: "the LLM should answer anything". When the lecture's files have nothing on the question (or the
# lecture has no files), the local model answers in general, always LABELLED as not coming from the lecture.
GENERAL_NOTE = "Γενική απάντηση από το τοπικό μοντέλο: δεν βρέθηκε στη διάλεξη ή στα αρχεία της, γι' αυτό έλεγξέ τη."
GENERAL_SYSTEM = ("Είσαι βοηθός μελέτης για φοιτητές πανεπιστημίου. Απάντησε στα ελληνικά, σύντομα και καθαρά "
                  "(έως 5 προτάσεις), με απλή γλώσσα. Αν δεν ξέρεις κάτι με σιγουριά, πες το. Μην επινοείς πηγές, "
                  "αριθμούς ή ονόματα.")


@dataclass
class Passage:
    n: int                          # 1-based number shown to the model and the student
    kind: str                       # "cue" (captions, has start/end) | "block" (notes)
    ref: str                        # block_id, or "t<start>" for captions
    text: str
    start: float | None = None
    end: float | None = None
    material: str = ""
    score: float = 0.0
    boost: float = 1.0

    def public(self) -> dict:
        d = {"n": self.n, "kind": self.kind, "ref": self.ref, "text": self.text, "score": round(self.score, 3)}
        if self.kind == "cue":
            d |= {"start": self.start, "end": self.end}
        if self.material:
            d["material"] = self.material
        return d


@dataclass
class Answer:
    answer: str
    mode: str                       # "answer" (checked model answer) | "passages" (no checked answer) | "none"
    citations: list[dict] = field(default_factory=list)
    note: str = ""                  # why we fell back, in plain Greek
    ms: int = 0

    def public(self) -> dict:
        return {"answer": self.answer, "mode": self.mode, "citations": self.citations, "note": self.note,
                "ms": self.ms}


# ---------------------------------------------------------------------------------------------- retrieval

# Question words and verbs every question has: they say what is asked, not what it is about.
QUESTION = {"ποιοσ", "ποια", "ποιο", "ποιοι", "ποιεσ", "ποιον", "ποιων", "ποιου", "ποιασ", "πωσ", "ποτε", "γιατι",
            "ποσοσ", "ποση", "ποσο", "ποσοι", "ποσεσ", "ποσα", "εχει", "εχουν", "ειναι", "κανει", "κανουν", "σημαινει",
            "εννοουμε", "εξηγησε", "εξηγηστε", "τελικα", "δηλαδη", "μπορεισ", "μπορω", "θελω",
            # how a question is framed ("πώς βρίσκουμε…", "τι είπε…"), not what it is about
            "βρισκουμε", "βρισκω", "βρισκεισ", "βρισκει", "βρισκουν", "λεμε", "λεει", "ειπε", "ειπαμε", "γινεται",
            "γινονται", "κανουμε", "κανω", "υπαρχει", "υπαρχουν", "διδασκων", "διδασκουσα", "διαλεξη", "μαθημα"}
PRIMARY_BOOST = 1.3     # a passage from the deck this lecture is about (lessons.material_match) counts a bit more
DEF_BOOST = 1.6         # «Τι είναι Χ;»: a passage that DEFINES Χ (λέγεται, ονομάζεται, ορισμός…) counts more
_DEF_Q = re.compile(r"^\s*(?:τι|ποιο|ποια|ποιοσ)\s+(?:ειναι|σημαινει|λεμε|ονομαζουμε|εννοουμε|λεγεται|καλειται)\s+"
                    r"(?:(?:ο|η|το|οι|τα|ενα|μια|ενασ)\s+)?([^\s,;.?]+)")
_DEF_CUE = re.compile(r"λεγεται|λεγονται|ονομαζεται|ονομαζονται|καλειται|καλουνται|οριζεται|οριζουμε|ορισμοσ|"
                      r"δηλαδη|ειναι ενα|ειναι μια|ειναι το συνολο")
_DANGLING = re.compile(r"^\W*(?:αν |οταν |και )?(?:αυτοσ|αυτη|αυτο|αυτοι|αυτεσ|αυτα|αυτον|αυτησ|αυτου|αυτων)\b")


def focus_term(question: str) -> str | None:
    """«Τι είναι η βάση ενός διανυσματικού χώρου;» → stem of «βάση»: the thing a definition question asks about."""
    m = _DEF_Q.match(_fold(question or ""))
    if not m or len(m.group(1)) < 3 or m.group(1) in STOP or m.group(1) in QUESTION or m.group(1) in ("οτι", "οταν", "πωσ"):
        return None                       # «Τι σημαίνει ότι…»: a clause, not a term
    return stem(m.group(1))


def terms(text: str) -> list[str]:
    out = []
    for w in _WORD.findall(text or ""):
        f = _fold(w)
        if len(f) >= 3 and f not in STOP and w.lower() not in STOP and f not in QUESTION:
            out.append(stem(f))
    out += [m.group().replace(",", ".") for m in _NUMBER.finditer(text or "")]
    return out


def passages(cues: list[dict], blocks: list[dict], titles: dict[str, str] | None = None,
             primary: set[str] | frozenset = frozenset()) -> list[Passage]:
    """Caption windows (consecutive cues up to ~25 s) and notes blocks, each as one passage. Blocks of the
    `primary` materials (this lecture's own deck) get PRIMARY_BOOST."""
    out: list[Passage] = []
    cur: list[dict] = []
    for c in cues:
        if cur and (c["end"] - cur[0]["start"] > WINDOW_SECONDS):
            out.append(_cue_passage(cur))
            cur = []
        cur.append(c)
    if cur:
        out.append(_cue_passage(cur))
    seen: set[str] = set()
    for b in blocks:
        text = (b.get("text") or "").strip()
        key = norm(text)
        if len(text) >= 25 and key not in seen:          # the same slide text repeated: one passage
            seen.add(key)
            out.append(Passage(0, "block", b["block_id"], text[:MAX_PASSAGE_CHARS],
                               material=(titles or {}).get(b.get("material", ""), ""),
                               boost=PRIMARY_BOOST if b.get("material") in primary else 1.0))
    return out


def _cue_passage(cs: list[dict]) -> Passage:
    text = " ".join(c["text"].strip() for c in cs)[:MAX_PASSAGE_CHARS]
    return Passage(0, "cue", f"t{cs[0]['start']:.1f}", text, start=cs[0]["start"], end=cs[-1]["end"])


class Index:
    """BM25 (k1 1.4, b 0.75) over passage stems."""

    def __init__(self, items: list[Passage]):
        self.items = items
        self.docs = [Counter(terms(p.text)) for p in items]
        self.len = [sum(d.values()) or 1 for d in self.docs]
        self.avg = (sum(self.len) / len(self.len)) if self.len else 1.0
        df: Counter = Counter()
        for d in self.docs:
            df.update(d.keys())
        n = len(items)
        self.idf = {t: math.log(1 + (n - k + 0.5) / (k + 0.5)) for t, k in df.items()}

    def search(self, question: str, k: int = TOP_K) -> list[Passage]:
        q = set(terms(question))
        if not q:
            return []
        focus = focus_term(question)
        scored = []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in q:
                f = d.get(t)
                if f:
                    s += self.idf[t] * f * 2.4 / (f + 1.4 * (0.25 + 0.75 * self.len[i] / self.avg))
            s *= self.items[i].boost
            if s > 0 and focus and focus in d and _DEF_CUE.search(_fold(self.items[i].text)):
                s *= DEF_BOOST
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: -x[0])
        best = scored[0][0] if scored else 0
        good = [(s, i) for s, i in scored if s >= 0.25 * best]      # far weaker than the best: noise, not evidence
        top = good[:k]
        # Slides are denser than speech and win on score; a lecture tool should still point to the moment the
        # lecturer explains it. Up to CUE_SLOTS of the k places go to the best caption windows that qualify.
        # Caption windows are long (~25 s of speech) and BM25 length normalisation ranks them under short slide
        # lines, so they are judged against each other: strong among the captions, and not negligible overall.
        all_cues = [x for x in scored if self.items[x[1]].kind == "cue"]
        best_cue = all_cues[0][0] if all_cues else 0
        cues = [x for x in all_cues if x[0] >= 0.5 * best_cue and x[0] >= 0.1 * best][:CUE_SLOTS]
        missing = [x for x in cues if x not in top]
        if missing:
            others = [x for x in top if self.items[x[1]].kind != "cue"]
            keep = [x for x in top if x not in others[len(others) - len(missing):]] if len(others) >= len(missing) else top
            top = sorted(keep + missing, key=lambda x: -x[0])[:k]
        return [Passage(n, self.items[i].kind, self.items[i].ref, self.items[i].text, self.items[i].start,
                        self.items[i].end, self.items[i].material, s) for n, (s, i) in enumerate(top, start=1)]


# ---------------------------------------------------------------------------------------------- answering

SYSTEM = (
    "Είσαι βοηθός μελέτης για φοιτητές με ανάγκες προσβασιμότητας. Απαντάς ΜΟΝΟ από τα αποσπάσματα της διάλεξης "
    "που σου δίνονται, ποτέ από δικές σου γνώσεις. Γράφεις σε απλά, σύντομα ελληνικά: 1 έως 4 προτάσεις. "
    "Μετά από ΚΑΘΕ πρόταση βάζεις σε αγκύλες τον αριθμό του αποσπάσματος από όπου προέρχεται, π.χ. [2]. "
    "Αριθμούς, τύπους, ονόματα και ξένους όρους τους αντιγράφεις ακριβώς όπως είναι στα αποσπάσματα. "
    f"Αν η απάντηση δεν υπάρχει στα αποσπάσματα, γράφεις ακριβώς: «{NOT_FOUND}»"
)
_CITE = re.compile(r"\[(\d{1,2})(?:\s*,\s*(\d{1,2}))*\]")


def _prompt(question: str, ps: list[Passage], feedback: str = "") -> str:
    lines = ["Αποσπάσματα της διάλεξης:"]
    for p in ps:
        where = f"(στο {fmt_time(p.start)})" if p.kind == "cue" else f"(σημειώσεις{': ' + p.material if p.material else ''})"
        lines.append(f"[{p.n}] {where} {p.text}")
    lines += ["", f"Ερώτηση φοιτητή: {question.strip()}"]
    if feedback:
        lines += ["", f"Η προηγούμενη απάντησή σου απορρίφθηκε: {feedback}. Διόρθωσέ το."]
    return "\n".join(lines)


def fmt_time(t: float | None) -> str:
    if t is None:
        return ""
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if t >= 3600 else f"{t // 60}:{t % 60:02d}"


def cited(sentence: str) -> set[int]:
    return {int(x) for m in _CITE.finditer(sentence) for x in re.findall(r"\d{1,2}", m.group())}


MIN_SUPPORT = 0.5       # share of a sentence's content words that must appear in the passages it cites


_VERB_END = ("ουμε", "ουνε", "ουν", "ετε", "εισ", "ει", "ω", "ουσ", "ων", "εσ", "οσ", "α", "η", "ο", "ε", "ι")


def _support_keys(text: str) -> set[str]:
    """Looser than retrieval: person/number endings off, first 4 letters ("θέσουμε"/"θέσω" -> θεσ, "θέλουμε"/"θέλω"
    -> θελ). Strictness lives in the protected-item check; this one only asks "is it about the same thing?"."""
    out = set()
    for w in _WORD.findall(text or ""):
        f = _fold(w)
        if len(f) < 3 or f in STOP or w.lower() in STOP or f in QUESTION:
            continue
        for e in _VERB_END:
            if f.endswith(e) and len(f) - len(e) >= 3:
                f = f[: -len(e)]
                break
        out.add(f[:4])
    return out


def support(sentence: str, source: str) -> float:
    """How much of the sentence the cited text supports: share of its content words found there (1.0 if none)."""
    mine = _support_keys(_CITE.sub(" ", sentence))
    if not mine:
        return 1.0
    return len(mine & _support_keys(source)) / len(mine)


def relevance_problem(question: str, shown: str) -> str:
    """Code check on top of grounding: a grounded answer can still miss the question. Measured: «Τι είναι η
    βάση…;» was answered with the definition of dimension; «Πώς ελέγχω…» began «Αν αυτός…» (what?)."""
    f = focus_term(question)
    if f and f not in {stem(_fold(w)) for w in _WORD.findall(shown)}:
        return "η απάντηση δεν εξηγεί αυτό που ρωτήθηκε (λείπει ο όρος της ερώτησης)"
    if _DANGLING.match(_fold(shown)):
        return "η απάντηση ξεκινά με αντωνυμία (αυτός/αυτό…) χωρίς να λέει σε τι αναφέρεται"
    return ""


def check_answer(answer: str, ps: list[Passage]) -> tuple[bool, str, set[int], str, int]:
    """Code, not AI: the guard every answer must pass. Returns (ok, problem in Greek, cited passage numbers,
    the answer that is shown, how many sentences were left out).

    Hard failures reject the whole answer (the model gets one retry): a citation of a passage that was not given,
    a number / Latin term / acronym / formula that is not in the passages the sentence cites, a sentence with no
    source at all. A sentence whose words the cited passages do not support (a paraphrase that says something
    else) is left out, and the student is told; if nothing supported is left, the answer is rejected."""
    nf = norm(NOT_FOUND)[:30]
    by_n = {p.n: p for p in ps}
    sents = [s.strip() for s in split_sentences(answer) if re.search(r"[^\W\d_]", s)]
    sents = [s for s in sents if nf not in norm(s)]           # "not found" for a PART of the question
    if not sents:
        return (True, "", set(), NOT_FOUND, 0) if nf in norm(answer) else (False, "κενή απάντηση", set(), "", 0)
    used: set[int] = set()
    kept: list[str] = []
    dropped = 0
    group: list[str] = []          # sentences waiting for a citation (models often cite once, at the end)
    for s in sents:
        group.append(s)
        refs = cited(s)
        if not refs:
            continue
        bad = refs - by_n.keys()
        if bad:
            return False, f"παραπέμπει σε απόσπασμα που δεν υπάρχει ([{min(bad)}])", used, "", 0
        src = " ".join(by_n[n].text for n in refs)
        src_norm = norm(src)
        src_numbers = {m.group().replace(",", ".") for m in _NUMBER.finditer(src)}
        src_tight = re.sub(r"\s+", "", src_norm)
        for g in group:
            for item in protected_items(_CITE.sub(" ", g)):
                # a bracket or list marker stuck to a term ("V)" from "…χώρου V) …", "1)") is punctuation, not part of it
                # (a correct definition of «βάση» was refused over «V)»)
                bare = item.strip("()[]{}.,;:· ")
                if bare != item and (bare.isdigit() or len(bare) <= 2):
                    item = bare
                if not item:
                    continue
                tight = re.sub(r"\s+", "", norm(item)).strip("()[]{}")
                # a formula may differ only in spaces ("Ax=b" vs "Ax = b"); symbols and operators must match
                if not _present(item, src_norm, src_numbers) and not (len(tight) >= 3 and tight in src_tight):
                    return False, f"το «{item}» δεν υπάρχει στα αποσπάσματα που αναφέρει", used, "", 0
        for g in group:
            if support(g, src) >= MIN_SUPPORT:
                kept.append(g)
                used |= refs
            else:
                dropped += 1
        group = []
    if group:
        return False, f"η πρόταση «{group[0][:60]}» δεν λέει από ποιο απόσπασμα προέρχεται", used, "", 0
    if not kept:
        return False, "οι προτάσεις δεν στηρίζονται στα αποσπάσματα που αναφέρουν", set(), "", dropped
    shown = " ".join(kept)
    if dropped:     # the first sentence was left out: don't start the answer with «Επίσης, …» pointing at nothing
        shown = re.sub(r"^(?:Επίσης|Επιπλέον|Ακόμα|Ακόμη|Επομένως|Άρα)\s*,?\s*", "", shown)
        shown = shown[:1].upper() + shown[1:]
    return True, "", used, shown, dropped


def answer(question: str, index: Index, llm=None, *, k: int = TOP_K) -> Answer:
    t0 = time.time()
    question = (question or "").strip()[:500]
    ps = index.search(question, k)
    if not ps:
        if llm is not None and question:
            try:
                txt = (llm.chat(GENERAL_SYSTEM, question, temperature=0.3, tag="ask-general") or "").strip()
            except Exception:
                txt = ""
            if txt:
                return Answer(txt[:2000], "general", note=GENERAL_NOTE, ms=int((time.time() - t0) * 1000))
        return Answer(NOT_FOUND, "none", note="Καμία σχετική φράση στη διάλεξη ή στις σημειώσεις.",
                      ms=int((time.time() - t0) * 1000))
    if llm is None:
        return Answer("", "passages", [p.public() for p in ps],
                      "Το τοπικό μοντέλο δεν τρέχει: αυτά λέει η διάλεξη για την ερώτησή σου.",
                      int((time.time() - t0) * 1000))
    feedback, last_problem = "", ""
    for _ in range(2):
        try:
            raw = llm.chat(SYSTEM, _prompt(question, ps, feedback), temperature=0.1, tag="ask")
        except Exception:
            return Answer("", "passages", [p.public() for p in ps],
                          "Το τοπικό μοντέλο δεν απάντησε: αυτά λέει η διάλεξη για την ερώτησή σου.",
                          int((time.time() - t0) * 1000))
        text = clean_model_text(raw).replace("\n", " ").strip()
        ok, problem, used, shown, dropped = check_answer(text, ps)
        if ok and used:
            problem = relevance_problem(question, shown)
            ok = not problem
        if ok:
            if not used:                          # the model honestly said it's not in the lecture
                return Answer(NOT_FOUND, "none", [p.public() for p in ps[:3]],
                              "Το μοντέλο δεν βρήκε απάντηση στα σχετικά σημεία· δες τα παρακάτω.",
                              int((time.time() - t0) * 1000))
            note = (f"{'Παραλείφθηκε μία πρόταση' if dropped == 1 else f'Παραλείφθηκαν {dropped} προτάσεις'} "
                    "της απάντησης που δεν στηριζόταν στη διάλεξη.") if dropped else ""
            return Answer(shown, "answer", [p.public() for p in ps if p.n in used], note,
                          int((time.time() - t0) * 1000))
        feedback = last_problem = problem
    return Answer("", "passages", [p.public() for p in ps],
                  f"Η απάντηση του μοντέλου δεν πέρασε τον έλεγχο ({last_problem}): αυτά λέει η διάλεξη.",
                  int((time.time() - t0) * 1000))
