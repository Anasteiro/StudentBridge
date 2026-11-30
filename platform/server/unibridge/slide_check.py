"""«Έλεγξε τις διαφάνειές μου»: an accessibility check of a lecturer's own material, in plain Greek.

A lecturer drops a deck (pptx / pdf / docx) and gets, page by page, what makes it hard for some students and how
to fix it. Code only, no language model, nothing leaves the computer, and nothing about any student is involved.
No invented "score": counts and concrete findings, most important first.

Checks (each one names the WCAG idea it comes from, so a lecturer can look it up):
- picture without a description (1.1.1 Non-text content) / description that is only a file title
- slide or page without a title (2.4.6 Headings and labels; screen-reader navigation)
- scanned PDF: no text layer, so screen readers, read-aloud and ClearNotes get nothing (1.1.1)
- very long sentences (> 30 words) and text-heavy slides (> 120 words): cognitive load (dyslexia, ADHD)
- explicit font size below 18 pt in a pptx (readability from the back of the room / low vision)
"""
from __future__ import annotations

import io
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable

from . import greek

LONG_SENTENCE_WORDS = 30
HEAVY_SLIDE_WORDS = 120
MIN_FONT_PT = 18

SEVERITY = {"scanned": 0, "image_no_alt": 1, "no_title": 2, "small_font": 2, "image_title_alt": 3,
            "long_sentence": 3, "heavy_slide": 4}
TEXT = {
    "scanned": ("Το αρχείο δεν έχει κείμενο (σαρωμένο).",
                "Οι αναγνώστες οθόνης, η ανάγνωση φωναχτά και το ClearNotes δεν βλέπουν τίποτα. "
                "Ανεβάστε το αρχείο από το οποίο φτιάχτηκε (Word, PowerPoint, LaTeX) ή περάστε OCR."),
    "image_no_alt": ("Εικόνα χωρίς περιγραφή.",
                     "Ένας τυφλός φοιτητής δεν ξέρει τι δείχνει. Στο PowerPoint: δεξί κλικ → Επεξεργασία εναλλακτικού "
                     "κειμένου, μία πρόταση για το τι δείχνει και γιατί είναι εκεί."),
    "image_title_alt": ("Η εικόνα έχει μόνο τίτλο, όχι περιγραφή.",
                        "Γράψτε τι δείχνει η εικόνα (π.χ. «Γράφημα: ο χρόνος διπλασιάζεται με κάθε κορυφή»)."),
    "no_title": ("Διαφάνεια χωρίς τίτλο.",
                 "Οι αναγνώστες οθόνης και η πλοήγηση με πλήκτρα πηγαίνουν από τίτλο σε τίτλο. Βάλτε έναν σύντομο τίτλο."),
    "long_sentence": ("Πολύ μεγάλη πρόταση.",
                      f"Πάνω από {LONG_SENTENCE_WORDS} λέξεις σε μία πρόταση κουράζει φοιτητές με δυσλεξία ή ΔΕΠΥ. "
                      "Σπάστε τη σε δύο ή σε κουκκίδες."),
    "heavy_slide": ("Πολύ κείμενο σε μία διαφάνεια.",
                    f"Πάνω από {HEAVY_SLIDE_WORDS} λέξεις. Μοιράστε το σε δύο διαφάνειες ή κρατήστε τα βασικά."),
    "small_font": ("Πολύ μικρά γράμματα.",
                   f"Μέγεθος κάτω από {MIN_FONT_PT} pt δεν διαβάζεται από τα πίσω έδρανα ούτε με χαμηλή όραση."),
}


@dataclass
class Finding:
    page: int               # 1-based slide/page; 0 = the whole file
    kind: str
    title: str
    fix: str
    detail: str = ""

    @property
    def severity(self) -> int:
        return SEVERITY.get(self.kind, 9)


def _finding(page: int, kind: str, detail: str = "") -> Finding:
    t, f = TEXT[kind]
    return Finding(page, kind, t, f, detail[:160])


def _small_fonts(data: bytes) -> dict[int, float]:
    """pptx only: smallest EXPLICIT run size per slide (pt) when below MIN_FONT_PT. Inherited sizes are unknown to
    python-pptx and are not guessed."""
    from pptx import Presentation
    out: dict[int, float] = {}
    prs = Presentation(io.BytesIO(data))
    for n, slide in enumerate(prs.slides, start=1):
        sizes = []
        for shape in slide.shapes:
            if not getattr(shape, "has_text_frame", False) or not shape.has_text_frame:
                continue
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    if r.text.strip() and r.font.size is not None:
                        sizes.append(r.font.size.pt)
        small = [s for s in sizes if s < MIN_FONT_PT]
        if small:
            out[n] = min(small)
    return out


def check(data: bytes, name: str, read_doc: Callable[[bytes, str], object]) -> dict:
    """The report for one file: {name, pages, findings: [...], counts: {kind: n}, first: [top 5], reading}."""
    doc = read_doc(data, name)
    ext = Path(name).suffix.lower()
    findings: list[Finding] = []
    if any("σαρωμένο" in w for w in getattr(doc, "warnings", [])):
        findings.append(_finding(0, "scanned"))
    generic = re.compile(r"^(Σελίδα|Διαφάνεια|Slide|Page)\s*\d+$", re.I)
    all_text = []
    said: set[str] = set()
    images_seen = any(b.kind == "image" for sec in doc.sections for b in sec.blocks)
    for n, sec in enumerate(doc.sections, start=1):
        page, title = n, (sec.title or "").strip()
        m = re.match(r"^(\d+)\.\s*(.*)$", title)            # pptx reader: "3. <title>" or "3. Διαφάνεια 3"
        if m:
            page, title = int(m.group(1)), m.group(2).strip()
        else:
            m = re.search(r"(\d+)$", title)
            if m and generic.match(title):
                page = int(m.group(1))
        words = 0
        for b in sec.blocks:
            if b.kind == "image":
                if b.alt_status == "missing":
                    findings.append(_finding(page, "image_no_alt"))
                elif b.alt_status == "draft":
                    findings.append(_finding(page, "image_title_alt", b.alt))
                continue
            text = b.plain()
            if not text or b.literal:
                continue
            all_text.append(text)
            words += len(greek.words(text))
            for s in greek.split_sentences(text):
                key = greek.norm(s)
                if len(greek.words(s)) > LONG_SENTENCE_WORDS and key not in said:   # build-up slides repeat it
                    said.add(key)
                    findings.append(_finding(page, "long_sentence", s))
        has_heading = any(b.kind == "heading" and b.text.strip() for b in sec.blocks)
        if ext == ".pptx" and (not title or generic.match(title)) and not has_heading:
            findings.append(_finding(page, "no_title"))
        if words > HEAVY_SLIDE_WORDS and ext in (".pptx", ".pdf"):
            findings.append(_finding(page, "heavy_slide", f"{words} λέξεις"))
    if ext == ".pptx":
        try:
            for page, pt in _small_fonts(data).items():
                findings.append(_finding(page, "small_font", f"{pt:g} pt"))
        except Exception:      # a pptx python-pptx can't open for sizes still gets the other checks
            pass
    findings.sort(key=lambda f: (f.severity, f.page))
    counts: dict[str, int] = {}
    for f in findings:
        counts[f.kind] = counts.get(f.kind, 0) + 1
    first, seen = [], set()
    for f in findings:                       # the five most important DIFFERENT things to fix
        if f.kind not in seen:
            seen.add(f.kind)
            first.append({"kind": f.kind, "title": f.title, "fix": f.fix, "pages": sorted(
                {x.page for x in findings if x.kind == f.kind and x.page})[:12], "count": counts[f.kind]})
    return {"name": name, "pages": len(doc.sections), "counts": counts, "first": first[:5],
            "findings": [asdict(f) | {"severity": f.severity} for f in findings[:300]],
            "reading": greek.readability("\n".join(all_text)),
            "images_checked": images_seen or ext != ".pdf",
            "method": "Έλεγχος με κώδικα (χωρίς AI) σε αυτόν τον υπολογιστή. Δεν ελέγχει χρώματα/αντίθεση ούτε "
                      "μεγέθη γραμμάτων που κληρονομούνται από το θέμα της παρουσίασης."
                      + ("" if images_seen or ext != ".pdf" else
                         " Σε αυτό το PDF δεν ελέγχθηκαν οι εικόνες (χρειάζεται το Docling): μηδέν ευρήματα για "
                         "εικόνες ΔΕΝ σημαίνει ότι έχουν περιγραφή.")}
