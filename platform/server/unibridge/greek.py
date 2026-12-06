"""Greek text utilities that do not need any AI.

- splitting Greek text into sentences (careful: in Greek ';' is a QUESTION MARK, not a clause break)
- counting syllables in Greek words
- simple, honest readability measures (sentence length, word length, share of long words)
- normalising words so 'Αλγόριθμος' and 'αλγοριθμος' compare equal
- a rule-based simplifier used when no language model is available

The readability numbers are descriptive. We do not claim a validated Greek readability formula: we report
what changed (shorter sentences, fewer long words), not a grade.
"""
from __future__ import annotations

import re
import unicodedata

GREEK_QUESTION = ";"   # Greek question mark (looks like ';')
ANO_TELEIA = "·"       # Greek semicolon (·)

# Abbreviations whose dot does not end a sentence.
ABBREVIATIONS = [
    "π.χ.", "δηλ.", "κ.λπ.", "κ.λ.π.", "κ.ά.", "κ.α.", "βλ.", "σελ.", "αρ.", "κεφ.", "εκδ.", "περ.",
    "μ.Χ.", "π.Χ.", "κ.", "κα.", "Δρ.", "Καθ.", "π.μ.", "μ.μ.", "τ.μ.", "χλμ.", "e.g.", "i.e.", "etc.", "vs.",
    "Fig.", "Εικ.", "Σχ.", "Πίν.",
]
_PLACEHOLDER = "⁣"  # invisible separator used to protect dots temporarily

VOWELS = set("αεηιουωάέήίόύώϊϋΐΰ")
# Two-letter vowel groups pronounced as one syllable nucleus.
DIGRAPHS = {"αι", "ει", "οι", "ου", "υι", "αυ", "ευ", "ηυ", "αί", "εί", "οί", "ού", "υί", "αύ", "εύ", "ηύ"}


def strip_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def norm(s: str) -> str:
    """Lowercase, no accents, final sigma unified, single spaces. For comparing words, never for display."""
    s = strip_accents(s).lower().replace("ς", "σ")
    return re.sub(r"\s+", " ", s).strip()


def greek_ratio(s: str) -> float:
    """Share of letters that are Greek. Used to check the model really answered in Greek."""
    letters = [c for c in s if c.isalpha()]
    if not letters:
        return 1.0
    greek = sum(1 for c in letters if "Ͱ" <= c <= "Ͽ" or "ἀ" <= c <= "῿")
    return greek / len(letters)


def split_sentences(text: str) -> list[str]:
    """Split Greek (or mixed Greek/English) text into sentences."""
    t = text.replace(GREEK_QUESTION, ";").strip()
    if not t:
        return []
    for ab in sorted({a for x in ABBREVIATIONS for a in (x, x[:1].upper() + x[1:])}, key=len, reverse=True):
        t = t.replace(ab, ab.replace(".", _PLACEHOLDER))
    # Decimal numbers and dotted versions (3.14, 1.2.3) keep their dots.
    t = re.sub(r"(?<=\d)\.(?=\d)", _PLACEHOLDER, t)
    parts = re.split(r"(?<=[.!;?…])\s+|\n+", t)
    out = []
    for p in parts:
        p = p.replace(_PLACEHOLDER, ".").strip()
        if p:
            out.append(p)
    return out


def words(text: str) -> list[str]:
    return re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)?", text)


def syllables(word: str) -> int:
    """Approximate syllable count for a Greek word (vowel groups; known digraphs count once).
    For non-Greek words falls back to counting vowel groups in the Latin alphabet."""
    w = word.lower()
    if not any("Ͱ" <= c <= "Ͽ" for c in w):
        return max(1, len(re.findall(r"[aeiouy]+", w)))
    count, i = 0, 0
    while i < len(w):
        if w[i] in VOWELS:
            count += 1
            # 'ϊ'/'ϋ' (diaeresis) are always their own syllable, so they never join a digraph.
            if i + 1 < len(w) and w[i:i + 2] in DIGRAPHS:
                i += 2
                continue
        i += 1
    return max(1, count)


# Easy-to-Read features. Easy-to-Read guidelines (Inclusion Europe, "Information for all", 2009; Greek edition by
# ΕΣΑμεΑ) ask for active verbs instead of passives, verbs instead of abstract nouns, and one idea per sentence without
# chains of subordinate clauses. Reading research with Deaf readers of a spoken language, for whom it is often a second
# language, points at the same three structures as the hardest (e.g. passives and relative clauses: Quigley et al.
# 1977; Berent 1996). Counted by word form, so they are approximate: «γίνεται» counts as mediopassive, «θέση» as an
# abstract noun. Used only to compare a text with its own adapted version, never as a grade.
_PASSIVE_END = ("ται", "νται", "θηκε", "θηκαν", "θηκα", "θηκαμε", "θηκατε", "μενος", "μενη", "μενο", "μενοι",
                "μενες", "μενα", "μενου", "μενης", "μενων", "μενους")
_NOMINAL_END = ("ση", "σης", "σεις", "σεων", "ξη", "ξης", "ξεις", "ξεων", "ψη", "ψης", "ψεις", "ψεων", "σμος", "σμου",
                "σμο", "σμοι", "σμων", "σμους", "τητα", "τητας", "τητες", "τητων")
_SUBORDINATORS = {"οτι", "που", "επειδη", "ενω", "οταν", "αν", "εαν", "ωστε", "καθως", "αφου", "μολονοτι", "παροτι",
                  "διοτι", "εφοσον", "μολις", "προκειμενου", "οποιος", "οποια", "οποιο", "οποιοι", "οποιες", "οποιου",
                  "οποιας", "οποιων", "οποιους"}
_NOMINAL_END = _NOMINAL_END + ("γη", "γης")                          # εφαρμογή, παραγωγή, εισαγωγή
# compared with norm()ed words, where the final ς is σ
_PASSIVE_END = tuple(w.replace("ς", "σ") for w in _PASSIVE_END)
_NOMINAL_END = tuple(w.replace("ς", "σ") for w in _NOMINAL_END)
_SUBORDINATORS = {w.replace("ς", "σ") for w in _SUBORDINATORS}


def easy_read_features(ws: list[str], n_sentences: int) -> dict:
    f = [norm(w) for w in ws]
    long_enough = [w for w in f if len(w) >= 5]
    passive = sum(1 for w in long_enough if w.endswith(_PASSIVE_END))
    nominal = sum(1 for w in long_enough if w.endswith(_NOMINAL_END))
    sub = sum(1 for w in f if w in _SUBORDINATORS)
    n = max(1, len(ws))
    return {"passive_pct": round(100 * passive / n, 1), "nominal_pct": round(100 * nominal / n, 1),
            "clauses_per_sentence": round(1 + sub / max(1, n_sentences), 2)}


def readability(text: str) -> dict:
    """Plain, descriptive numbers. Lower = easier for all of them."""
    sents = split_sentences(text)
    ws = words(text)
    if not ws:
        return {"sentences": 0, "words": 0, "words_per_sentence": 0.0, "syllables_per_word": 0.0,
                "long_words_pct": 0.0, "passive_pct": 0.0, "nominal_pct": 0.0, "clauses_per_sentence": 0.0}
    syl = [syllables(w) for w in ws]
    return {
        "sentences": len(sents),
        "words": len(ws),
        "words_per_sentence": round(len(ws) / max(1, len(sents)), 1),
        "syllables_per_word": round(sum(syl) / len(ws), 2),
        "long_words_pct": round(100 * sum(1 for s in syl if s >= 4) / len(ws), 1),
        **easy_read_features(ws, len(sents)),
    }


# --- rule-based simplification (the fallback when no language model is available) -------------------------

# Places where a long Greek sentence can be cut without changing its meaning. We cut only before these
# connectors and only when both halves are long enough to stand alone.
# Only connectors that can also START a Greek sentence (not "ενώ", "καθώς", which would leave a fragment).
_CUTS = [ANO_TELEIA, "·", ", όμως ", ", αλλά ", ", ωστόσο ", ", επομένως ", " όμως ", " αλλά ", " ωστόσο ", " επομένως "]
_CAPITALISE_AFTER = {"όμως", "αλλά", "ωστόσο", "επομένως"}


def split_long_sentence(s: str, max_words: int = 18) -> list[str]:
    if len(s.split()) <= max_words:
        return [s]
    for cut in _CUTS:
        idx = s.find(cut)
        if idx == -1:
            continue
        left, right = s[:idx].rstrip(" ,"), s[idx + len(cut):].strip()
        word = cut.strip(" ,")
        if word in _CAPITALISE_AFTER:
            right = word + " " + right
        if len(left.split()) >= 5 and len(right.split()) >= 4:
            if not left.endswith((".", "!", ";")):
                left += "."
            right = right[:1].upper() + right[1:]
            return split_long_sentence(left, max_words) + split_long_sentence(right, max_words)
    return [s]


def rule_simplify(text: str) -> list[str]:
    """One sentence per line, long sentences cut at safe points. Never changes words."""
    out: list[str] = []
    for s in split_sentences(text):
        out.extend(split_long_sentence(s))
    return out
