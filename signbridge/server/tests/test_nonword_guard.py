"""Unit tests for R0-1: never sign or fingerspell misheard non-words (short visible '?' mark instead)."""
from __future__ import annotations

import os
import sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import lemma  # noqa: E402
import matcher  # noqa: E402


def _mini_lib(tmp_path):
    lib_p = tmp_path / "library.json"
    lib_p.write_text(
        '{"signs": ['
        '{"id": "see", "gloss": "ΒΛΕΠΩ", "words": ["βλέπω"]},'
        '{"id": "come", "gloss": "ΕΡΧΟΜΑΙ", "words": ["έρχομαι"]},'
        '{"id": "monday", "gloss": "ΔΕΥΤΕΡΑ", "words": ["Δευτέρα"]},'
        '{"id": "uni", "gloss": "ΠΑΝΕΠΙΣΤΗΜΙΟ", "words": ["πανεπιστήμιο", "σχολή"]},'
        '{"id": "dress", "gloss": "ΦΟΡΕΜΑ", "words": ["φόρεμα"]},'
        '{"id": "matrix", "gloss": "ΠΙΝΑΚΑΣ", "words": ["πίνακας"]}'
        ']}',
        encoding="utf-8",
    )
    return matcher.SignLibrary(lib_p)


@pytest.mark.skipif(not lemma.available(), reason="lemma tables not present")
@pytest.mark.parametrize("misheard", [
    "αδενίσματα",
    "δενίσματα",
    "ιδανίσματα",
    "ειδενίσματα",
    "γραμμήκοσης",
    "αρτρίτις",
    "διάστης",
    "σχόλος",
    "φορείες",
    "φλαρπ",
])
def test_misheard_non_words_become_uncertain_question_mark_never_signed(tmp_path, misheard):
    lib = _mini_lib(tmp_path)
    toks = lib.match_words(f"έχουμε {misheard} πίνακα")
    got = [t for t in toks if t.get("word", "").lower() == misheard.lower()]
    assert len(got) == 1, f"expected token for {misheard}, got {toks}"
    assert got[0]["type"] == "uncertain"
    assert got[0]["mark"] == "?"
    assert got[0]["reason"] == "non_word"
    assert got[0]["confidence"] == 0.0
    assert got[0]["letters"] == []


@pytest.mark.skipif(not lemma.available(), reason="lemma tables not present")
def test_proper_names_numbers_known_words_and_unlisted_verbs_preserved(tmp_path):
    lib = _mini_lib(tmp_path)
    # Mid-sentence proper name -> still fingerspelled, NOT marked '?'
    toks_name = lib.match_words("ο πίνακας Ευδές")
    eudes = [t for t in toks_name if t.get("word") == "ευδές"]
    assert eudes and eudes[0]["type"] == "spell"
    # Known Greek word with lemma (not in mini library) -> still fingerspelled
    toks_known = lib.match_words("θεωρώ")
    assert toks_known[0]["type"] == "spell"
    # Number -> never marked '?'
    toks_num = lib.match_words("25")
    assert all(t["type"] != "uncertain" for t in toks_num)
    # Unlisted Greek verb form -> still safely matches verb entry
    toks_verb = lib.match_words("βλέπεις")
    assert toks_verb[0]["type"] == "sign" and toks_verb[0]["gloss"] == "ΒΛΕΠΩ"


@pytest.mark.skipif(not lemma.available(), reason="lemma tables not present")
def test_low_confidence_asr_token_becomes_uncertain(tmp_path):
    lib = _mini_lib(tmp_path)
    toks = lib.match_words("πίνακα θεωρώ", word_conf={"θεωρω": 0.20, "πινακα": 0.95})
    by_w = {t["word"]: t for t in toks}
    assert by_w["πίνακα"]["type"] == "sign" and by_w["πίνακα"]["confidence"] == 0.95
    assert by_w["θεωρώ"]["type"] == "uncertain" and by_w["θεωρώ"]["reason"] == "low_confidence"
