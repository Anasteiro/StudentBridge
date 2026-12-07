"""Repaired poses that overwrote registered recordings: reconciled without changing what plays."""
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import lexicon as L  # noqa: E402
import lexicon_migrate as M  # noqa: E402
import reconcile_repairs as R  # noqa: E402


def frames(x):
    return [{"a": {"Right": {"t": [x, 0.0, 0.0]}}}, {"a": {"Right": {"t": [x + 0.1, 0.0, 0.0]}}}]


def test_reconcile_keeps_playback_and_restores_the_original(tmp_path):
    signs = tmp_path / "signs"; (signs / "poses").mkdir(parents=True)
    (signs / "library.json").write_text(json.dumps({"signs": [{"id": "s1", "gloss": "Σ", "words": ["σ"]}]}), "utf-8")
    orig = {"id": "s1", "source": "x", "fps": 25, "frames": frames(0.1)}
    (signs / "poses" / "s1.json").write_text(json.dumps(orig), "utf-8")
    with L.transaction(signs, create=True) as lx:
        lx["signs"]["s1"] = {"versions": [M.version_one(signs, "poses/s1.json", orig, None, L.now(), "t", "")],
                             "active_version": 1, "review": []}
    bk = tmp_path / "bk" / "poses"; bk.mkdir(parents=True)
    shutil.copy2(signs / "poses" / "s1.json", bk / "s1.json")                     # what promote_repairs backed up
    repaired = dict(orig, frames=frames(0.5), repaired={"gaps": 1})
    (signs / "poses" / "s1.json").write_text(json.dumps(repaired), "utf-8")      # ... and then overwrote
    assert [e for e in L.check(signs) if e["code"] == "changed_file"]
    todo, left = R.plan(signs, bk)
    assert [t["id"] for t in todo] == ["s1"] and not left
    R.apply(signs, todo)
    assert not [e for e in L.check(signs) if e["code"] == "changed_file"]
    rec = L.load(signs)["signs"]["s1"]
    assert rec["active_version"] == 2 and L.active_file(rec) == "poses/s1.v2.json"
    playing = json.loads((signs / "poses" / "s1.v2.json").read_text("utf-8"))
    assert playing["frames"] == repaired["frames"]                                 # what plays did not change
    assert json.loads((signs / "poses" / "s1.json").read_text("utf-8"))["frames"] == orig["frames"]


def test_reconcile_handles_inactive_v1_and_multiple_backups(tmp_path, monkeypatch):
    monkeypatch.setattr(R.signcheck, "check_pose", lambda d: {"verdict": "ok"})
    signs = tmp_path / "signs"; (signs / "poses").mkdir(parents=True)
    (signs / "library.json").write_text(json.dumps({"signs": [{"id": "s2", "gloss": "Σ", "words": ["σ"]}]}), "utf-8")
    orig = {"id": "s2", "source": "x", "fps": 25, "frames": frames(0.1)}
    (signs / "poses" / "s2.json").write_text(json.dumps(orig), "utf-8")
    with L.transaction(signs, create=True) as lx:
        v1 = M.version_one(signs, "poses/s2.json", orig, None, L.now(), "t", "")
        v1["status"] = "needs_correction"
        lx["signs"]["s2"] = {"versions": [v1], "active_version": None, "review": []}
    bk1 = tmp_path / "bk1" / "poses"; bk1.mkdir(parents=True)
    bk2 = tmp_path / "bk2" / "poses"; bk2.mkdir(parents=True)
    shutil.copy2(signs / "poses" / "s2.json", bk2 / "s2.json")
    repaired = dict(orig, frames=frames(0.5), repaired={"gaps": 1})
    (signs / "poses" / "s2.json").write_text(json.dumps(repaired), "utf-8")
    todo, left = R.plan(signs, [bk1, bk2])
    assert [t["id"] for t in todo] == ["s2"] and not left
    R.apply(signs, todo)
    assert not [e for e in L.check(signs) if e["code"] == "changed_file"]
    rec = L.load(signs)["signs"]["s2"]
    assert rec["active_version"] == 2 and L.active_file(rec) == "poses/s2.v2.json"
