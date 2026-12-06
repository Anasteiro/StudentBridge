"""Renderer: Document (+ profile + report) -> one self-contained, accessible HTML page.

The page works offline, from a file, with no server: the student can keep it, open it on a phone, or the
department can put it on eClass. Fonts with Greek letters are embedded (the well-known dyslexia fonts have no
Greek), and reader controls are built in: font, spacing, colours, ruler, focus mode, hard-word highlighting,
read aloud in Greek sentence by sentence. Choices are remembered on the reader's device.
"""
from __future__ import annotations

import base64
import html
import json
import re
from datetime import datetime
from functools import lru_cache
from pathlib import Path

from . import greek, lexicon
from .adapter import Report
from .config import ROOT
from .model import Block, Document, Section
from .profiles import Profile

ASSETS = Path(__file__).parent / "assets"
FONTS = ROOT / "web" / "fonts"
E = html.escape

STATUS_TEXT = {
    "ai": "Προσαρμογή με τοπικό μοντέλο AI, ελεγμένη αυτόματα για αριθμούς, όρους, αρνήσεις και δύσκολες λέξεις",
    "rules": "Προσαρμογή με κανόνες (χωρίς AI): ίδιες λέξεις, μικρότερες προτάσεις",
}

# family key -> (CSS family name, [(file stem, weight)])
FONT_FILES = {
    "noto": ("UB Noto Sans", [("noto-sans", 400), ("noto-sans", 700)]),
    "didact": ("UB Didact Gothic", [("didact-gothic", 400)]),
    "commissioner": ("UB Commissioner", [("commissioner", 400), ("commissioner", 700)]),
    "fira": ("UB Fira Sans", [("fira-sans", 400), ("fira-sans", 700)]),
    "mono": ("UB Fira Mono", [("fira-mono", 400)]),
}
_MATH = set("=≤≥<>∑∏∫√^∈∉∀∃→⇒⇔↔⊆⊂⊇∪∩¬∧∨≡≠≈∞∆∂{}[]|")
_WORD = re.compile(r"([^\W\d_]+)")


@lru_cache(maxsize=1)
def font_faces() -> str:
    """@font-face rules with the font files embedded (≈300 KB), so the page looks the same everywhere."""
    out = []
    for family, files in FONT_FILES.values():
        for stem, weight in files:
            for subset, rng in (("greek", "U+0370-03FF,U+1F00-1FFF"),
                                ("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+2000-206F,U+20AC,U+2122")):
                f = FONTS / f"{stem}-{subset}-{weight}-normal.woff2"
                if not f.exists():
                    continue
                b64 = base64.b64encode(f.read_bytes()).decode()
                out.append(f"@font-face{{font-family:'{family}';font-style:normal;font-weight:{weight};"
                           f"font-display:swap;src:url(data:font/woff2;base64,{b64}) format('woff2');"
                           f"unicode-range:{rng}}}")
    return "\n".join(out)


def render(doc: Document, profile: Profile, report: Report | None = None, *, served: bool = False,
           job_id: str = "", features: dict | None = None, partial: tuple[int, int] | None = None) -> str:
    css = (ASSETS / "reader.css").read_text(encoding="utf-8")
    js = (ASSETS / "reader_tts.js").read_text(encoding="utf-8") + "\n" + (ASSETS / "reader.js").read_text(encoding="utf-8")
    feats = features or {}
    cfg = {"profile": profile.id, "style": profile.style, "served": served, "job": job_id,
           "explain": bool(served and feats.get("explain")), "tts": bool(served and feats.get("tts"))}
    toc = "".join(f'<li><a href="#s{i}">{E(s.title or f"Ενότητα {i + 1}")}</a></li>'
                  for i, s in enumerate(doc.sections))
    body = "".join(_section(s, i) for i, s in enumerate(doc.sections))
    warnings = "".join(f"<li>{E(w)}</li>" for w in doc.warnings)
    progress = ""
    if partial:
        progress = (f'<p class="partial" role="status">Η προσαρμογή συνεχίζεται ({partial[0]}/{partial[1]}). '
                    f'Ό,τι δεν έχει προσαρμοστεί ακόμα φαίνεται στο πρωτότυπο.</p>')
    return f"""<!DOCTYPE html>
<html lang="el">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="generator" content="StudentBridge ClearNotes">
<title>{E(doc.title)} · {E(profile.name)}</title>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns="http://www.w3.org/2000/svg" viewBox="7.4 7.4 49.2 49.2" role="img" aria-label="StudentBridge"%3E%3Crect x="7.4" y="7.4" width="49.2" height="49.2" rx="10.5" fill="%231264d8"/%3E%3Ccircle cx="32" cy="21.7" r="4.4" fill="%23fdc312"/%3E%3Cpath fill="%23fff" d="M10.5 37.5h4.8C19.6 31 25 27.5 32 27.5s12.4 3.5 16.7 10h4.8v4h-9.2v-2a5.3 5.3 0 0 0-10.6 0v2h-3.4v-2a5.3 5.3 0 0 0-10.6 0v2h-9.2z"/%3E%3C/svg%3E">
<style>{font_faces()}
{css}</style>
</head>
<body>
<a class="skip" href="#content">Μετάβαση στο περιεχόμενο</a>
<header class="doc-head">
  <p class="eyebrow">StudentBridge · ClearNotes · {E(profile.name)}</p>
  <h1>{E(doc.title)}</h1>
  <p class="meta">Πηγή: {E(doc.source_name)} · {datetime.now():%d/%m/%Y}</p>
  {progress}
  {_notice(profile, report)}
  {f'<div class="warn" role="note"><ul>{warnings}</ul></div>' if warnings else ''}
</header>
{_toolbar(cfg)}
<div class="layout">
<nav class="toc" aria-label="Περιεχόμενα"><h2 class="toc-title">Περιεχόμενα</h2><ol>{toc}</ol></nav>
<main id="content" tabindex="-1">
{body}
<nav class="focus-nav" aria-label="Πλοήγηση ενοτήτων" hidden>
  <button type="button" data-act="prev">← Προηγούμενη</button>
  <span class="focus-pos" aria-live="polite"></span>
  <button type="button" data-act="next">Επόμενη →</button>
</nav>
</main>
</div>
<div class="ruler" aria-hidden="true" hidden></div>
<button type="button" class="explain-fab" hidden>Εξήγησέ μου</button>
<div class="explain-box" role="dialog" aria-labelledby="ex-title" hidden>
  <p id="ex-title" class="box-title">Εξήγηση</p>
  <p class="ex-text" aria-live="polite"></p>
  <p class="ai-tag">Εξήγηση από AI · ελέγξτε την με το πρωτότυπο</p>
  <button type="button" class="ex-close">Κλείσιμο</button>
</div>
<footer class="doc-foot"><p>Δημιουργήθηκε με το StudentBridge · ClearNotes, σε αυτόν τον υπολογιστή. Το πρωτότυπο κάθε κομματιού είναι ένα κλικ μακριά,
στο «Πρωτότυπο». Αν κάτι δεν είναι σωστό, ισχύει το πρωτότυπο υλικό του μαθήματος.</p></footer>
<script>window.UB = {json.dumps(cfg)};</script>
<script>{js}</script>
</body>
</html>"""


def _notice(profile: Profile, rep: Report | None) -> str:
    if not profile.rewrite or rep is None:
        return ""
    status = STATUS_TEXT["ai" if rep.mode == "ai" else "rules"]
    b, a = rep.before or {}, rep.after or {}
    numbers = ""
    if b.get("words") and a.get("words"):
        numbers = (f"<li>Λέξεις ανά πρόταση: {b['words_per_sentence']} → {a['words_per_sentence']}</li>"
                   f"<li>Σπάνιες λέξεις: {b.get('rare_pct', 0)}% → {a.get('rare_pct', 0)}%</li>")
        if "passive_pct" in b and "passive_pct" in a:
            numbers += (f"<li>Παθητικά ρήματα: {b['passive_pct']}% → {a['passive_pct']}%</li>"
                        f"<li>Προτάσεις μέσα σε κάθε περίοδο: {b['clauses_per_sentence']} → {a['clauses_per_sentence']}</li>")
    kept = f"<li>Κρατήθηκε το πρωτότυπο σε {rep.kept_original} σημεία, επειδή ο έλεγχος ακρίβειας δεν πέρασε</li>" \
        if rep.kept_original else ""
    return f"""<details class="notice">
<summary>{E(status)}</summary>
<ul>{numbers}{kept}
<li>Δίπλα σε κάθε προσαρμοσμένο κομμάτι υπάρχει το «Πρωτότυπο».</li></ul>
</details>"""


def _toolbar(cfg: dict) -> str:
    explain = ('<button type="button" data-act="explain">Εξήγησε την επιλογή</button>' if cfg["explain"] else "")
    return f"""<section class="toolbar" aria-label="Ρυθμίσεις ανάγνωσης">
<div class="tts" role="group" aria-label="Ανάγνωση φωναχτά">
  <button type="button" class="tts-main" data-tts="play" data-state="idle">Ανάγνωση φωναχτά</button>
  <button type="button" data-tts="stop" disabled>Διακοπή</button>
  <span class="tts-nav">
    <button type="button" data-tts="prev-sec" disabled title="Αρχή ενότητας / προηγούμενη ενότητα" aria-label="Προηγούμενη ενότητα">⏮</button>
    <button type="button" data-tts="prev" disabled title="Προηγούμενη πρόταση" aria-label="Προηγούμενη πρόταση">‹</button>
    <button type="button" data-tts="next" disabled title="Επόμενη πρόταση" aria-label="Επόμενη πρόταση">›</button>
    <button type="button" data-tts="next-sec" disabled title="Επόμενη ενότητα" aria-label="Επόμενη ενότητα">⏭</button>
  </span>
  <label class="tts-rate">Ταχύτητα <input type="range" min="0.6" max="1.8" step="0.1" value="1" data-tts="rate">
    <output data-tts="rate-out">1,0×</output></label>
  <label class="tts-voice">Φωνή <select data-tts="voice"></select></label>
  <progress data-tts="progress" max="1" value="0" aria-label="Πρόοδος ανάγνωσης" hidden></progress>
  <span class="tts-pos" data-tts="pos" aria-live="off"></span>
  <span class="tts-msg" role="status"></span>
  <details class="tts-help" hidden><summary>Πώς προσθέτω ελληνική φωνή;</summary><p></p></details>
</div>
<details class="tools">
<summary>Ρυθμίσεις ανάγνωσης</summary>
<div class="tool-grid">
  <label>Γραμματοσειρά
    <select data-set="font">
      <option value="didact">Didact Gothic (απλά σχήματα)</option>
      <option value="noto">Noto Sans</option>
      <option value="commissioner">Commissioner</option>
      <option value="fira">Fira Sans</option>
      <option value="verdana">Verdana (του υπολογιστή)</option>
      <option value="serif">Με πατούρες</option>
      <option value="mono">Σταθερού πλάτους</option>
    </select></label>
  <label>Μέγεθος <input type="range" min="14" max="36" step="1" data-set="size"></label>
  <label>Διάστιχο <input type="range" min="1.2" max="2.6" step="0.1" data-set="line"></label>
  <label>Απόσταση γραμμάτων <input type="range" min="0" max="0.2" step="0.01" data-set="letter"></label>
  <label>Απόσταση λέξεων <input type="range" min="0" max="0.5" step="0.02" data-set="word"></label>
  <label>Πλάτος κειμένου <input type="range" min="35" max="95" step="5" data-set="width"></label>
  <label>Χρώματα
    <select data-set="theme">
      <option value="light">Ανοιχτά</option><option value="cream">Κρεμ</option>
      <option value="dark">Σκούρα</option><option value="contrast">Υψηλή αντίθεση</option>
    </select></label>
  <label class="check"><input type="checkbox" data-set="ruler"> Χάρακας ανάγνωσης</label>
  <label class="check"><input type="checkbox" data-set="focus"> Μία ενότητα τη φορά</label>
  <label class="check"><input type="checkbox" data-set="rare"> Επισήμανση δύσκολων λέξεων</label>
  <label class="check"><input type="checkbox" data-set="orig"> Δείξε παντού το πρωτότυπο</label>
</div>
<div class="tool-row">{explain}<button type="button" class="reset" data-act="reset">Επαναφορά ρυθμίσεων</button></div>
</details>
</section>"""


# ---------------------------------------------------------------------- text with highlights

def _rich(text: str, gloss: dict[str, str]) -> str:
    """Escape text; mark formulas, glossary terms (with an explanation readers can open) and rare words."""
    out = []
    for chunk in re.split(r"(\s+)", text):
        if not chunk or chunk.isspace():
            out.append(chunk)
            continue
        if any(c in _MATH for c in chunk) and len(chunk) <= 40:
            core = chunk.rstrip(".,;:·")                      # sentence punctuation stays outside the formula
            out.append(f'<span class="math">{E(core)}</span>{E(chunk[len(core):])}')
            continue
        for part in _WORD.split(chunk):
            if not part:
                continue
            if _WORD.fullmatch(part):
                key = greek.norm(part)
                if key in gloss:
                    out.append(f'<span class="gl" tabindex="0">{E(part)}<span class="tip"> (εξήγηση: '
                               f'{E(gloss[key])})</span></span>')
                elif lexicon.is_rare(part):
                    out.append(f'<span class="rare">{E(part)}</span>')
                else:
                    out.append(E(part))
            else:
                out.append(E(part))
    return "".join(out)


def _sentences(text: str, gloss: dict[str, str]) -> str:
    return " ".join(f'<span class="s">{_rich(s, gloss)}</span>' for s in greek.split_sentences(text))


def _lines_html(text: str, gloss: dict[str, str]) -> str:
    lines = [ln for ln in text.split("\n") if ln.strip()]
    if len(lines) == 1:
        return f"<p>{_sentences(lines[0], gloss)}</p>"
    return "".join(f'<p class="line">{_sentences(ln, gloss)}</p>' for ln in lines)


def _list_html(items: list[str], ordered: bool, gloss: dict[str, str]) -> str:
    tag = "ol" if ordered else "ul"
    out = []
    for it in items:
        depth = 0
        while it.startswith("– "):
            depth += 1
            it = it[2:]
        out.append(f'<li class="d{min(depth, 3)}">{_sentences(it, gloss)}</li>')
    return f"<{tag}>{''.join(out)}</{tag}>"


# ---------------------------------------------------------------------- sections and blocks

def _section(sec: Section, i: int) -> str:
    gloss = {greek.norm(t): d for t, d in sec.glossary}
    parts = [f'<section class="sec" id="s{i}" aria-labelledby="h{i}">',
             f'<h2 id="h{i}">{E(sec.title or f"Ενότητα {i + 1}")}</h2>']
    if sec.summary:
        items = "".join(f'<li><span class="s">{E(p)}</span></li>' for p in sec.summary)
        parts.append(f'<aside class="summary" aria-label="Με μια ματιά"><p class="box-title">Με μια ματιά</p>'
                     f'<ul>{items}</ul><p class="ai-tag">Περίληψη από AI</p></aside>')
    notes = []
    for b in sec.blocks:
        if b.kind == "notes":
            notes.append(b)
        else:
            parts.append(_block(b, gloss))
    for b in notes:
        parts.append(f'<details class="notes"><summary>Σημειώσεις διδάσκοντα</summary>{_block(b, gloss)}</details>')
    if sec.glossary:
        items = "".join(f"<dt>{E(t)}</dt><dd>{E(d)}</dd>" for t, d in sec.glossary)
        parts.append(f'<aside class="glossary" aria-label="Λέξεις που εξηγούνται"><p class="box-title">Λέξεις που '
                     f'εξηγούνται</p><dl>{items}</dl><p class="ai-tag">Εξηγήσεις από AI</p></aside>')
    parts.append("</section>")
    return "\n".join(parts)


def _original_html(b: Block, gloss: dict[str, str]) -> str:
    if b.kind == "list":
        return _list_html(b.items, b.ordered, gloss)
    return _lines_html(b.text, gloss)


def _block(b: Block, gloss: dict[str, str]) -> str:
    if b.kind == "heading":
        lvl = max(3, min(6, b.level))   # h1 = document, h2 = section titles, so content headings start at h3
        return f"<h{lvl}>{E(b.text)}</h{lvl}>"
    if b.kind == "table":
        return _table(b)
    if b.kind == "image":
        return _image(b)
    if b.literal:
        return (f'<figure class="literal"><pre tabindex="0"><code>{E(b.text)}</code></pre>'
                f'<figcaption>Τύπος / κώδικας: ακριβώς όπως στο πρωτότυπο</figcaption></figure>')
    changed = b.adapt_status in ("ai", "rules") and (b.adapted_text or b.adapted_items)
    if not changed:
        note = f'<p class="kept">{E(b.adapt_note)}</p>' if b.adapt_status == "kept" and b.adapt_note else ""
        return (f'<div class="blk" data-status="{E(b.adapt_status or "orig")}">{_original_html(b, gloss)}'
                f'{note}</div>')
    if b.adapted_items:
        new = _list_html(b.adapted_items, b.ordered if b.kind == "list" else False, gloss)
    else:
        new = _lines_html(b.adapted_text, gloss)
    note = f'<p class="kept">{E(b.adapt_note)}</p>' if b.adapt_note else ""
    tag = "Προσαρμογή AI" if b.adapt_status == "ai" else "Προσαρμογή με κανόνες"
    return (f'<div class="blk adapted" data-status="{b.adapt_status}">{new}{note}'
            f'<details class="orig"><summary>Πρωτότυπο <span class="tag">({tag})</span></summary>'
            f'{_original_html(b, {})}</details>'
            f'<div class="fb" hidden><span>Βοήθησε;</span>'
            f'<button type="button" data-fb="up" aria-label="Ναι, βοήθησε">👍</button>'
            f'<button type="button" data-fb="down" aria-label="Όχι, δεν βοήθησε">👎</button></div></div>')


def _table(b: Block) -> str:
    if not b.rows:
        return ""
    head, *rest = b.rows
    th = "".join(f'<th scope="col">{E(c)}</th>' for c in head)
    trs = "".join("<tr>" + "".join(f"<td>{E(c)}</td>" for c in r) + "</tr>" for r in rest)
    return (f'<div class="table-wrap" role="region" aria-label="Πίνακας" tabindex="0">'
            f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')


def _image(b: Block) -> str:
    if b.alt_status == "decorative":
        return f'<img class="deco" src="{E(b.image)}" alt="">' if b.image else ""
    if b.alt_status == "missing":
        alt = "Εικόνα χωρίς περιγραφή"
        cap = ('<figcaption class="missing">Αυτή η εικόνα δεν έχει περιγραφή. Αν είναι σημαντική για το μάθημα, '
               'ζητήστε περιγραφή από τον διδάσκοντα.</figcaption>')
    elif b.alt_status == "draft":
        alt = b.alt
        cap = (f'<figcaption><span class="ai-tag">Πρόχειρη περιγραφή από AI:</span> '
               f'<span class="s">{E(b.alt)}</span></figcaption>')
    else:
        alt = b.alt
        cap = f'<figcaption><span class="s">{E(b.alt)}</span></figcaption>'
    img = (f'<img src="{E(b.image)}" alt="{E(alt)}" loading="lazy">' if b.image
           else f'<div class="img-missing" role="img" aria-label="{E(alt)}">Γράφημα ή σχέδιο που δεν μπορεί να '
                f'εμφανιστεί εδώ</div>')
    return f"<figure>{img}{cap}</figure>"
