"""Fillers are skipped even when a comma makes them a phrase of their own (two real lectures, 15/11)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import matcher  # noqa: E402

LIB = matcher.SignLibrary()


def words(text):
    return [t["word"].lower() for t in LIB.match(text)]


def test_a_filler_cut_off_by_a_comma_is_still_skipped():
    assert "λοιπόν" not in words("Λοιπόν, να σας συστηθώ.")
    assert "λοιπόν" not in words("Λοιπόν... πάμε")


def test_a_single_word_on_its_own_is_still_signed_or_spelled():
    assert words("Λοιπόν") == ["λοιπόν"]
    assert words("Η") == ["η"]


def test_relative_pronouns_are_skipped():
    assert not {"οποίος", "οποία", "οποίο"} & set(words("ο πίνακας ο οποίος, η λίστα η οποία, το μάθημα το οποίο"))
