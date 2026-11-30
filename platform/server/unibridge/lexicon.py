"""How common is a Greek word? Uses wordfreq (MIT code, CC BY-SA 4.0 data), fully offline.

Zipf scale: 7 = extremely common («και»), 3 = about once per million words, 0 = not in the list.
A word counts as RARE when it is long enough to matter and below RARE_ZIPF. Rare words are:
  * highlighted for the reader (optional),
  * the candidates for the glossary (the AI may only explain words from this list),
  * a guard: an "easier" rewrite may not contain a larger share of rare words than the original.
If wordfreq is not installed, everything here quietly returns "not rare", so the tool keeps working.
"""
from __future__ import annotations

import re
from functools import lru_cache

from .greek import strip_accents

RARE_ZIPF = 3.0
MIN_LEN = 6            # short words are rarely the hard part

try:
    from wordfreq import zipf_frequency as _zipf
    AVAILABLE = True
except Exception:      # pragma: no cover - optional dependency missing
    _zipf = None
    AVAILABLE = False

_GREEK_WORD = re.compile(r"[Ͱ-Ͽἀ-῿]+")


@lru_cache(maxsize=50000)
def zipf(word: str) -> float:
    if not AVAILABLE:
        return 7.0
    w = word.lower()
    z = _zipf(w, "el")
    if z == 0.0:
        # Text from slides is sometimes written without accents (or in capitals): try that too.
        z = max(z, _zipf(strip_accents(w), "el"))
    return z


def is_rare(word: str) -> bool:
    if not AVAILABLE or len(word) < MIN_LEN or not _GREEK_WORD.fullmatch(word):
        return False
    if word.isupper():          # acronyms (ΕΚΠΑ) are protected terms, not "hard words"
        return False
    return zipf(word) < RARE_ZIPF


def rare_words(text: str) -> list[str]:
    """Rare Greek words in order of appearance, each once (case-insensitive)."""
    seen, out = set(), []
    for w in _GREEK_WORD.findall(text):
        k = strip_accents(w.lower())
        if k not in seen and is_rare(w):
            seen.add(k)
            out.append(w)
    return out


def rare_pct(text: str) -> float:
    ws = _GREEK_WORD.findall(text)
    if not ws or not AVAILABLE:
        return 0.0
    return round(100 * sum(1 for w in ws if is_rare(w)) / len(ws), 1)
