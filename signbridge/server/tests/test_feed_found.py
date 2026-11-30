"""Found dictionary videos end to end: named folders -> feeder scan -> take -> finalize fills the RIGHT sign."""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import datasets  # noqa: E402
import feeder  # noqa: E402
import matcher  # noqa: E402
import feed_found  # noqa: E402
from tests.test_feeder import frames_motion  # noqa: E402


def test_file_names_reach_their_gloss_and_telos_is_not_last():
    lib = matcher.SignLibrary()
    rows = {os.path.basename(f): (e and e["gloss"], what) for f, e, what, _ in feed_found.plan(
        lib, ["x/Kanw.webm", "x/otanmp4.mp4", "x/moy_aresei.mp4", "x/Telos.webm", "x/kapoios.mp4", "x/holiday.mp4"], replace=True)}
    assert rows["Kanw.webm"] == ("ΚΑΝΩ", "FEED") and rows["otanmp4.mp4"] == ("ΟΤΑΝ", "FEED")
    assert rows["moy_aresei.mp4"][0] == "ΑΡΕΣΕΙ" and rows["kapoios.mp4"][0] == "ΚΑΠΟΙΟΣ"
    assert rows["Telos.webm"] == (None, "SKIP") and rows["holiday.mp4"] == (None, "UNKNOWN")


def test_every_name_in_the_table_is_a_real_sign():
    glosses = {e["gloss"] for e in matcher.SignLibrary().entries.values()}
    assert set(feed_found.NAMES.values()) <= glosses


def test_a_sign_that_is_already_recorded_is_left_alone():
    lib = matcher.SignLibrary()
    e = next(x for x in lib.entries.values() if x["gloss"] == "ΚΑΝΩ")
    e["pose"] = "/poses/do.json"
    assert feed_found.plan(lib, ["Kanw.webm"])[0][2] == "HAVE"
    assert feed_found.plan(lib, ["Kanw.webm"], replace=True)[0][2] == "FEED"


def test_a_folder_named_after_a_plan_sign_fills_that_sign_and_adds_no_duplicate(monkeypatch):
    tmp = Path(tempfile.mkdtemp())
    try:
        poses = tmp / "poses"
        poses.mkdir()
        libfile = tmp / "library.json"
        libfile.write_text(json.dumps({"signs": [{"id": "do", "gloss": "ΚΑΝΩ", "words": ["κάνω"]}]}), encoding="utf-8")
        lib = matcher.SignLibrary(libfile)
        assert "lec_programming" in lib.entries and "lec_programming" not in libfile.read_text(encoding="utf-8")
        for name in ("DATA", "TAKES", "SENT", "STATE", "CACHE"):
            monkeypatch.setattr(feeder, name, tmp / "fd" / name.lower())
        feeder.setup(poses, lib)
        import lexicon
        with lexicon.transaction(tmp, create=True):           # Phase 1: the gate exists (migrate.bat)
            pass
        idle = [frames_motion(0.0, n=3)[0]] * 30
        for label in ("lec_programming", "do"):
            d = feeder.TAKES / feeder.slug(label)
            d.mkdir(parents=True)
            fr = idle + frames_motion(0.7, n=26) + idle
            (d / "t.json").write_text(json.dumps({"label": label, "frames": fr, "score": 0.9, "source": "x.mp4"}), encoding="utf-8")
        res = feeder.finalize()
        assert {s["id"] for s in res["signs"]} == {"lec_programming", "do"}
        assert all(s["status"] == "pending" for s in res["signs"])
        made = {s["id"]: s for s in res["signs"]}
        clip = json.loads((tmp / made["lec_programming"]["pose"].lstrip("/")).read_text(encoding="utf-8"))
        assert 26 <= len(clip["frames"]) <= 36                       # the standing-still minute is gone
        signs = json.loads(libfile.read_text(encoding="utf-8"))["signs"]
        assert [s["id"] for s in signs] == ["do"]                     # no LEC_PROGRAMMING entry invented
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_trimming_keeps_tight_clips_and_finger_only_signs():
    move = frames_motion(0.7, n=20)
    assert datasets.trim_idle(move) == move
    still_wrist = []
    for i in range(40):
        f = {"b": {}, "e": {}, "a": {"Right": {"t": [0.2, -0.5, 0.1]}}, "h": {"Right": [0.0 if i < 12 or i > 28 else 0.3] * 63}}
        still_wrist.append(f)
    out = datasets.trim_idle(still_wrist)
    assert 17 <= len(out) < 40 and any(f["h"]["Right"][0] for f in out)


def test_a_category_folder_is_read_as_one_sign_per_file(monkeypatch):
    """Spread the Sign gives «Ζώα/γάτα.mp4, Ζώα/σκύλος.mp4 ...»: the file is the sign, not the folder."""
    tmp = Path(tempfile.mkdtemp())
    try:
        (tmp / "Ζώα").mkdir()
        for w in ("γάτα", "σκύλος", "άλογο", "πουλί", "ψάρι"):
            (tmp / "Ζώα" / f"{w}.mp4").write_bytes(b"")
        (tmp / "exercise").mkdir()
        for i in range(1, 7):                       # the other layout: six takes of ONE sign
            (tmp / "exercise" / f"exercise_{i:02}.mp4").write_bytes(b"")
        for name in ("DATA", "TAKES", "SENT", "STATE", "CACHE"):
            monkeypatch.setattr(feeder, name, tmp / "fd" / name.lower())
        feeder.setup(tmp / "poses", matcher.SignLibrary())
        scan = feeder.scan(str(tmp))
        labels = sorted({v["label"] for v in scan["videos"]})
        assert labels == ["exercise", "άλογο", "γάτα", "πουλί", "σκύλος", "ψάρι"]
        assert scan["folders_named_by_file"] == 1
        assert sorted({v["label"] for v in feeder.scan(str(tmp), mode="folder")["videos"]}) == ["exercise", "Ζώα"]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
