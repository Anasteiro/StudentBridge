"""wordcheck.correct_terms: a non-word that sounds like one of the lecture's terms becomes that term; nothing else."""
import pytest

import wordcheck as W

# The K03 (linear algebra) lecture's terms, as the platform gives them to /ws/live
K03 = ("διανυσμάτων,γραμμική,μεταβλητές,κλιμακωτή,ανηγμένη,επαυξημένο,υποχώρος,γραμμοπράξεις,απαλοιφή,υπερεπίπεδο,"
       "ελεύθερες,αντικαταστήσω,μεταμορφώσω,πολυωνύμων,εφάρμοζα,θεώρημα,χαλάμε,εξάρτησης,υποσύνολο,διάσταση,θέτουμε,"
       "δεύτερης,προσθέτοντας,εξίσωση,πειρατής,συντελεστές,σταθερούς,λύσεων,ανεξάρτητα,μηδενοχώρου").split(",")


@pytest.mark.parametrize("heard,term", [
    ("δένισματά", "διανυσμάτων"), ("ιδανίσματα", "διανυσμάτων"), ("ειδενίσματα", "διανυσμάτων"),
    ("αδένισματά", "διανυσμάτων"), ("διευθύνσματα", "διανυσμάτων"), ("θεόρημα", "θεώρημα"),
])
def test_mishearings_of_lecture_terms_seen_live_are_corrected(heard, term):
    assert W.closest_term(heard, K03) == term


@pytest.mark.parametrize("heard", ["χαρτιμένα", "κρατημένα", "συνταγμένων", "παρολαμήξης", "ισοφανίσουμε", "μικς",
                                   "διάσπατον"])   # the last one is as close to διάσταση as to διανυσμάτων: ambiguous
def test_no_term_when_none_is_close_and_clear(heard):
    assert W.closest_term(heard, K03) is None


def test_text_is_corrected_and_real_words_and_names_are_left_alone():
    text, fixes = W.correct_terms("Μια βάση του χώρου που παράγουν τα δένισματά του, λέει ο Παπαδόπουλος.", K03)
    assert "διανυσμάτων" in text and "δένισματά" not in text
    assert fixes == [{"heard": "δένισματά", "to": "διανυσμάτων"}]
    assert "Παπαδόπουλος" in text and "βάση" in text
    assert W.correct_terms("τα δένισματά", []) == ("τα δένισματά", [])          # no lecture terms: unchanged


def test_k04_programming_lecture_corrections_and_false_positive_guard():
    k04 = ["στοίβα", "ακέραιοι", "χαρακτήρας", "μεταγλωττιστής", "πίνακας"]
    assert W.closest_term("ΣΤΙΒΑ", k04) == "στοίβα"
    assert W.closest_term("ακυραίους", k04) == "ακέραιοι"
    assert W.closest_term("χαρακτήνα", k04) == "χαρακτήρας"
    assert W.closest_term("μεταγλωτιστής", k04) == "μεταγλωττιστής"
    # Real verb «παραστήσω» (missing from the 39k list) scored 0.375 (d=3, len 8) against «χαρακτήρες»: must NOT be replaced.
    assert W.closest_term("παραστήσω", k04 + ["χαρακτήρες"]) is None
