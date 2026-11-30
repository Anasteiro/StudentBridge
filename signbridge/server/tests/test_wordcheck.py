"""The avatar never fingerspells what speech recognition invented (review R0-1). Words from 6 real K03 live runs."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import wordcheck  # noqa: E402

MISHEARD = ["χαρτιμένα", "ισοφανίσουμε", "παρολαμήξης", "τίπλη", "δένισματά", "μικς", "σύνοι", "πανεπιστήμιος",
            "γραμμήκοσης", "ουσίνοι", "αδένισματά", "ιδανίσματα", "ειδενίσματα"]
REAL = ["εφόσον", "αρχικό", "είτε", "αρχικά", "ώστε", "όσα", "καταλήξω", "βάση", "διανύσματα", "χώρου",
        "ανεξάρτητα", "πλήρως", "Νάκος"]
TERMS = wordcheck.stems_of("διανυσμάτων, γραμμική, κλιμακωτή, ανηγμένη, υποχώρος")


def test_every_known_mishearing_is_caught():
    assert [w for w in MISHEARD if wordcheck.is_real_word(w, TERMS)] == []


def test_real_words_names_and_lecture_terms_are_kept():
    assert [w for w in REAL if not wordcheck.is_real_word(w, TERMS)] == []
    assert wordcheck.is_real_word("γραμμικός", TERMS)          # rescued by the lecture's own stem «γραμμι…»


def test_only_spelled_tokens_change_and_they_show_a_question_mark():
    toks = [{"type": "sign", "word": "βάση"}, {"type": "spell", "word": "παρολαμήξης", "letters": [1]},
            {"type": "spell", "word": "διανύσματα", "letters": [1]}, {"type": "caption", "word": "AI", "reason": "acronym"}]
    out = wordcheck.mark_unclear(toks, TERMS)
    assert out[0] == toks[0] and out[2] == toks[2] and out[3] == toks[3]
    assert out[1] == {"type": "caption", "word": "?", "reason": "unclear", "heard": "παρολαμήξης", "letters": []}
