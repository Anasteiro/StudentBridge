"""The lecture plan adds vocabulary on top of the user's library and never overrides it."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import matcher  # noqa: E402


def write(tmp_path, plan):
    p = tmp_path / "plan.json"
    p.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
    return p


def test_new_signs_are_added_and_the_users_own_win(tmp_path):
    mine = [{"id": "do", "gloss": "ΚΑΝΩ", "words": ["κάνω"]}]
    plan = write(tmp_path, {"new": [{"id": "lec_do", "gloss": "ΚΑΝΩ", "words": ["φτιάχνω"]},
                                    {"id": "lec_user", "gloss": "ΧΡΗΣΤΗΣ", "words": ["χρήστης"]}]})
    out = matcher.with_plan(mine, plan)
    assert [e["id"] for e in out] == ["do", "lec_user"]
    assert out[0]["words"] == ["κάνω", "φτιάχνω"] and out[0]["id"] == "do"   # their sign, plus the plan's word forms


def test_extra_words_join_existing_signs_once(tmp_path):
    mine = [{"id": "have", "gloss": "ΕΧΩ", "words": ["έχω"]}]
    out = matcher.with_plan(mine, write(tmp_path, {"words": {"ΕΧΩ": ["υπάρχει", "έχω"], "ΑΝΥΠΑΡΚΤΟ": ["x"]}}))
    assert out[0]["words"] == ["έχω", "υπάρχει"] and len(out) == 1


def test_a_broken_plan_changes_nothing(tmp_path):
    p = tmp_path / "plan.json"
    p.write_text("{not json", encoding="utf-8")
    mine = [{"id": "have", "gloss": "ΕΧΩ", "words": ["έχω"]}]
    assert matcher.with_plan(mine, p) == mine


def test_the_shipped_plan_has_unique_ids_and_no_wrong_dicta_video():
    plan = json.load(open(matcher.PLAN_FILE, encoding="utf-8"))
    ids = [n["id"] for n in plan["new"]]
    assert len(ids) == len(set(ids)) and all(i.startswith("lec_") for i in ids)
    assert next(n for n in plan["new"] if n["gloss"] == "ΧΑΡΑΚΤΗΡΑΣ")["video"] is None


def test_lecture_words_now_reach_their_signs():
    lib = matcher.SignLibrary()
    got = {t["word"]: t.get("gloss") for t in lib.match("θα φτιάξουμε κάτι για τον χρήστη, υπάρχει και ούτω καθεξής")}
    assert got.get("φτιάξουμε") == "ΦΤΙΑΧΝΩ" and got.get("χρήστη") == "ΧΡΗΣΤΗΣ" and got.get("υπάρχει") == "ΕΧΩ"
    assert "καθεξής" not in got and "ούτω" not in got


def test_record_plan_lists_every_planned_sign_once():
    import record_plan
    lib = matcher.SignLibrary()
    items = record_plan.plan_items(lib, json.load(open(matcher.PLAN_FILE, encoding="utf-8")))
    assert len({i["id"] for i in items}) == len(items)
    assert {"ΟΤΑΝ", "ΚΑΝΩ", "ΠΡΟΓΡΑΜΜΑΤΙΣΜΟΣ"} <= {i["gloss"] for i in items}
