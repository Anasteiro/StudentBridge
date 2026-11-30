"""gslplan-1: each rule does what its evidence says, logs itself, and can be switched off."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("LLM", "off")
import gslplan  # noqa: E402
import matcher  # noqa: E402

ENTRIES = [("want", "ΘΕΛΩ", ["θέλω"]), ("water", "ΝΕΡΟ", ["νερό"]), ("no", "ΟΧΙ", ["όχι", "δεν", "μην"]),
           ("where", "ΠΟΥ", ["πού", "που"]), ("library", "ΒΙΒΛΙΟΘΗΚΗ", ["βιβλιοθήκη"]), ("me", "ΕΓΩ", ["εγώ"]),
           ("you", "ΕΣΥ", ["εσύ", "εσείς"]), ("hello", "ΓΕΙΑ", ["γεια", "γεια σας"]), ("can", "ΜΠΟΡΩ", ["μπορώ"]),
           ("help", "ΒΟΗΘΩ", ["βοηθώ", "βοηθήσω"]), ("thanks", "ΕΥΧΑΡΙΣΤΩ", ["ευχαριστώ"]),
           ("buy", "ΑΓΟΡΑΖΩ", ["αγοράζω"]), ("bread", "ΨΩΜΙ", ["ψωμί"])]


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    d = tmp_path_factory.mktemp("signs")
    (d / "library.json").write_text(json.dumps({"signs": [{"id": i, "gloss": g, "words": w, "pack": "t"} for i, g, w in ENTRIES]},
                                               ensure_ascii=False), encoding="utf-8")
    (d / "poses").mkdir()
    for i, *_ in ENTRIES:   # every fixture sign is recorded (a tiny one-frame clip)
        (d / "poses" / f"{i}.json").write_text('{"fps": 25, "frames": [{}]}', encoding="utf-8")
    return matcher.SignLibrary(d / "library.json")


def run(lib, text, rules=None, monkeypatch=None):
    if monkeypatch is not None:
        monkeypatch.setenv("GSL_RULES", rules if rules is not None else "")
    plan, toks = lib.plan(text)
    return plan, [t.get("gloss") for t in toks]


def test_wh_final_with_punctuation(lib, monkeypatch):
    plan, g = run(lib, "Πού είναι η βιβλιοθήκη;", "", monkeypatch)
    assert g == ["ΒΙΒΛΙΟΘΗΚΗ", "ΠΟΥ"]
    rule = plan["clauses"][0]["rules"][0]
    assert rule["rule"] == "wh_final" and rule["evidence"] == "published-GSL" and "Koraka" in rule["source"]


def test_question_inferred_without_punctuation_is_flagged(lib, monkeypatch):
    plan, g = run(lib, "πού είναι η βιβλιοθήκη", "", monkeypatch)
    assert g[-1] == "ΠΟΥ"
    assert plan["clauses"][0]["rules"][0]["rule"] == "question_from_wh_word"


def test_negation_after_predicate_with_headshake_on_both(lib, monkeypatch):
    plan, g = run(lib, "Δεν θέλω νερό.", "", monkeypatch)
    assert g.index("ΟΧΙ") == g.index("ΘΕΛΩ") + 1
    toks = lib.match("Δεν θέλω νερό.")
    shake = {t["gloss"] for t in toks if (t.get("nm") or {}).get("head") == "shake"}
    assert {"ΘΕΛΩ", "ΟΧΙ"} <= shake


def test_pronoun_inserted_after_greeting_and_not_for_formulas(lib, monkeypatch):
    _, g = run(lib, "γεια σας μπορώ να βοηθήσω", "", monkeypatch)
    assert g[:3] == ["ΓΕΙΑ", "ΕΓΩ", "ΜΠΟΡΩ"]
    _, g = run(lib, "Ευχαριστώ.", "", monkeypatch)
    assert g == ["ΕΥΧΑΡΙΣΤΩ"]
    plan, g = run(lib, "Θέλεις νερό;", "", monkeypatch)
    assert g[0] == "ΕΣΥ"
    ins = [r for r in plan["clauses"][0]["rules"] if r["rule"] == "pronoun"][0]
    assert ins["evidence"] == "corpus-pattern"
    assert [i for i in plan["clauses"][0]["items"] if i["gloss"] == "ΕΣΥ"][0]["status"] == "inferred"


def test_sov_is_off_by_default_and_available(lib, monkeypatch):
    _, g = run(lib, "Αγοράζω ψωμί.", "", monkeypatch)
    assert g[-2:] == ["ΑΓΟΡΑΖΩ", "ΨΩΜΙ"]
    _, g = run(lib, "Αγοράζω ψωμί.", "sov", monkeypatch)
    assert g == ["ΨΩΜΙ", "ΑΓΟΡΑΖΩ"]


def test_rules_off_gives_greek_order(lib, monkeypatch):
    plan, g = run(lib, "Δεν θέλω νερό.", "off", monkeypatch)
    assert g == ["ΟΧΙ", "ΘΕΛΩ", "ΝΕΡΟ"] and plan["rules_enabled"] == []


def test_plan_reports_missing_and_never_invents(lib, monkeypatch):
    plan, g = run(lib, "Θέλω καφέ.", "", monkeypatch)
    assert "καφέ" in plan["missing"]
    known = {e["gloss"] for e in lib.entries.values()}
    assert all(x in known for x in g if x)
    assert plan["version"] == gslplan.VERSION


def test_live_segment_carries_the_plan():
    import app
    seg = app.segment(0, 1, "πού είναι το νοσοκομείο")
    assert seg["plan"]["version"] == "gslplan-1"
    rules = [r["rule"] for r in seg["plan"]["clauses"][0]["rules"]]
    assert "question_from_wh_word" in rules  # the guess is logged, not hidden


def test_invariable_words_ending_in_omega_are_not_verbs():
    import gslplan
    assert gslplan._role({"type": "sign", "gloss": "ΕΥΡΩ", "word": "ευρώ"}, False) != "verb"
    assert gslplan._role({"type": "sign", "gloss": "ΚΑΤΩ", "word": "κάτω"}, False) != "verb"


def test_second_person_subjunctive_is_a_verb():
    import gslplan
    assert gslplan._role({"type": "sign", "gloss": "ΠΛΗΡΩΝΩ", "word": "πληρώσετε"}, False) == "verb"
    assert gslplan._person("πληρώσετε") == 2


def test_inferred_pronoun_needs_a_recording(tmp_path):
    """A pronoun the rules add has no source word: without a recording it would be a bare guess on screen."""
    (tmp_path / "library.json").write_text(json.dumps({"signs": [{"id": i, "gloss": g, "words": w, "pack": "t"}
                                                                 for i, g, w in ENTRIES]}, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "poses").mkdir()
    for i, g, _ in ENTRIES:
        if g not in ("ΕΓΩ", "ΕΣΥ"):
            (tmp_path / "poses" / f"{i}.json").write_text('{"fps": 25, "frames": [{}]}', encoding="utf-8")
    lib = matcher.SignLibrary(tmp_path / "library.json")
    plan, toks = lib.plan("θέλω καφέ")
    assert "ΕΓΩ" not in [t.get("gloss") for t in toks]


def test_sa8_unreviewed_rules_clock_time_loc_quant_and_off(tmp_path, monkeypatch):
    """SA8 draft rules (clock_time, time_first, loc_ground_first, quant_post) are tagged [RULE] unreviewed
    and switch cleanly off under GSL_RULES=off."""
    extra = ENTRIES + [
        ("n10", "10", ["10"]),
        ("hour", "ΩΡΑ", ["ώρα"]),
        ("lesson", "ΜΑΘΗΜΑ", ["μάθημα"]),
        ("start", "ΑΡΧΙΖΩ", ["αρχίζει", "αρχίζω"]),
        ("yesterday", "ΧΘΕΣ", ["χθες"]),
        ("go", "ΠΗΓΑΙΝΩ", ["πήγα", "πηγαίνω"]),
        ("door", "ΠΟΡΤΑ", ["πόρτα"]),
        ("out", "ΕΞΩ", ["έξω"]),
        ("wait", "ΠΕΡΙΜΕΝΩ", ["περιμένω"]),
        ("many", "ΠΟΛΥ", ["πολλά", "πολύ"]),
        ("book", "ΒΙΒΛΙΟ", ["βιβλία", "βιβλίο"]),
        ("if", "ΑΝ", ["αν"]),
        ("have", "ΕΧΩ", ["έχεις", "έχω"]),
        ("nohave", "ΔΕΝ_ΕΧΩ", ["δεν έχω"]),
        ("time", "ΧΡΟΝΟΣ", ["χρόνο"]),
    ]
    (tmp_path / "library.json").write_text(
        json.dumps({"signs": [{"id": i, "gloss": g, "words": w, "pack": "t"} for i, g, w in extra]}, ensure_ascii=False),
        encoding="utf-8",
    )
    (tmp_path / "poses").mkdir()
    for i, *_ in extra:
        (tmp_path / "poses" / f"{i}.json").write_text('{"fps": 25, "frames": [{}]}', encoding="utf-8")
    tlib = matcher.SignLibrary(tmp_path / "library.json")

    # clock_time + time_first
    plan, g = run(tlib, "Το μάθημα αρχίζει στις 10.", "", monkeypatch)
    assert g[:2] == ["10", "ΩΡΑ"]
    assert any(r["rule"] == "clock_time" and r["evidence"] == "[RULE] unreviewed" for r in plan["clauses"][0]["rules"])
    assert any(r["rule"] == "time_first" and r["evidence"] == "[RULE] unreviewed" for r in plan["clauses"][0]["rules"])

    # loc_ground_first
    plan, g = run(tlib, "Περιμένω έξω από την πόρτα.", "", monkeypatch)
    assert g[:2] == ["ΠΟΡΤΑ", "ΕΞΩ"]
    assert any(r["rule"] == "loc_ground_first" and r["evidence"] == "[RULE] unreviewed" for r in plan["clauses"][0]["rules"])

    # quant_post is off by default (like sov) and available via GSL_RULES
    _, g_default = run(tlib, "Έχω πολλά βιβλία.", "", monkeypatch)
    assert g_default.index("ΠΟΛΥ") < g_default.index("ΒΙΒΛΙΟ")
    plan, g = run(tlib, "Έχω πολλά βιβλία.", "quant_post", monkeypatch)
    assert g.index("ΒΙΒΛΙΟ") < g.index("ΠΟΛΥ")
    assert any(r["rule"] == "quant_post" and r["evidence"] == "[RULE] unreviewed" for r in plan["clauses"][0]["rules"])

    # conditional protasis opener + brow raise over >3 tokens
    monkeypatch.setenv("GSL_RULES", "")
    _, toks = tlib.plan("Αν έχεις βιβλίο, θέλω.")
    assert [t.get("gloss") for t in toks[:2]] == ["ΑΝ", "ΕΣΥ"]
    assert all((t.get("nm") or {}).get("brow", 0) >= 0.2 for t in toks[:4])

    # multi-word negation headshake (ΔΕΝ_ΕΧΩ)
    _, neg_toks = tlib.plan("Δεν έχω χρόνο.")
    assert any((t.get("nm") or {}).get("head") == "shake" for t in neg_toks)

    # GSL_RULES=off disables all draft rules
    _, g_off = run(tlib, "Το μάθημα αρχίζει στις 10.", "off", monkeypatch)
    assert g_off == ["ΜΑΘΗΜΑ", "ΑΡΧΙΖΩ", "10"]
