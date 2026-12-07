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


# ---- non-words heard for a lecture term ---------------------------------------------------------------------------
# Recognition errs by sound: «δένισματά», «ιδανίσματα», «ειδενίσματα», «αδένισματά», «διευθύνσματα» were all
# «διανύσματα» (K03 live runs: 20 of 97 non-word occurrences). Compared on a Greek phonetic key (ι η υ ει οι -> i,
# ε αι -> e, ο ω -> o, ου -> u, μπ ντ γκ γγ -> b d g g, double letters single), one inflectional ending off,
# a non-word is replaced by the lecture term it sounds like - only if it is close (<= TERM_MAX) and clearly closer than
# any other term (TERM_MARGIN). Tuned on K03 (true <= 0.36, plus «διευθύνσματα» len 11 d=4; wrong >= 0.44).
# Checked on K04 Programming: requiring length >= 9 when edit distance >= 3 prevents «παραστήσω» -> «χαρακτήρες» (d=3, len 8).
TERM_MAX, TERM_MARGIN = 0.38, 0.10
_PAIRS = [("ου", "u"), ("ει", "i"), ("οι", "i"), ("υι", "i"), ("αι", "e"), ("μπ", "b"), ("ντ", "d"), ("γκ", "g"),
          ("γγ", "g"), ("τσ", "c"), ("τζ", "j"), ("αυ", "av"), ("ευ", "ev")]
_ONE = str.maketrans({"α": "a", "β": "v", "ε": "e", "ζ": "z", "η": "i", "ι": "i", "κ": "k", "λ": "l", "μ": "m",
                      "ν": "n", "ξ": "x", "ο": "o", "π": "p", "ρ": "r", "σ": "s", "τ": "t", "υ": "i", "φ": "f",
                      "ω": "o"})
_END = re.compile(r"(on|a|es|os|u|is|i|e|o|s|n)$")


def sound_key(word: str) -> str:
    f = fold(word)
    for a, b in _PAIRS:
        f = f.replace(a, b)
    f = re.sub(r"(.)\1+", r"\1", f.translate(_ONE))     # double letters sound single
    return _END.sub("", f) if len(f) > 5 else f


def _lev(a: str, b: str) -> int:
    d = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        p, d[0] = d[0], i
        for j in range(1, len(b) + 1):
            p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
    return d[-1]


def closest_term(word: str, terms: list[str]) -> str | None:
    """The lecture term a non-word was most likely heard for, or None when no term is close and clear."""
    k = sound_key(word)
    if len(k) < 5:
        return None
    scored = []
    for t in terms:
        if not t:
            continue
        kt = sound_key(t)
        m = max(len(k), len(kt))
        d = _lev(k, kt)
        if d >= 3 and m < 9:
            continue
        scored.append((d / m, t))
    scored.sort()
    if not scored or scored[0][0] > TERM_MAX:
        return None
    if len(scored) > 1 and scored[1][0] - scored[0][0] < TERM_MARGIN and fold(scored[1][1])[:6] != fold(scored[0][1])[:6]:
        return None
    return scored[0][1]


def correct_terms(text: str, terms: list[str]) -> tuple[str, list[dict]]:
    """Replace the non-words in `text` that sound like one of this lecture's terms. Returns (text, corrections)."""
    terms = [t.strip() for t in (terms.split(",") if isinstance(terms, str) else terms) if t and t.strip()]
    if not terms:
        return text, []
    stems = stems_of(terms)
    fixes = []

    def fix(m):
        w = m.group(0)
        if is_real_word(w, stems):
            return w
        t = closest_term(w, terms)
        if not t:
            return w
        fixes.append({"heard": w, "to": t})
        return t

    return GREEK_WORD.sub(fix, text), fixes


def mark_unclear(tokens: list[dict], stems: set[str] = frozenset()) -> list[dict]:
    """Spelled tokens that are not words become {"type": "caption", "word": "?", "reason": "unclear", "heard": …}."""
    out = []
    for t in tokens:
        if t.get("type") == "spell" and not is_real_word(t.get("word", ""), stems):
            out.append({"type": "caption", "word": "?", "reason": "unclear", "heard": t.get("word", ""), "letters": []})
        else:
            out.append(t)
    return out
