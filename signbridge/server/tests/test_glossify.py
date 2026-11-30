"""The language-model layer may only ever turn a spelled word into one of our signs (or drop a filler).

A fake model stands in for Ollama, so every rule is checked without a model installed.
"""
import os
import socket
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import glossify  # noqa: E402
import matcher  # noqa: E402

LIB = matcher.SignLibrary()
GLOSS = "ΜΑΘΗΜΑ"
assert GLOSS in glossify.vocabulary(LIB)


@pytest.fixture(autouse=True)
def model_on(monkeypatch):
    monkeypatch.setitem(glossify.SETTINGS, "mode", "auto")
    monkeypatch.setitem(glossify.STATE, "down_until", 0.0)
    glossify._cache.clear()
    yield
    glossify._cache.clear()


def fake(answer, confirm=True):
    """A model that answers every word with answer(word) -> (sign, sure), and confirms (or not) in the check."""
    calls = []

    def chat(messages, schema, timeout):
        if "checks" in schema["properties"]:
            chat.checks.append(messages[-1]["content"])
            return {"checks": [{"same": confirm}] * schema["properties"]["checks"]["minItems"]}
        words = [w.strip("«»") for w in messages[-1]["content"].split("Λέξεις: ", 1)[1].split(", ")]
        calls.append(words)
        assert schema["properties"]["words"]["minItems"] == len(words)
        return {"words": [{"word": w, "meaning": "-", "sign": answer(w)[0], "sure": answer(w)[1]} for w in words]}
    chat.calls = calls
    chat.checks = []
    return chat


def kinds(tokens):
    return [(t["type"], t.get("gloss"), t.get("via")) for t in tokens]


def spelled(text):
    return [t["word"] for t in LIB.match_words(text) if t["type"] == "spell"]


def test_off_means_exactly_the_matcher(monkeypatch):
    monkeypatch.setitem(glossify.SETTINGS, "mode", "off")
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (GLOSS, True)))
    text = "ανακαλύπτουμε το μάθημα"
    assert glossify.improve(LIB, text, LIB.match_words(text)) == LIB.match_words(text)


def test_a_sure_answer_turns_a_spelled_word_into_our_sign(monkeypatch):
    assert spelled("ανακαλύπτουμε") == ["ανακαλύπτουμε"]
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (GLOSS, True)))
    out = glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))
    assert kinds(out) == [("sign", GLOSS, "llm")] and out[0]["word"] == "ανακαλύπτουμε"


def test_an_unsure_answer_is_ignored(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (GLOSS, False)))
    assert kinds(glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))) == [("spell", None, None)]


def test_a_gloss_we_do_not_have_is_rejected(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: ("ΑΝΥΠΑΡΚΤΟ", True)))
    assert kinds(glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))) == [("spell", None, None)]


def test_words_the_matcher_already_signs_are_never_sent(monkeypatch):
    chat = fake(lambda w: ("ΟΧΙ", True))
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    base = LIB.match_words("καλημέρα ανακαλύπτουμε")
    out = glossify.improve(LIB, "καλημέρα ανακαλύπτουμε", base)
    assert chat.calls == [["ανακαλύπτουμε"]]
    assert out[0] == base[0]


def test_negation_question_words_numbers_and_names_are_protected(monkeypatch):
    chat = fake(lambda w: (GLOSS, True))
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    text = "πού πήγε ο Γιώργος 25 φορές ποτέ"
    toks = LIB.match_words(text)
    glossify.improve(LIB, text, toks)
    sent = {w for c in chat.calls for w in c}
    assert not sent & {"πού", "γιώργος", "25", "ποτέ"}, sent


def test_only_fillers_may_be_dropped(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (glossify.SKIP, True)))
    out = glossify.improve(LIB, "βασικά ανακαλύπτουμε", LIB.match_words("βασικά ανακαλύπτουμε"))
    assert [t["word"] for t in out] == ["ανακαλύπτουμε"] and out[0]["type"] == "spell"


def test_two_neighbouring_words_for_one_sign_become_one_sign(monkeypatch):
    assert spelled("ανακαλύπτουμε ανακαλύψαμε") == ["ανακαλύπτουμε", "ανακαλύψαμε"]
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (GLOSS, True)))
    out = glossify.improve(LIB, "ανακαλύπτουμε ανακαλύψαμε", LIB.match_words("ανακαλύπτουμε ανακαλύψαμε"))
    assert kinds(out) == [("sign", GLOSS, "llm")] and out[0]["word"] == "ανακαλύπτουμε ανακαλύψαμε"


@pytest.mark.parametrize("failure", [
    socket.timeout("timed out"), ConnectionRefusedError("refused"), ValueError("not json"),
])
def test_any_failure_gives_the_matcher_result(monkeypatch, failure):
    def broken(*a):
        raise failure
    monkeypatch.setattr(glossify, "ollama_chat", broken)
    base = LIB.match_words("ανακαλύπτουμε")
    assert glossify.improve(LIB, "ανακαλύπτουμε", base) == base


def test_a_model_that_is_not_running_is_not_asked_again_for_a_while(monkeypatch):
    calls = []

    def refused(*a):
        calls.append(1)
        raise ConnectionRefusedError("refused")
    monkeypatch.setattr(glossify, "ollama_chat", refused)
    glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))
    glossify.improve(LIB, "ανακαλύψαμε", LIB.match_words("ανακαλύψαμε"))
    assert len(calls) == 1


def test_a_reply_with_the_wrong_number_of_answers_is_thrown_away(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", lambda m, s, t: {"words": []})
    base = LIB.match_words("ανακαλύπτουμε")
    assert glossify.improve(LIB, "ανακαλύπτουμε", base) == base


def test_a_reply_about_other_words_is_thrown_away(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", lambda m, s, t: {"words": [{"word": "άλλη", "sign": GLOSS, "sure": True}]})
    base = LIB.match_words("ανακαλύπτουμε")
    assert glossify.improve(LIB, "ανακαλύπτουμε", base) == base


def test_a_sign_the_second_check_does_not_confirm_stays_spelled(monkeypatch):
    chat = fake(lambda w: (GLOSS, True), confirm=False)
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    out = glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))
    assert kinds(out) == [("spell", None, None)]
    assert "ανακαλύπτουμε" in chat.checks[0] and GLOSS in chat.checks[0]


@pytest.mark.parametrize("gloss", ["ΕΓΩ", "ΤΙ", "ΠΩΣ", "ΟΧΙ", "1", "20"])
def test_the_model_may_not_bring_in_a_number_a_person_or_a_question(monkeypatch, gloss):
    if gloss not in glossify.vocabulary(LIB):
        pytest.skip(f"{gloss} not in this library")
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (gloss, True)))
    assert kinds(glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))) == [("spell", None, None)]


def test_one_misaligned_answer_loses_only_that_word(monkeypatch):
    def chat(messages, schema, timeout):
        if "checks" in schema["properties"]:
            return {"checks": [{"same": True}]}
        return {"words": [{"word": "κάτι άσχετο", "meaning": "-", "sign": GLOSS, "sure": True},
                          {"word": "ανακαλύψαμε", "meaning": "-", "sign": GLOSS, "sure": True}]}
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    out = glossify.improve(LIB, "ανακαλύπτουμε ανακαλύψαμε", LIB.match_words("ανακαλύπτουμε ανακαλύψαμε"))
    assert kinds(out) == [("spell", None, None), ("sign", GLOSS, "llm")]


def test_the_same_sentence_is_answered_from_the_cache(monkeypatch):
    chat = fake(lambda w: (GLOSS, True))
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    for _ in range(3):
        glossify.improve(LIB, "ανακαλύπτουμε", LIB.match_words("ανακαλύπτουμε"))
    assert len(chat.calls) == 1


def test_the_schema_allows_only_our_glosses_and_the_two_keywords():
    allowed = set(glossify.schema(LIB, 2)["properties"]["words"]["items"]["properties"]["sign"]["enum"])
    assert allowed == set(glossify.vocabulary(LIB)) | {glossify.SKIP, glossify.SPELL}


def test_examples_come_from_the_training_part_only():
    test_texts = {p["text"] for p in __import__("json").load(open(glossify.PAIRS_FILE, encoding="utf-8"))["pairs"]
                  if p["split"] != "train"}
    assert glossify.train_pairs() and not {p["text"] for p in glossify.train_pairs()} & test_texts


def test_the_split_keeps_each_sentence_and_gloss_sequence_in_one_part():
    import json
    pairs = json.load(open(glossify.PAIRS_FILE, encoding="utf-8"))["pairs"]
    for key in ("text", "gloss"):
        parts = {}
        for p in pairs:
            parts.setdefault(p[key], set()).add(p["split"])
        assert all(len(v) == 1 for v in parts.values()), key


def test_the_scorer_reads_directional_verbs_and_numbered_variants():
    import eval_glossify as ev
    assert ev.ref_key("ΕΓΩ_ΔΙΝΩ_ΕΣΕΝΑ") == "ΔΙΝΩ"
    assert ev.ref_key("ΓΙΑΤΡΟΣ(2)") == "ΓΙΑΤΡΟΣ" and ev.ref_key("ΕΓΩ(10") == "ΕΓΩ"
    assert ev.ref_key("ΔΕΝ_ΕΧΩ") == "ΔΕΝ ΕΧΩ"          # a different sign, not ΕΧΩ
    assert ev.our_key("ΒΟΗΘΑΩ") == "ΒΟΗΘΩ"


@pytest.mark.parametrize("word,gloss,trap", [
    ("προχωρήσουμε", "ΠΡΟΣΕΧΩ", True), ("ιατρικές", "ΙΑΝΟΥΑΡΙΟΣ", True), ("διαβατήριο", "ΔΙΑΒΑΖΩ", True),
    ("έκδοση", "ΕΚΤΥΠΩΝΩ", True), ("φέρω", "ΦΕΡΝΩ", False), ("αρρώστησα", "ΑΡΡΩΣΤΟΣ", False), ("χάσατε", "ΧΑΝΩ", False),
])
def test_a_sign_that_only_starts_like_the_word_is_refused(word, gloss, trap):
    """The mistakes of the first real run (Krikri, 15/11) and the right answers next to them."""
    assert glossify.looks_alike_only(LIB, word, gloss) is trap


def test_the_same_sign_is_not_repeated_next_to_itself(monkeypatch):
    monkeypatch.setattr(glossify, "ollama_chat", fake(lambda w: (GLOSS, True)))
    text = "ανακαλύπτουμε μάθημα"
    base = LIB.match_words(text)
    assert base[1]["gloss"] == GLOSS
    out = glossify.improve(LIB, text, base)
    assert [t.get("gloss") for t in out].count(GLOSS) == 1


def big_library(tmp_path, n=2000):
    signs = [{"id": f"x{i}", "gloss": f"ΛΕΞΗ{i}", "words": [f"λέξη{i}"]} for i in range(n)]
    signs.append({"id": "prog", "gloss": "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ", "words": ["προγραμματισμός", "προγραμματίζω"]})
    p = tmp_path / "library.json"
    p.write_text(__import__("json").dumps({"signs": signs}), encoding="utf-8")
    return matcher.SignLibrary(p)


def test_a_small_library_is_offered_whole_exactly_as_before(tmp_path):
    small = big_library(tmp_path, n=50)          # not the installed library: the team's has >1000 signs
    assert glossify.shortlist(small, ["ανακαλύπτουμε"]) == glossify.vocabulary(small)


def test_a_huge_library_is_cut_to_a_shortlist_that_still_holds_the_right_sign(tmp_path):
    big = big_library(tmp_path)
    assert len(glossify.vocabulary(big)) > 2000
    for word in ("προγραμματισμού", "προγραμματίζουμε"):
        got = glossify.shortlist(big, [word])
        assert len(got) <= glossify.VOCAB_LIMIT
        assert "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ" in got, word
    assert glossify.shortlist(big, ["προγραμματισμού"]) == glossify.shortlist(big, ["προγραμματισμού"])


def test_the_shortlist_keeps_the_signs_real_signers_use_most(tmp_path):
    got = glossify.shortlist(big_library(tmp_path), ["ανύπαρκτηλέξη"])
    assert len(got) == glossify.VOCAB_LIMIT


def test_the_schema_and_the_prompt_offer_the_same_shortlist(tmp_path):
    big = big_library(tmp_path)
    offered = glossify.shortlist(big, ["προγραμματισμού"])
    allowed = set(glossify.schema(big, 1, offered)["properties"]["words"]["items"]["properties"]["sign"]["enum"])
    assert allowed == set(offered) | {glossify.SKIP, glossify.SPELL}
    text = glossify.build_messages(big, "ο προγραμματισμός", ["προγραμματισμού"], offered)[0]["content"]
    assert "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ" in text and "ΛΕΞΗ1999" not in text


def test_the_model_is_asked_only_about_what_was_offered(monkeypatch, tmp_path):
    big = big_library(tmp_path)
    seen = {}

    def chat(messages, schema, timeout):
        if "checks" in schema["properties"]:
            return {"checks": [{"same": True}]}
        seen["enum"] = schema["properties"]["words"]["items"]["properties"]["sign"]["enum"]
        return {"words": [{"word": "προγραμματισμού", "meaning": "-", "sign": "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ", "sure": True}]}
    monkeypatch.setattr(glossify, "ollama_chat", chat)
    got = glossify.ask(big, "μιλάμε για προγραμματισμού", ["προγραμματισμού"])
    assert got == {0: "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ"}
    assert len(seen["enum"]) <= glossify.VOCAB_LIMIT + 2 and "ΛΕΞΗ1999" not in seen["enum"]
