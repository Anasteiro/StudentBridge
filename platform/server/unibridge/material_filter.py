"""Keep files about OTHER PEOPLE out of the study space.

eClass "Documents" folders often hold grade lists, attendance and exam-room lists next to the slides: student
ids (ΑΜ) with grades or names. They are not teaching material, and showing them (on a projector, in adapted notes,
signed by the avatar) would expose other students. The study space leaves them out; the file stays in the library,
untouched, where the student can still open it. Two signals, either one is enough:

1. the name says so (βαθμολογίες, αποτελέσματα, grades, attendance, λίστα φοιτητών, κατανομή σε αίθουσες ...);
2. the text is mostly student-id-like numbers (7-13 digits) - a list, not prose.
"""
from __future__ import annotations

import re
import unicodedata

_NAME = re.compile(
    r"βαθμ|αποτελεσμ|grade|marks?\b|score|result|attendance|παρουσ|απουσ|εγγεγραμμ|εγγραφ|registr|enrol|"
    r"λιστα\s*φοιτ|καταλογ\w*\s*φοιτ|ονομαστικ|κατανομ\w*\s*(φοιτ|σε\s*αιθ|αιθ)|αιθουσ\w*\s*εξετασ|"
    r"student\s*list|roster|class\s*list|\bam\b|αριθμ\w*\s*μητρω", re.I)
_ID = re.compile(r"(?<![\d.,])\d{7,13}(?![\d.,]*\d)")
_WORD = re.compile(r"[^\W_]+")


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().replace("_", " ").replace("-", " ")


def personal_name(*names: str) -> bool:
    """True when a file name or title says it is a list about students."""
    return any(_NAME.search(_fold(n)) for n in names if n)


def personal_text(text: str) -> bool:
    """True when the text is mostly a list of student ids (at least 8 ids and >= 12 % of all words)."""
    ids = len(_ID.findall(text or ""))
    if ids < 8:
        return False
    words = len(_WORD.findall(text))
    return words > 0 and ids / words >= 0.12


def is_personal(filename: str = "", title: str = "", text: str = "") -> bool:
    return personal_name(filename, title) or personal_text(text)
