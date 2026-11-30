"""A lecture's key terms: words that are frequent in THIS lecture's material but uncommon in everyday Greek.
Given to live speech recognition as context, so it spells the subject's vocabulary right (without them,
live mode misheard «διανύσματα» every time). Offline (wordfreq), standard library otherwise."""
from __future__ import annotations

import math
import re

from . import lexicon
from .greek import strip_accents

WORD = re.compile(r"[Ͱ-Ͽἀ-῿]{5,}")
MAX_CHARS = 400


def _stem(w: str) -> str:
    """Rough grouping of inflected forms (διανύσματα / διανυσμάτων / διάνυσμα): accents off, first 6 letters."""
    return strip_accents(w.lower())[:6]


def key_terms(texts, n: int = 30) -> list[str]:
    counts: dict[str, int] = {}
    forms: dict[str, dict[str, int]] = {}
    for t in texts:
        for w in WORD.findall(t or ""):
            if w.isupper() and len(w) <= 6:
                continue                                   # acronyms are handled elsewhere
            k = _stem(w)
            counts[k] = counts.get(k, 0) + 1
            forms.setdefault(k, {})
            forms[k][w.lower()] = forms[k].get(w.lower(), 0) + 1
    scored = []
    for k, c in counts.items():
        form = max(forms[k], key=forms[k].get)            # the form the slides use most
        z = lexicon.zipf(form) if lexicon.AVAILABLE else 3.0
        if z >= 4.6:
            continue                                       # everyday words (σήμερα, μάθημα, παράδειγμα, είναι)
        scored.append((c * (5.0 - min(z, 5.0)) * math.log(1 + len(form)), form))
    out, size = [], 0
    for _, form in sorted(scored, reverse=True):
        if len(out) >= n or size + len(form) + 2 > MAX_CHARS:
            break
        out.append(form)
        size += len(form) + 2
    return out
