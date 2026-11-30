"""Gate-passed Spread the Sign signs are promoted with a backup; nothing else is touched (STS-4 → live)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import promote_overlay as P  # noqa: E402


def setup(tmp_path):
    signs = tmp_path / "server" / "signs"
    (signs / "poses").mkdir(parents=True)
    (signs / "library.json").write_text(json.dumps({"signs": [{"id": "old", "gloss": "ΠΑΛΙΟ", "words": ["παλιό"]}]}), "utf-8")
    (signs / "poses" / "old.json").write_text('{"id": "old", "source": "dataset:x"}', "utf-8")
    ov = tmp_path / "overlay"
    ov.mkdir()
    for i, src in (("g-a", "Spread the Sign (team-internal)"), ("g-b", "Spread the Sign (team-internal)"),
                   ("g-c", "dataset:other"), ("old", "Spread the Sign (team-internal)")):
        (ov / f"{i}.json").write_text(json.dumps({"id": i, "gloss": i.upper(), "words": [i], "source": src}), "utf-8")
    report = {"results": [{"id": "g-a", "word": "α", "gate_passed": True}, {"id": "g-b", "word": "β", "gate_passed": False},
                          {"id": "g-c", "word": "γ", "gate_passed": True}, {"id": "old", "word": "παλιό", "gate_passed": True}]}
    return signs, ov, report


def test_dry_run_changes_nothing_and_lists_only_gate_passed_sts(tmp_path):
    signs, ov, report = setup(tmp_path)
    before = (signs / "library.json").read_text("utf-8")
    ch = P.plan(ov, report, signs)
    assert [(c["id"], c["action"]) for c in ch] == [("g-a", "add"), ("g-c", "skip"), ("old", "replace")]
    assert (signs / "library.json").read_text("utf-8") == before


def test_apply_backs_up_first_then_adds(tmp_path):
    signs, ov, report = setup(tmp_path)
    backup = P.apply(P.plan(ov, report, signs), signs)
    lib = json.loads((signs / "library.json").read_text("utf-8"))
    assert [s["id"] for s in lib["signs"]] == ["old", "g-a"]
    assert json.loads((signs / "poses" / "old.json").read_text("utf-8"))["source"].startswith("Spread the Sign")
    assert json.loads((backup / "poses" / "old.json").read_text("utf-8"))["source"] == "dataset:x"   # old pose kept
    assert not (signs / "poses" / "g-b.json").exists() and not (signs / "poses" / "g-c.json").exists()
