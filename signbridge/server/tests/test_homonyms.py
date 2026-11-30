"""SA5 unit tests: 1 test per homonym rule + genitive article vs possessive + real academic words."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("LLM", "off")
import homonyms  # noqa: E402
import matcher  # noqa: E402

ENTRIES = [
    ("finish", "ΤΕΛΕΙΩΝΩ", ["τελειώνω", "τέλος"]),
    ("question", "ΑΠΟΡΙΑ", ["απορία"]),
    ("poor", "ΦΤΩΧΟΣ", ["φτωχός"]),
    ("body", "ΣΩΜΑ", ["σώμα"]),
    ("root", "ΡΙΖΑ", ["ρίζα"]),
    ("waist", "ΜΕΣΗ", ["μέση"]),
    ("meter", "ΜΕΤΡΟ", ["μέτρο"]),
    ("reason", "ΑΙΤΙΑ", ["λόγος", "αιτία"]),
    ("leaf", "ΦΥΛΛΟ", ["φύλλο"]),
    ("key", "ΚΛΕΙΔΙ", ["κλειδί"]),
    ("his", "ΔΙΚΟ_ΤΟΥ", []),
    ("hers", "ΔΙΚΟ_ΤΗΣ", []),
    ("yours", "ΔΙΚΟ_ΣΟΥ", []),
    ("book", "ΒΙΒΛΙΟ", ["βιβλίο"]),
    ("board", "ΠΙΝΑΚΑΣ", ["πίνακας", "πίνακα"]),
    ("line", "ΓΡΑΜΜΗ", ["γραμμή", "γραμμές"]),
    ("duration", "ΔΙΑΡΚΕΙΑ", ["διάρκεια"]),
    ("here", "ΕΔΩ", ["εδώ"]),
    ("number", "ΑΡΙΘΜΟΣ", ["αριθμός", "αριθμών"]),
    ("two", "ΔΥΟ", ["δύο"]),
]


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    d = tmp_path_factory.mktemp("signs")
    (d / "library.json").write_text(
        json.dumps({"signs": [{"id": i, "gloss": g, "words": w, "pack": "t"} for i, g, w in ENTRIES]}, ensure_ascii=False),
        encoding="utf-8",
    )
    (d / "poses").mkdir()
    for i, *_ in ENTRIES:
        (d / "poses" / f"{i}.json").write_text('{"fps": 25, "frames": [{}]}', encoding="utf-8")
    return matcher.SignLibrary(d / "library.json")


def _glosses(lib, text):
    return [t.get("gloss") for t in lib.match(text) if t.get("type") == "sign"]


def test_every_homonym_rule_has_distinct_name():
    names = [r.name for r in homonyms.HOMONYM_RULES]
    assert len(names) == len(set(names)) >= 9


def test_teli_fees_not_finish(lib):
    assert "ΤΕΛΕΙΩΝΩ" not in _glosses(lib, "βεβαίωση εξόφλησης τελών κυκλοφορίας")
    assert "ΤΕΛΕΙΩΝΩ" in _glosses(lib, "φτάσαμε στο τέλος")


def test_aporia_indigence_not_question(lib):
    g = _glosses(lib, "βιβλιάριο απορίας από την πρόνοια")
    assert "ΑΠΟΡΙΑ" not in g and "ΦΤΩΧΟΣ" in g
    assert "ΑΠΟΡΙΑ" in _glosses(lib, "έχω μια απορία")


def test_soma_algebraic_field(lib):
    assert "ΣΩΜΑ" not in _glosses(lib, "το σώμα πραγματικών αριθμών")
    assert "ΣΩΜΑ" in _glosses(lib, "το ανθρώπινο σώμα πονάει")


def test_riza_math_root(lib):
    assert "ΡΙΖΑ" not in _glosses(lib, "τετραγωνική ρίζα αριθμού")
    assert "ΡΙΖΑ" in _glosses(lib, "η ρίζα του δέντρου")


def test_mesi_arithmetic_mean(lib):
    assert "ΜΕΣΗ" not in _glosses(lib, "υπολογίζουμε τη μέση τιμή")
    assert "ΜΕΣΗ" in _glosses(lib, "πονάει η μέση μου")


def test_metro_vector_norm(lib):
    assert "ΜΕΤΡΟ" not in _glosses(lib, "το μέτρο διανύσματος")
    assert "ΜΕΤΡΟ" in _glosses(lib, "ένα μέτρο ύψος")


def test_logos_math_ratio(lib):
    assert "ΑΙΤΙΑ" not in _glosses(lib, "ο λόγος δύο αριθμών")
    assert "ΑΙΤΙΑ" in _glosses(lib, "ποιος είναι ο λόγος που ήρθες;")


def test_fyllo_worksheet_or_tree_node(lib):
    assert "ΦΥΛΛΟ" not in _glosses(lib, "φύλλο εργασίας μαθηματικών")
    assert "ΦΥΛΛΟ" in _glosses(lib, "έπεσε ένα φύλλο από το δέντρο")


def test_kleidi_cs_key(lib):
    assert "ΚΛΕΙΔΙ" not in _glosses(lib, "δημόσιο κλειδί κρυπτογράφησης")
    assert "ΚΛΕΙΔΙ" in _glosses(lib, "έχασα το κλειδί της πόρτας")


def test_genitive_article_not_signed_as_possessive(lib):
    # "του πίνακα" / "του διαβατηρίου" = definite article, NOT "ΔΙΚΟ_ΤΟΥ"
    assert "ΔΙΚΟ_ΤΟΥ" not in _glosses(lib, "οι γραμμές του πίνακα")
    assert "ΔΙΚΟ_ΤΟΥ" not in _glosses(lib, "η διάρκεια του διαβατηρίου")
    # Real possessives still work!
    assert "ΔΙΚΟ_ΤΟΥ" in _glosses(lib, "το βιβλίο του είναι εδώ")
    assert "ΔΙΚΟ_ΣΟΥ" in _glosses(lib, "το βιβλίο σου είναι εδώ")


def test_real_academic_greek_words_not_marked_uncertain(lib):
    # Real Greek words present in el_words.txt.gz (κλάση, τύπος) must spell, not become '?'
    for w in ("κλάση", "τύπος"):
        tok = lib.match_words(w)[0]
        assert tok["type"] == "spell", f"{w} wrongly became {tok}"
    # True Whisper non-words still become '?'
    for nw in ("αδένισματά", "παρολαμήξης", "χαρτιμένα"):
        tok = lib.match_words(nw)[0]
        assert tok["type"] == "uncertain" and tok["mark"] == "?"
