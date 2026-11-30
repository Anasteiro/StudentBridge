"""Builds signbridge/server/data/el_words.txt.gz: every Greek word wordfreq knows (accent-folded, one per line).
Run with a Python that has wordfreq (the platform's venv):  platform/server/.venv/Scripts/python signbridge/tools/make_el_words.py
Data: wordfreq by Robyn Speer, CC BY-SA 4.0 (this derived list is CC BY-SA 4.0 too). Used by server/wordcheck.py."""
import gzip
import re
import unicodedata
from pathlib import Path

import wordfreq

OUT = Path(__file__).resolve().parents[1] / "server" / "data" / "el_words.txt.gz"


def fold(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower().replace("ς", "σ"))
    return "".join(c for c in w if unicodedata.category(c) != "Mn")


words = sorted({fold(w) for w in wordfreq.iter_wordlist("el") if re.fullmatch(r"[α-ωάέήίόύώϊϋΐΰς]+", w)})
OUT.write_bytes(gzip.compress(("\n".join(words) + "\n").encode("utf-8"), 9, mtime=0))
print(f"{len(words)} words → {OUT} ({OUT.stat().st_size // 1024} KB)")
