"""salience: negation, question words, numbers and lecture terms are marked key; nothing else is."""
import salience


class Lib:
    numbers = {5: {"id": "five"}}
    entries = {"graph": {"pack": "lecture"}, "library": {"pack": "sts"}}


def key(**t):
    return salience.why_key(dict({"type": "sign"}, **t), {"five"}, {k: v["pack"] for k, v in Lib.entries.items()})


def test_each_reason():
    assert key(word="δεν", gloss="ΟΧΙ") == "negation"
    assert key(word="πού", gloss="ΠΟΥ") == "question"
    assert key(word="5", gloss="ΠΕΝΤΕ", id="five") == "number"
    assert key(word="γράφος", gloss="ΓΡΑΦΗΜΑ", id="graph") == "lecture"


def test_ordinary_signs_and_non_signs_are_not_key():
    assert key(word="βιβλιοθήκη", gloss="ΒΙΒΛΙΟΘΗΚΗ", id="library") is None
    assert salience.why_key({"type": "spell", "word": "δεν"}, set(), {}) is None


def test_mark_adds_the_reason_in_place():
    toks = [{"type": "sign", "word": "δεν", "gloss": "ΟΧΙ"}, {"type": "sign", "word": "έχει", "gloss": "ΕΧΩ"}]
    assert salience.mark(Lib, toks) is toks
    assert toks[0]["key"] == "negation" and "key" not in toks[1]
