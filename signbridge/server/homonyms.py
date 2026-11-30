"""SA5: Context-aware Greek homonym & word-sense disambiguation for SignBridge.

Greek everyday words and university STEM terms often share the exact same spelling
(e.g., σώμα = human body vs algebraic field; ρίζα = plant root vs square/polynomial root;
μέση = human waist vs arithmetic mean; τελών = fees/taxes vs verb τελειώνω;
βιβλιάριο απορίας = indigence booklet vs απορία = question).

When the sign library only stores an everyday physical sign whose meaning contradicts
the technical/idiomatic sense in context, signing the wrong sense misleads Deaf students.
Each rule checks a narrow ±3-word context window in the same phrase:
  - if a right-sense gloss is specified and exists in the library, select it;
  - otherwise, block the wrong everyday sign so the term is fingerspelled cleanly
    instead of signed with the wrong meaning.

All rules are deterministic, inspectable, and carry a `rule` tag on affected tokens.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HomonymRule:
    name: str
    forms: frozenset[str]          # normalized Greek forms (accents stripped, ς -> σ)
    cues: frozenset[str]           # normalized ±3-word context cues in the same phrase
    blocked_glosses: frozenset[str]  # everyday glosses that are WRONG in this context
    preferred_gloss: str | None = None  # right-sense gloss if present in library, else spell
    reason: str = ""


HOMONYM_RULES: tuple[HomonymRule, ...] = (
    HomonymRule(
        name="teli_fees_not_finish",
        forms=frozenset({"τελων", "τελη"}),
        cues=frozenset({"κυκλοφοριασ", "φοιτητικα", "εξοφλησησ", "εξοφληση", "εφορια", "δημοτικα", "διδακτρα", "πληρωμη"}),
        blocked_glosses=frozenset({"ΤΕΛΕΙΩΝΩ"}),
        preferred_gloss=None,
        reason="τέλη/τελών = fees/taxes, not verb τελειώνω (finish)",
    ),
    HomonymRule(
        name="aporia_indigence_not_question",
        forms=frozenset({"αποριασ"}),
        cues=frozenset({"βιβλιαριο", "προνοια", "προνοιασ"}),
        blocked_glosses=frozenset({"ΑΠΟΡΙΑ"}),
        preferred_gloss="ΦΤΩΧΟΣ",
        reason="βιβλιάριο απορίας = indigence booklet (GSL Dataset: ΦΤΩΧΟΣ), not απορία (question)",
    ),
    HomonymRule(
        name="soma_algebraic_field",
        forms=frozenset({"σωμα", "σωματοσ", "σωματα", "σωματων"}),
        cues=frozenset({"πραγματικων", "μιγαδικων", "ρητων", "αριθμων", "αλγεβρικο", "διανυσματικο", "διανυσματικου", "βαθμωτα", "r", "c", "q", "f", "k"}),
        blocked_glosses=frozenset({"ΣΩΜΑ"}),
        preferred_gloss=None,
        reason="σώμα in algebra = scalar field, not human body (ΣΩΜΑ)",
    ),
    HomonymRule(
        name="riza_math_root",
        forms=frozenset({"ριζα", "ριζασ", "ριζεσ", "ριζων"}),
        cues=frozenset({"τετραγωνικη", "κυβικη", "πολυωνυμου", "εξισωσησ", "εξισωση", "αριθμου", "αριθμων", "αρνητικη", "θετικη", "διπλη", "πραγματικη"}),
        blocked_glosses=frozenset({"ΡΙΖΑ"}),
        preferred_gloss=None,
        reason="ρίζα in math = square/polynomial root, not plant root (ΡΙΖΑ)",
    ),
    HomonymRule(
        name="mesi_arithmetic_mean",
        forms=frozenset({"μεση", "μεσησ", "μεσο", "μεσου"}),
        cues=frozenset({"τιμη", "τιμησ", "τιμεσ", "οροσ", "ορο", "ορου", "αριθμητικη", "γεωμετρικη", "αποκλιση", "σταθμικη"}),
        blocked_glosses=frozenset({"ΜΕΣΗ"}),
        preferred_gloss=None,
        reason="μέση τιμή / μέσος όρος = statistical mean, not human waist (ΜΕΣΗ)",
    ),
    HomonymRule(
        name="metro_vector_norm",
        forms=frozenset({"μετρο", "μετρου", "μετρα"}),
        cues=frozenset({"διανυσματοσ", "διανυσματων", "διανυσμα", "νορμα", "ευκλειδειο", "απολυτη", "μιγαδικου"}),
        blocked_glosses=frozenset({"ΜΕΤΡΟ"}),
        preferred_gloss=None,
        reason="μέτρο διανύσματος = vector norm/magnitude, not meter stick (ΜΕΤΡΟ)",
    ),
    HomonymRule(
        name="logos_math_ratio",
        forms=frozenset({"λογοσ", "λογο", "λογου", "λογοι"}),
        cues=frozenset({"αριθμων", "μηκων", "πλευρων", "αναλογια", "κλασμα", "δυο", "μεταβολησ", "ισοσ", "σταθεροσ"}),
        blocked_glosses=frozenset({"ΑΙΤΙΑ"}),
        preferred_gloss=None,
        reason="λόγος in math = ratio, not cause/reason (ΑΙΤΙΑ)",
    ),
    HomonymRule(
        name="fyllo_worksheet_or_tree_node",
        forms=frozenset({"φυλλο", "φυλλα", "φυλλου", "φυλλων"}),
        cues=frozenset({"εργασιασ", "ασκησεων", "εξετασησ", "υπολογιστικου", "δεντρου", "δυαδικου", "κομβοσ", "γραφου"}),
        blocked_glosses=frozenset({"ΦΥΛΛΟ"}),
        preferred_gloss=None,
        reason="φύλλο εργασίας / δέντρου = worksheet or tree leaf node, not botanical leaf (ΦΥΛΛΟ)",
    ),
    HomonymRule(
        name="kleidi_cs_key",
        forms=frozenset({"κλειδι", "κλειδια", "κλειδιου", "κλειδιων"}),
        cues=frozenset({"κρυπτογραφησησ", "πινακα", "λεξικου", "βασησ", "δεδομενων", "πρωτευον", "ξενο", "δημοσιο", "ιδιωτικο", "αναζητησησ"}),
        blocked_glosses=frozenset({"ΚΛΕΙΔΙ"}),
        preferred_gloss=None,
        reason="κλειδί in CS = hash/database/crypto key, not door key (ΚΛΕΙΔΙ)",
    ),
)

_BY_FORM: dict[str, list[HomonymRule]] = {}
for _r in HOMONYM_RULES:
    for _f in _r.forms:
        _BY_FORM.setdefault(_f, []).append(_r)


def check_homonym(norm_tokens: list[str], idx: int, candidate_gloss: str, window: int = 3) -> HomonymRule | None:
    """Return the matching HomonymRule if `norm_tokens[idx]` triggers a sense conflict with `candidate_gloss`."""
    if not candidate_gloss or idx < 0 or idx >= len(norm_tokens):
        return None
    w = norm_tokens[idx]
    rules = _BY_FORM.get(w)
    if not rules:
        return None
    lo = max(0, idx - window)
    hi = min(len(norm_tokens), idx + window + 1)
    ctx = {norm_tokens[j] for j in range(lo, hi) if j != idx}
    g_upper = candidate_gloss.upper()
    for rule in rules:
        if g_upper in rule.blocked_glosses and (ctx & rule.cues):
            return rule
    return None
