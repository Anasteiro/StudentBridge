"""Greek lemmatisation, and the wrong signs it exists to prevent.

Not every surprising match is a fault: the library deliberately files "τέλος" under ΤΕΛΕΙΩΝΩ and
"διαφορά" under ΔΙΑΦΟΡΕΤΙΚΟ, so reaching those signs from "τέλη" and "διαφορές" is the vocabulary
doing its job. The cases below are the ones where no listed word shares the lemma at all.

Every case named here was measured on a real 97-minute NKUA linear-algebra lecture. The matcher
used to reach a sign by chopping suffixes until something matched, and on that lecture the guess
was confidently wrong 55 times - the character signed "I TAKE" for "πάρα πολύ", "BUT" for "άλλος",
"THEORY" for "θεωρώ" and "NO" for "μήνα". These tests keep each of those from coming back, and
check that the forms only a lemmatiser can reach ("πω" -> ΛΕΩ, "είχα" -> ΕΧΩ) keep working.
"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import lemma  # noqa: E402
import matcher  # noqa: E402

pytestmark = pytest.mark.skipif(not lemma.available(), reason="lemma tables not present")


def gloss(text):
    """What the character actually performs for `text`, sign by sign."""
    return [t.get("gloss") or t["word"] for t in matcher.SignLibrary().match_words(text)]


# ---- the lemmatiser itself -------------------------------------------------

def test_a_word_is_reduced_to_its_dictionary_form():
    assert "μπορώ" in lemma.lemmas("μπορείς")
    assert "έχω" in lemma.lemmas("είχα")
    assert "μήνας" in lemma.lemmas("μήνα")


def test_irregular_forms_no_suffix_rule_could_reach():
    # These share no ending with their lemma at all; only the exception table knows them.
    assert "λέω" in lemma.lemmas("πω")
    assert "λέω" in lemma.lemmas("πει")
    assert "έρχομαι" in lemma.lemmas("ήρθε")
    assert "βλέπω" in lemma.lemmas("είδατε")


def test_greek_without_accents_lemmatises_the_same_way():
    """Speech gives us accents; a keyboard often does not, and ς and σ are the same letter."""
    for accented, bare in [("μπορείς", "μπορεισ"), ("είχα", "ειχα"), ("πινάκων", "πινακων")]:
        assert lemma.lemmas(accented) == lemma.lemmas(bare), accented


def test_a_word_the_tables_cannot_place_returns_nothing():
    """Not an error: the caller falls back to its own guess, and the matcher relies on that."""
    assert lemma.lemmas("φλαρπ") == []
    assert lemma.lemmas("") == []


def test_the_answer_does_not_depend_on_capitals():
    assert lemma.lemmas("Μπορείς") == lemma.lemmas("μπορείς")


# ---- the wrong signs, one test per word ------------------------------------

@pytest.mark.parametrize("phrase, word, never", [
    ("πάρα πολύ ωραία", "πάρα", "ΠΑΙΡΝΩ"),      # the adverb, not a form of "I take"
    ("άλλος πίνακας", "άλλος", "ΑΛΛΑ"),         # "other", not the conjunction "but"
    ("θεωρώ ότι ισχύει", "θεωρώ", "ΘΕΩΡΙΑ"),    # "I consider", not the noun "theory"
    ("τον μήνα αυτό", "μήνα", "ΟΧΙ"),           # "month", not "no"
    ("η μεριά αυτή", "μεριά", "ΜΕΡΑ"),          # "side", not "day"
])
def test_a_word_we_can_place_is_never_signed_as_something_else(phrase, word, never):
    assert never not in gloss(phrase), f"{word} still reaches {never}"


def test_a_known_word_with_no_sign_is_spelled_rather_than_guessed():
    """The whole point: when the lemmatiser places the word and the library has nothing for it,
    spelling is the honest answer. A guessed sign reads as confident and cannot be questioned."""
    out = matcher.SignLibrary().match_words("θεωρώ")
    assert out[0]["type"] == "spell"


# ---- what the lemmatiser buys ----------------------------------------------

@pytest.mark.parametrize("phrase, expected", [
    ("θα σας πω κάτι", "ΛΕΩ"),
    ("είχα δει", "ΕΧΩ"),
    ("να ξεκινήσουμε", "ΑΡΧΙΖΩ"),
])
def test_forms_the_old_suffix_rule_could_not_reach(phrase, expected):
    assert expected in gloss(phrase)


def test_plain_inflections_still_find_their_sign():
    """The common case has to keep working: these were already right and must stay right."""
    assert "ΠΙΝΑΚΑΣ" in gloss("πινάκων")
    assert "ΜΠΟΡΩ" in gloss("μπορείς")
    assert "ΕΧΩ" in gloss("έχεις")


# ---- the floor that makes the fallback safe --------------------------------

def test_the_library_is_indexed_looser_than_a_spoken_word_is_matched():
    """Asymmetric on purpose. The library holds dictionary forms, so chopping them back is safe;
    a word off the microphone gets one character less slack, which is what stops "πάρα" -> "παρ"."""
    assert matcher.STEM_FLOOR_MATCH > matcher.STEM_FLOOR_LIBRARY
    assert matcher.stem("πάρα", matcher.STEM_FLOOR_MATCH) == "πάρα"
    assert matcher.stem("παίρνω", matcher.STEM_FLOOR_LIBRARY) == "παίρν"


def test_the_suffix_fallback_still_catches_what_the_tables_miss():
    """"βλέπω" is simply absent from the lemma index, so the old rule is what finds it."""
    assert lemma.lemmas("βλέπεις") == []
    assert "ΒΛΕΠΩ" in gloss("βλέπεις")


def test_a_short_library_word_builds_no_bridge_from_a_made_up_lemma():
    """The tables have no entry for Greek conjunctions, so a noun rule rewrites "αλλά" into
    "αλλάς" - and "άλλες" lands on that same invented lemma. Indexing only longer library words by
    their dictionary form keeps "άλλες" from inheriting the sign for "but"."""
    assert lemma.lemmas("αλλά") == lemma.lemmas("άλλες")      # both reach the same invented noun
    assert "ΑΛΛΑ" not in gloss("άλλες οι γραμμές")
    assert "ΑΛΛΑ" in gloss("αλλά")                            # the real word still signs


@pytest.mark.parametrize("phrase, expected", [
    ("να το πάρω", "ΠΑΙΡΝΩ"), ("αν έρθει", "ΕΡΧΟΜΑΙ"), ("θα σας δώσει", "ΔΙΝΩ"), ("να το μάθει", "ΜΑΘΑΙΝΩ"),
])
def test_subjunctives_the_tables_do_not_list_still_find_their_verb(phrase, expected):
    """These were lost when the suffix floor went from 3 to 4; verb endings keep the old allowance."""
    assert expected in gloss(phrase)


def test_a_bare_stem_is_not_a_match():
    """"ούτε καν" is not "I do"."""
    assert "ΚΑΝΩ" not in gloss("ούτε καν")


def test_irregular_aorists_reach_their_present():
    """Spelled in two real lectures (15/11) even where the sign existed."""
    assert lemma.lemmas("φτιάξουμε") == ["φτιάχνω"]
    assert lemma.lemmas("έγραψα") == ["γράφω"]
    assert lemma.lemmas("βάλω") == ["βάζω"]
    assert lemma.lemmas("μπει") == ["μπαίνω"]
    assert lemma.lemmas("να") == ["να"]              # the table never overrides what the tables know
