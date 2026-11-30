"""Never sign (or fingerspell) what speech recognition invented (review R0-1).

Measured on real K03 lecture audio (6 live runs): 171 of 521 fingerspelled tokens were not Greek words at all
(«παρολαμήξης», «ισοφανίσουμε», «δένισματά»…): the avatar spelled recognition errors letter by letter. A spelled word
now becomes a brief «?» (caption, reason "unclear") when ALL of these say it isn't a word:
  * the lemma tables can't place it (lemma.lemmas), and
  * it is not in the Greek word list (data/el_words.txt.gz, 39k words from wordfreq, CC BY-SA 4.0), and
  * it shares no 6-letter stem with this lecture's own terms (live: /ws/live?vocab=), and
  * it is not capitalised (names are spelled, as a signer would).
Short words (< 4 letters), non-Greek tokens and everything already signed are left alone.
"""
from __future__ import annotations

import gzip
import re
import unicodedata
from pathlib import Path

import lemma

DATA = Path(__file__).resolve().parent / "data" / "el_words.txt.gz"
GREEK_WORD = re.compile(r"[α-ωάέήίόύώϊϋΐΰςΑ-ΩΆΈΉΊΌΎΏΪΫ]+")
_words: set[str] | None = None


def fold(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower().replace("ς", "σ"))
    return "".join(c for c in w if unicodedata.category(c) != "Mn")


def _load() -> set[str]:
    global _words
    if _words is None:
        try:
            _words = set(gzip.decompress(DATA.read_bytes()).decode("utf-8").split())
        except OSError:
            _words = set()          # no list: the check below then only trusts the lemma tables and stems
    return _words


def stems_of(vocab: str | list[str]) -> set[str]:
    items = vocab.split(",") if isinstance(vocab, str) else vocab
    return {fold(t.strip())[:6] for t in items if len(t.strip()) >= 6}


def is_real_word(word: str, stems: set[str] = frozenset()) -> bool:
    w = word.strip()
    if len(w) < 4 or not GREEK_WORD.fullmatch(w):
        return True
    if w[:1].isupper() and not w.isupper():
        return True
    if lemma.lemmas(w):
        return True
    f = fold(w)
    words = _load()
    if not words:
        return True                 # without the word list we cannot tell: never hide a word on guesswork
    return f in words or f[:6] in stems


def mark_unclear(tokens: list[dict], stems: set[str] = frozenset()) -> list[dict]:
    """Spelled tokens that are not words become {"type": "caption", "word": "?", "reason": "unclear", "heard": …}."""
    out = []
    for t in tokens:
        if t.get("type") == "spell" and not is_real_word(t.get("word", ""), stems):
            out.append({"type": "caption", "word": "?", "reason": "unclear", "heard": t.get("word", ""), "letters": []})
        else:
            out.append(t)
    return out
