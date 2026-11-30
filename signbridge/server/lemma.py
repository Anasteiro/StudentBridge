"""Greek lemmatisation, with no third-party package to install.

Why this exists
---------------
The matcher used to find a sign by chopping suffixes off a word until something in the library
matched. On a real 97-minute lecture that guess was wrong 55 times: the character signed ΠΑΙΡΝΩ
("I take") every time the professor said "πάρα πολύ", ΑΛΛΑ ("but") for "άλλος" ("other"), ΘΕΩΡΙΑ
("theory") for "θεωρώ" ("I consider") and ΟΧΙ ("no") for "μήνα" ("month"). A wrong sign is worse
than no sign: a deaf viewer reads it as confident and has no way to tell it is nonsense.

A lemmatiser knows that "πάρα" is an adverb and not a form of "παίρνω", so those matches stop
being possible. It also finds forms no suffix rule ever could - "πω" and "πει" are both ΛΕΩ, "είχα"
is ΕΧΩ, "ήρθε" is ΕΡΧΟΜΑΙ.

Where the data comes from
-------------------------
The tables are spaCy's Greek lemmatiser data (spacy-lookups-data, Explosion AI, MIT licence):
`index` lists the real lemmas of each part of speech, `exc` holds irregular forms, and `rules`
rewrites a suffix. They ship here as one gzipped file, ~330 KB, so the server needs no spaCy, no
numpy and no model download - which matters, because this has to work on a laptop on demo day.

How a word is lemmatised
------------------------
Without a part-of-speech tagger we cannot know which rule set applies, so every rule set is tried
and a result is kept only if it lands on a word that `index` lists as a real lemma. That is
deliberately cautious: a word we cannot place returns nothing, and the caller falls back to its own
guess. Returning nothing is a normal answer here, not a failure.
"""
import gzip
import json
import unicodedata
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "el_lemma.json.gz"

# Verbs first: the rule sets overlap, and a word that is both a possible verb and a possible noun is
# far more often the verb in a lecture.
ORDER = ("verb", "noun", "adj", "propn")

_loaded = False
_rules: dict = {}
_index: dict = {}
_exc: dict = {}
_bare: dict = {}         # part of speech -> accent-free lemma -> the real, accented lemmas
_bare_exc: dict = {}     # accent-free irregular form -> its lemmas
_bare_rules: dict = {}   # the same suffix rules, written accent-free
_cache: dict = {}


def strip_accents(word: str) -> str:
    """Lower case, no accents, and a final sigma written like any other: "Μπορείς" -> "μπορεισ".

    Both halves matter. Greek typed on a keyboard often loses its accents, and the same word ends
    in ς at the end of a word and σ anywhere else - two characters that have to compare equal here
    or "μπορεις" would never meet the rule that rewrites "-εις" into "-ω".
    """
    bare = "".join(c for c in unicodedata.normalize("NFD", word.lower())
                   if unicodedata.category(c) != "Mn")
    return bare.replace("\u03c2", "\u03c3")


def _load():
    """Read the tables once, on first use, so importing this module stays free."""
    global _loaded, _rules, _index, _exc, _bare, _bare_exc, _bare_rules
    if _loaded:
        return
    _loaded = True
    try:
        with gzip.open(DATA, "rt", encoding="utf-8") as fh:
            payload = json.load(fh)
    except (OSError, ValueError):
        # No table, or a damaged one: every word simply has no known lemma and callers fall back.
        _rules, _index, _exc, _bare, _bare_exc, _bare_rules = {}, {}, {}, {}, {}, {}
        return
    _rules = payload.get("rules", {})
    _exc = payload.get("exc", {})
    _index = {pos: set(words) for pos, words in payload.get("index", {}).items()}
    # Greek reaches us with its accents from the speech engine but without them from a keyboard,
    # and "μπορεις" has to find ΜΠΟΡΩ exactly as "μπορείς" does. The same tables, read accent-free.
    for table in _exc.values():
        for form, out in table.items():
            _bare_exc.setdefault(strip_accents(form), []).extend(out)
    for pos, words in _index.items():
        view = _bare.setdefault(pos, {})
        for lemma in words:
            view.setdefault(strip_accents(lemma), []).append(lemma)
    for pos, pairs in _rules.items():
        _bare_rules[pos] = [(strip_accents(old), strip_accents(new)) for old, new in pairs]


def _candidates(word: str, bare: bool = False):
    """The same walk over the tables, read either with accents or without them."""
    if bare:
        hit = _bare_exc.get(word)
        if hit:
            return list(dict.fromkeys(hit))
        known = lambda pos, w: _bare.get(pos, {}).get(w)          # noqa: E731
    else:
        for table in _exc.values():
            if word in table:
                return list(table[word])
        known = lambda pos, w: [w] if w in _index.get(pos, ()) else None   # noqa: E731

    adv = known("adv", word)
    if adv:                                    # adverbs have no rules; they are their own lemma
        return list(adv)
    for pos in ORDER:
        already = known(pos, word)
        if already:
            return list(already)
    rules = _bare_rules if bare else _rules
    for pos in ORDER:
        found = []
        for old, new in rules.get(pos, []):
            if word.endswith(old) and len(word) - len(old) >= 2:
                candidate = word[: len(word) - len(old)] + new
                for real in known(pos, candidate) or ():
                    if real not in found:
                        found.append(real)
        if found:
            return found
    return []


def lemmas(word: str):
    """Every dictionary form `word` could be. Empty when the tables cannot place it."""
    if not word:
        return []
    key = word.lower()
    if key in _cache:
        return _cache[key]
    _load()
    out = _candidates(key)
    if not out:
        # The word may have arrived without its accents - from a keyboard, or an engine that drops
        # them. Read the same tables accent-free, where the rules still apply.
        out = _candidates(strip_accents(key), bare=True)
    if not out:
        out = list(_aorist_table().get(strip_accents(key), []))
    if not out:
        out = _sigmatic_verb_fallback(strip_accents(key))
    _cache[key] = out
    return out


_SIGMATIC_MAP = (
    ("ψ", ("πτω", "φω", "βω", "υω")),
    ("ξ", ("ζω", "γω", "κω", "χω", "χνω")),
    ("σ", ("ζω", "νω", "τω", "θω", "ω")),
)


def _sigmatic_verb_fallback(bare: str) -> list[str]:
    """Reconstruct regular Greek sigmatic aorist/subjunctive forms (e.g. ανακαλύψαμε -> ανακαλύπτω,
    παράξω -> παράγω) ONLY when the reconstructed present exists in the real Greek verb lexicon."""
    verbs = _bare.get("verb")
    if not verbs or len(bare) < 5:
        return []
    for end in _PAST + _SUBJ:
        if not bare.endswith(end):
            continue
        stem = bare[: -len(end)]
        if len(stem) < 3:
            continue
        for sig, presents in _SIGMATIC_MAP:
            if stem.endswith(sig) and len(stem) - len(sig) >= 2:
                root = stem[: -len(sig)]
                for p_end in presents:
                    hit = verbs.get(root + p_end)
                    if hit:
                        return list(dict.fromkeys(hit))
    return []


# Aorist forms of frequent verbs that the tables cannot place ("να φτιάξουμε", "έγραψα", "να μπει"):
# the aorist stem is irregular, so no suffix rule reaches the present. In two real lectures these were
# spelled even where the sign existed (15/11). Used ONLY when the tables return nothing for a word.
# (aorist stem, past stem with its augment, present) - all accent-free.
_AORISTS = """
βαλ εβαλ βάζω | φτιαξ εφτιαξ φτιάχνω | βρ βρηκ βρίσκω | μπ μπηκ μπαίνω | βγ βγηκ βγαίνω | φυγ εφυγ φεύγω
μαθ εμαθ μαθαίνω | καταλαβ καταλαβ καταλαβαίνω | ανεβ ανεβηκ ανεβαίνω | κατεβ κατεβηκ κατεβαίνω
τρεξ ετρεξ τρέχω | γραψ εγραψ γράφω | διαβασ διαβασ διαβάζω | ξεκινησ ξεκινησ ξεκινώ | δ ειδ βλέπω
παρ πηρ παίρνω | πι ηπι πίνω | φα εφαγ τρώω | ρωτησ ρωτησ ρωτώ | απαντησ απαντησ απαντώ | ακουσ ακουσ ακούω
δωσ εδωσ δίνω | πλυν επλυν πλένω | στειλ εστειλ στέλνω | τελειωσ τελειωσ τελειώνω | σκεφτ σκεφτηκ σκέφτομαι
θυμηθ θυμηθηκ θυμάμαι | ασχοληθ ασχοληθηκ ασχολούμαι | χασ εχασ χάνω | κλεισ εκλεισ κλείνω | ανοιξ ανοιξ ανοίγω
δειξ εδειξ δείχνω | τυπωσ τυπωσ τυπώνω | χρησιμοποιησ χρησιμοποιησ χρησιμοποιώ | αλλαξ αλλαξ αλλάζω
κατσ εκατσ κάθομαι | περασ περασ περνώ | γυρισ γυρισ γυρίζω | φερ εφερ φέρνω | πεσ επεσ πέφτω | μειν εμειν μένω
βοηθησ βοηθησ βοηθώ | προσπαθησ προσπαθησ προσπαθώ
"""
_SUBJ = ("ω", "εισ", "ει", "ουμε", "ουμ", "ετε", "ουν", "ουνε")
_PAST = ("α", "εσ", "ε", "αμε", "ατε", "αν", "ανε")
_aorist: dict = {}


def _aorist_table():
    if not _aorist:
        for entry in _AORISTS.replace("\n", "|").split("|"):
            parts = entry.split()
            if len(parts) == 3:
                aor, past, present = parts
                for form in [aor + e for e in _SUBJ] + [past + e for e in _PAST]:
                    _aorist.setdefault(form, [present])
    return _aorist


def available() -> bool:
    """Whether the tables actually loaded. Used by the tests and by /api/health."""
    _load()
    return bool(_index)
