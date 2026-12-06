"""Guards: code (not AI) that checks the language model did not change the meaning.

A rewrite is accepted only if every check passes. Otherwise the adapter retries once, telling the model exactly
what it lost; if it fails again, the ORIGINAL is kept and the reader is told why. A wrong simplification of
lecture material is worse than no simplification.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .greek import greek_ratio, norm, words

_NUMBER = re.compile(r"(?<![\w])\d+(?:[.,]\d+)*%?")
_LATIN = re.compile(r"[A-Za-z][A-Za-z0-9_+#./()-]*[A-Za-z0-9+#)]|[A-Za-z]")
# Maths symbols only - NOT Greek letters (π, Σ, Δ are ordinary letters in Greek words like «που»).
_MATH_CHARS = set("=≤≥<>∑∏∫√^∈∉∀∃→⇒⇔↔⊆⊂⊇∪∩¬∧∨≡≠≈∞∆∂{}[]")
_ACRONYM = re.compile(r"\b[Α-ΩΆΈΉΊΌΎΏ]{2,7}\b")
_QUOTED = re.compile(r"«([^»]{1,60})»")
NEGATIONS = {"δεν", "δε", "μην", "μη", "οχι", "ουτε", "μηδε", "χωρισ", "ουδεν", "ποτε", "κανενα", "κανεισ", "τιποτα"}

# Single latin letters are usually variables (x, n); they matter in maths, but single ones are too noisy to
# require, so we only protect latin tokens of 2+ characters, and single letters inside formulas.
_SKIP_LATIN = {"e.g", "i.e"}


def protected_items(text: str) -> list[str]:
    items: list[str] = []
    for m in _NUMBER.finditer(text):
        items.append(m.group())
    for m in _LATIN.finditer(text):
        tok = m.group().strip(".")
        while tok.endswith(")") and tok.count(")") > tok.count("("):   # «(V, E)» gave «E)»: the bracket is not the term
            tok = tok[:-1]
        if len(tok) >= 2 and tok.lower() not in _SKIP_LATIN:
            items.append(tok)
    for tok in text.split():
        if any(c in _MATH_CHARS for c in tok) and len(tok) <= 40:
            items.append(tok.strip(",.;:·"))
    for m in _ACRONYM.finditer(text):
        tok = m.group()
        if tok.isupper():
            items.append(tok)
    for m in _QUOTED.finditer(text):
        items.append(m.group(1).strip())
    seen, out = set(), []
    for it in items:
        k = norm(it)
        if it and k not in seen:
            seen.add(k)
            out.append(it)
    return out


# Numbers written as Greek words. Easy-to-Read asks for digits, and the model writes «πέντε κορυφές» as «5 κορυφές»:
# without this the guard called that an invented number and threw the rewrite away (easy_ab pilot: most rejections).
# «ένα/μία» is left out on purpose: it is usually the article, and counting it would let an invented «1» through.
_NUM_WORDS = {
    "μηδεν": 0, "δυο": 2, "δυομιση": 2.5, "τρια": 3, "τρεισ": 3, "τριων": 3, "τεσσερα": 4, "τεσσερισ": 4, "τεσσαρων": 4,
    "πεντε": 5, "εξι": 6, "επτα": 7, "εφτα": 7, "οκτω": 8, "οχτω": 8, "εννεα": 9, "εννια": 9, "δεκα": 10, "εντεκα": 11,
    "δωδεκα": 12, "δεκατρια": 13, "δεκατρεισ": 13, "δεκατεσσερα": 14, "δεκατεσσερισ": 14, "δεκαπεντε": 15,
    "δεκαεξι": 16, "δεκαεπτα": 17, "δεκαεφτα": 17, "δεκαοκτω": 18, "δεκαοχτω": 18, "δεκαεννεα": 19, "δεκαεννια": 19,
    "εικοσι": 20, "τριαντα": 30, "σαραντα": 40, "πενηντα": 50, "εξηντα": 60, "εβδομηντα": 70, "ογδοντα": 80,
    "ενενηντα": 90, "εκατο": 100, "εκατον": 100, "διακοσια": 200, "τριακοσια": 300, "τετρακοσια": 400,
    "πεντακοσια": 500, "εξακοσια": 600, "επτακοσια": 700, "οκτακοσια": 800, "εννιακοσια": 900, "χιλια": 1000,
}
_THOUSANDS = {"χιλιαδεσ", "χιλιαδων"}


def spoken_numbers(text: str) -> set[str]:
    """Numbers written in Greek words, as digit strings: «είκοσι πέντε» -> {"25"}, «δύο χιλιάδες» -> {"2000"}."""
    out, cur, last = set(), None, None
    for w in [norm(x) for x in words(text)] + [""]:
        v = _NUM_WORDS.get(w)
        if w in _THOUSANDS and cur is not None:
            cur, last = cur * 1000, 1000
            continue
        if v is not None and (cur is None or (last is not None and v < last)):
            cur, last = (cur or 0) + v, v
            continue
        if cur is not None:
            out.add(str(int(cur)) if float(cur).is_integer() else str(cur))
        cur, last = (v, v) if v is not None else (None, None)
    return out


_TOKEN = re.compile(r"\d+(?:[.,]\d+)?|[^\W\d_]+")


def _counts(text: str) -> set[tuple[str, str]]:
    """(number, noun stem) for every number directly followed by a word: «πέντε κορυφές» / «5 κορυφές» -> ("5", "κορυφ")."""
    toks = _TOKEN.findall(text)
    out = set()
    for a, b in zip(toks, toks[1:]):
        v = a.replace(",", ".") if a[0].isdigit() else _NUM_WORDS.get(norm(a))
        if v is None or b[0].isdigit() or norm(b) in _NUM_WORDS or len(b) < 4:
            continue
        out.add((str(v), norm(b)[:5]))
    return out


def count_conflicts(original: str, rewritten: str) -> list[str]:
    """A count the rewrite gives a noun that the original counts differently: «πέντε κορυφές» … «2 κορυφές»."""
    orig = _counts(original)
    nouns = {s for _, s in orig}
    return sorted(f"{v} {s}…" for v, s in _counts(rewritten) if s in nouns and (v, s) not in orig)


def _present(item: str, out_norm: str, out_numbers: set[str]) -> bool:
    if _NUMBER.fullmatch(item):
        n = item.replace(",", ".")
        return n in out_numbers
    return norm(item) in out_norm


def _has_negation(text: str) -> bool:
    return any(norm(w) in NEGATIONS for w in words(text))


@dataclass
class Verdict:
    ok: bool
    missing: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    def note(self) -> str:
        parts = list(self.problems)
        if self.missing:
            parts.append("χάθηκαν: " + ", ".join(self.missing[:6]))
        return "; ".join(parts)


# Added after the seeded-error benchmark (tools/guard_bench.py) caught 0 % of these two kinds of error.
# Formula operators: their counts must not change ("=" -> "≠" flips a theorem). A minus only counts between spaces
# or digits, so hyphenated words ("μη-μηδενικές") are not operators.
_OPS = {"=": r"(?<![<>≤≥!≠])=(?!=)", "≠": "≠", "≤": "≤", "≥": "≥", "<": r"<(?!=)", ">": r"(?<!-)>(?!=)",
        "+": r"\+", "−": r"(?:(?<=\s)[-−](?=\s)|(?<=\d)[−](?=\d)|−)", "∈": "∈", "∉": "∉", "⇒": "⇒", "⇔": "⇔",
        "⊆": "⊆", "⊂": "⊂", "∪": "∪", "∩": "∩", "×": "×"}


# Operators a rewrite of plain prose may ADD: «το άθροισμα βγαίνει δεκατέσσερα, δηλαδή δύο επί επτά» -> «άθροισμα = 14
# = 2 × 7». Allowed only when the original has no operator at all (prose), and every number must still be grounded
# (check_rewrite). Comparisons (≠ < > ≤ ≥), set and logic symbols are never allowed to appear or change.
_PROSE_OK = {"=", "×", "+", "−"}


def operator_changes(original: str, rewritten: str) -> list[str]:
    out = []
    prose = not any(re.search(pat, original) for pat in _OPS.values())
    for op, pat in _OPS.items():
        a, b = len(re.findall(pat, original)), len(re.findall(pat, rewritten))
        if prose and op in _PROSE_OK and a == 0:
            continue
        if a != b and (a or b):
            out.append(f"«{op}» {a}→{b}")
    return out


# Opposites that turn a statement into its contrary (accent-free stems). Conservative: flags only when the original
# has one side, the rewrite has the other side, and the rewrite no longer has the original side.
ANTONYM_STEMS = [("αυξ", "μειω"), ("μεγιστ", "ελαχιστ"), ("μεγαλυτερ", "μικροτερ"), ("παντα", "ποτε"),
                 ("ανεξαρτητ", "εξαρτημεν"), ("συγκλιν", "αποκλιν"), ("αληθ", "ψευδ"), ("σωστ", "λαθ"),
                 ("θετικ", "αρνητικ"), ("πεπερασμεν", "απειρ"), ("μοναδικ", "πολλαπλ"), ("ακριβως", "περιπου"),
                 ("καλυτερ", "χειροτερ"), ("γρηγορ", "αργ"), ("ευκολ", "δυσκολ"), ("ανοιχτ", "κλειστ"),
                 ("εντος", "εκτος"), ("εσωτερικ", "εξωτερικ"), ("επιτρεπ", "απαγορευ"), ("χανει", "κρατα"),
                 ("εγγυαται", "αποκλειει"), ("αρτι", "περιττ"), ("πριν", "μετα"), ("εισοδ", "εξοδ"),
                 ("πληρ", "κεν"), ("ενεργ", "ανενεργ"), ("συνεχ", "ασυνεχ"), ("ταξινομημεν", "αταξινομητ")]


def antonym_flips(original: str, rewritten: str) -> list[str]:
    o = [norm(w) for w in words(original)]
    r = [norm(w) for w in words(rewritten)]

    def has(ws, stem):
        return any(w.startswith(stem) for w in ws)

    out = []
    for a, b in ANTONYM_STEMS:
        for x, y in ((a, b), (b, a)):
            # "ανενεργ" starts with "αν", not "ενεργ": prefix pairs are checked on whole stems, so no overlap issue
            if has(o, x) and not has(o, y) and has(r, y) and not has(r, x):
                out.append(f"{x}…→{y}…")
    return out


def check_rewrite(original: str, rewritten: str, *, max_growth: float = 2.5, check_words: bool = True) -> Verdict:
    problems: list[str] = []
    if not rewritten.strip():
        return Verdict(False, problems=["κενή απάντηση"])
    ow, rw = len(words(original)), len(words(rewritten))
    if ow >= 8 and rw < 0.35 * ow:
        problems.append("η απάντηση είναι πολύ μικρότερη από το πρωτότυπο (πιθανή παράλειψη)")
    if ow >= 4 and rw > max_growth * ow + 10:
        problems.append("η απάντηση είναι πολύ μεγαλύτερη από το πρωτότυπο (πιθανή προσθήκη)")
    if greek_ratio(original) >= 0.5 and greek_ratio(rewritten) < 0.5:
        problems.append("η απάντηση δεν είναι στα ελληνικά")
    if _has_negation(original) and not _has_negation(rewritten):
        problems.append("χάθηκε μια άρνηση (μπορεί να αντιστράφηκε το νόημα)")
    out_norm = norm(rewritten)
    out_numbers = {m.group().replace(",", ".") for m in _NUMBER.finditer(rewritten)} | spoken_numbers(rewritten)
    missing = [it for it in protected_items(original) if not _present(it, out_norm, out_numbers)]
    # numbers the model invented (a number the original wrote in words is not invented)
    in_numbers = {m.group().replace(",", ".") for m in _NUMBER.finditer(original)} | spoken_numbers(original)
    invented = sorted(out_numbers - in_numbers, key=len)
    if invented:
        problems.append("εμφανίστηκαν αριθμοί που δεν υπάρχουν στο πρωτότυπο: " + ", ".join(invented[:4]))
    conflicts = count_conflicts(original, rewritten)
    if conflicts:
        problems.append("ένας αριθμός μπήκε σε άλλο ουσιαστικό από το πρωτότυπο: " + ", ".join(conflicts[:3]))
    changed_ops = operator_changes(original, rewritten)
    if changed_ops:
        problems.append("άλλαξαν σύμβολα σε τύπο: " + ", ".join(changed_ops[:4]))
    flips = antonym_flips(original, rewritten)
    if flips:
        problems.append("μια λέξη έγινε το αντίθετό της (" + ", ".join(flips[:3]) + ")")
    if check_words and ow >= 8:
        from . import lexicon
        before, after = lexicon.rare_pct(original), lexicon.rare_pct(rewritten)
        # only NEW hard words count: the original's own word in another form («γράφο» -> «γράφος») is not harder
        stems = {norm(w)[:5] for w in words(original)}
        rw_words = words(rewritten)
        new_rare = [w for w in rw_words if lexicon.is_rare(w) and norm(w)[:5] not in stems]
        new_pct = round(100 * len(new_rare) / max(1, len(rw_words)), 1)
        if after > before + 4 and new_pct > 4:
            problems.append(f"πιο δύσκολες λέξεις από το πρωτότυπο (σπάνιες λέξεις {before}% → {after}%: "
                            + ", ".join(dict.fromkeys(new_rare[:4])) + ")")
    return Verdict(not problems and not missing, missing=missing, problems=problems)


def grounded(point: str, source: str) -> bool:
    """A summary point / glossary term may only use numbers, latin terms and acronyms found in the source."""
    src_norm = norm(source)
    src_numbers = {m.group().replace(",", ".") for m in _NUMBER.finditer(source)}
    for it in protected_items(point):
        if not _present(it, src_norm, src_numbers):
            return False
    return True


_PREAMBLE = re.compile(r"^\s*(ορίστε|ακολουθεί|εδώ είναι|το κείμενο|απλοποιημένο|here is|sure)[^\n:]{0,60}:\s*\n?",
                       re.I)


def clean_model_text(text: str) -> str:
    """Remove the polite wrapping models add: preambles, surrounding quotes, markdown bullets and bold."""
    t = _PREAMBLE.sub("", text.strip())
    t = t.strip().strip('"“”«»').strip()
    lines = []
    for ln in t.splitlines():
        ln = re.sub(r"^\s*(?:[-*•▪●]|\d+[.)])\s+", "", ln)
        ln = re.sub(r"(\*\*|__)(.+?)\1", r"\2", ln).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines)
