"""Sentence timing and non-manual markers (server/prosody.py)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matcher  # noqa: E402
import prosody  # noqa: E402


def _lib():
    """A library with no signs: every word is fingerspelled, which is fine here - we are
    testing the sentence markers, not the word matching."""
    lib = matcher.SignLibrary.__new__(matcher.SignLibrary)
    lib.entries, lib.words, lib.stems, lib.phrases, lib.lemmas = {}, {}, {}, {}, {}
    lib.max_phrase, lib.letter_imgs = 1, {}
    return lib


def test_split_keeps_the_punctuation_that_carries_the_grammar():
    assert prosody.split_phrases("Αύριο, πού πηγαίνεις;") == [("Αύριο", ","), ("πού πηγαίνεις", ";")]
    assert prosody.split_phrases("") == []
    assert prosody.split_phrases("   ") == []


def test_question_kinds():
    assert prosody.phrase_kind("θέλεις καφέ", ";") == "question-polar"
    assert prosody.phrase_kind("πού πηγαίνεις", ";") == "question-content"
    assert prosody.phrase_kind("πόσο κάνει", "") == "question-content"   # short + wh word
    assert prosody.phrase_kind("δεν ξέρω", ".") == "statement"
    # a wh word inside a long statement must not turn it into a question
    assert prosody.phrase_kind("ξέρω πολύ καλά πού μένει ο γιατρός", ".") == "statement"


def test_polar_question_raises_the_brows_until_the_end():
    toks = _lib().match("Θέλεις καφέ;")
    assert toks, "expected tokens"
    assert all(t["nm"]["brow"] == prosody.BROW_POLAR for t in toks)
    assert toks[-1]["hold"] == prosody.HOLD_QUESTION


def test_content_question_furrows_and_leans_in():
    toks = _lib().match("Πού πηγαίνεις;")
    assert all(t["nm"]["brow"] == prosody.BROW_CONTENT for t in toks)
    assert all(t["nm"]["head"] == "forward" for t in toks)


def test_headshake_starts_at_the_negation_and_spreads():
    toks = _lib().match("Εγώ δεν ξέρω.")
    words = [t["word"] for t in toks]
    i = words.index("δεν")
    assert all(t["nm"]["head"] is None for t in toks[:i])
    assert all(t["nm"]["head"] == "shake" for t in toks[i:])


def test_short_opening_phrase_is_a_topic():
    toks = _lib().match("Αύριο, πηγαίνω νοσοκομείο.")
    assert toks[0]["nm"]["brow"] == prosody.BROW_TOPIC
    assert toks[0]["nm"]["head"] == "tilt"
    assert toks[0]["pause"] == prosody.PAUSE_COMMA
    assert toks[-1]["nm"]["brow"] == 0.0  # the marker is released after the comma


def test_last_sign_of_a_sentence_is_lengthened_and_nothing_follows_it():
    toks = _lib().match("Πηγαίνω νοσοκομείο.")
    assert toks[-1]["rate"] == prosody.RATE_FINAL
    assert toks[-1]["hold"] == prosody.HOLD_SENTENCE
    assert toks[-1]["pause"] == 0, "no pause after the final sign of the whole text"


def test_every_token_carries_the_full_set_of_fields():
    for t in _lib().match("Ναι, ευχαριστώ πολύ!"):
        assert set(["nm", "rate", "hold", "pause", "phrase"]) <= set(t)
        assert -1.0 <= t["nm"]["brow"] <= 1.0


def test_yes_nods():
    toks = _lib().match("Ναι.")
    assert toks[0]["nm"]["head"] == "nod"


def test_empty_and_punctuation_only_text_is_safe():
    assert _lib().match("") == []
    assert _lib().match("...") == []
    assert _lib().match(";;;") == []


def test_no_punctuation_is_not_a_question():
    """A phrase with no mark at all used to count as a question ('' is 'in' every string),
    which raised the eyebrows on every typed word."""
    import prosody
    assert prosody.phrase_kind("καλημέρα", "") == "statement"
    toks = prosody.annotate([("ζω", "", [{"type": "sign", "word": "ζω"}])])
    assert toks[0]["nm"] == {"brow": 0.0, "head": None}
    assert toks[0]["hold"] == prosody.HOLD_SENTENCE          # still the end of the utterance
    assert prosody.phrase_kind("έρχεσαι", ";") == "question-polar"


def test_accent_decides_between_when_and_never():
    import prosody
    assert prosody.phrase_kind("πότε έρχεσαι", ";") == "question-content"
    never = prosody.annotate([("δεν πάω ποτέ", ".", [{"word": "πάω"}, {"word": "ποτέ"}])])
    assert never[1]["nm"]["head"] == "shake"
    when = prosody.annotate([("πότε έρχεσαι", ";", [{"word": "πότε"}, {"word": "έρχεσαι"}])])
    assert when[0]["nm"]["head"] == "forward" and when[1]["nm"]["head"] == "forward"   # no headshake
    assert prosody.phrase_kind("το βιβλίο που διάβασα", ".") == "statement"           # που = that
    assert prosody.phrase_kind("πού μένεις", "") == "question-content"                 # accent says "where"


def test_a_greeting_before_a_comma_is_not_a_topic():
    import prosody
    toks = prosody.annotate([("Καλησπέρα", ",", [{"word": "καλησπέρα"}]), ("τι κάνετε", ";", [{"word": "τι"}, {"word": "κάνετε"}])])
    assert toks[0]["nm"] == {"brow": 0.0, "head": None}
    toks = prosody.annotate([("Αύριο", ",", [{"word": "αύριο"}]), ("πηγαίνω σχολείο", ".", [{"word": "πηγαίνω"}])])
    assert toks[0]["nm"]["head"] == "tilt"


def test_coverage_counts_only_signs_with_a_recording():
    from matcher import coverage
    toks = [{"type": "sign", "pose": "/poses/a.json"}, {"type": "sign", "pose": None, "clip": None}, {"type": "spell"}, {"type": "sign", "clip": "/clips/b.mp4"}]
    assert coverage(toks) == 50


def test_known_sign_without_recording_carries_letters_to_fingerspell(tmp_path):
    import json
    import matcher
    lib = tmp_path / "library.json"
    lib.write_text(json.dumps({"signs": [{"id": "zz-test-none", "gloss": "ΚΑΝΩ", "words": ["κάνω"]}]}), encoding="utf-8")
    tok = matcher.SignLibrary(lib).match_words("κάνω")[0]
    assert tok["type"] == "sign" and tok["pose"] is None
    assert [L["ch"] for L in tok["letters"]] == ["Κ", "Α", "Ν", "Ω"]
