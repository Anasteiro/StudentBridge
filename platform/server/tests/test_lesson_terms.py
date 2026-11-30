"""The lecture's own key terms, for live captions: frequent in THIS lecture's slides, uncommon in everyday Greek.
Measured: live mode misheard «διανύσματα» every time without them (signbridge/docs/MEASUREMENTS.md)."""
from unibridge import lexicon
from unibridge.terms import key_terms

SLIDES = [
    "Διανύσματα και βάσεις. Ένα σύνολο διανυσμάτων είναι βάση όταν τα διανύσματα είναι γραμμικώς ανεξάρτητα.",
    "Σήμερα στο μάθημα: η ορίζουσα ενός πίνακα. Η ορίζουσα είναι μηδέν όταν οι στήλες είναι εξαρτημένες.",
    "Παράδειγμα: τα διανύσματα e1, e2 παράγουν τον χώρο. Η ορίζουσα του πίνακα είναι 1.",
    "Σήμερα θα δούμε και ένα παράδειγμα στο μάθημα.",
]


def test_lecture_terms_first_everyday_words_never():
    terms = key_terms(SLIDES, n=8)
    low = [t.lower() for t in terms]
    assert low[0] in ("διανύσματα", "ορίζουσα")
    assert "διανύσματα" in low and "ορίζουσα" in low
    for everyday in ("σήμερα", "μάθημα", "παράδειγμα", "είναι", "όταν"):
        assert everyday not in low, everyday


def test_one_form_per_word_and_a_hard_size_limit():
    terms = key_terms(SLIDES * 50, n=5)
    assert len(terms) <= 5
    keys = [lexicon.strip_accents(t.lower()).rstrip("σς") for t in terms]
    assert len(set(k[:6] for k in keys)) == len(keys)          # «διανύσματα»/«διανυσμάτων» counted as one
    assert len(", ".join(key_terms(SLIDES * 50, n=60))) <= 400  # fits Whisper's prompt with room to spare


def test_nothing_in_nothing_out():
    assert key_terms([], n=10) == []
    assert key_terms(["", "   "], n=10) == []
