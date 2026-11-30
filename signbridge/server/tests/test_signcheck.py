"""signcheck.py: broken recordings are found and never played."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import signcheck  # noqa: E402


def hand(x=0.0, y=0.0, scale=0.1, bend=0.0):
    """A plausible 21-point hand: wrist at (x,y), fingers straight up (bend = extra curl of the tips)."""
    pts = [(x, y, 0.0)]
    for base in (-0.6, -0.3, 0.0, 0.3, 0.6):          # thumb + four fingers spread a little
        for k in range(1, 5):
            pts.append((x + base * scale * 0.5, y + k * scale * 0.3, -bend * k * scale * 0.05))
    return [c for p in pts for c in p]


def clip(n=30, fps=25, move=0.02, **kw):
    return {"fps": fps, "frames": [{"h": {"Right": hand(x=i * move, **kw)}, "a": {"Right": [i * move, 0, 0]}}
                                   for i in range(n)]}


def test_a_clean_moving_sign_is_ok():
    r = signcheck.check_pose(clip())
    assert r["verdict"] == "ok", r


def test_nan_is_broken():
    c = clip()
    c["frames"][5]["h"]["Right"][7] = math.nan
    assert signcheck.check_pose(c)["verdict"] == "broken"


def test_teleporting_wrist_is_broken():
    c = clip()
    c["frames"][10]["h"]["Right"] = hand(x=5.0)
    r = signcheck.check_pose(c)
    assert r["verdict"] == "broken" and any("jump" in x for x in r["reasons"])


def test_stretching_fingers_are_broken():
    c = clip()
    for i, f in enumerate(c["frames"]):
        f["h"]["Right"] = hand(x=i * 0.02, scale=0.1 if i % 2 else 0.25)
    r = signcheck.check_pose(c)
    assert r["verdict"] == "broken" and any("bones" in x for x in r["reasons"])


def test_too_short_sign_is_broken_but_a_letter_is_not():
    assert signcheck.check_pose(clip(n=4))["verdict"] == "broken"
    assert signcheck.check_pose(clip(n=4, move=0), letter=True)["verdict"] == "ok"


def test_frozen_sign_is_flagged_for_review():
    r = signcheck.check_pose(clip(move=0))
    assert r["verdict"] == "warn" and any("frozen" in x for x in r["reasons"])


def test_unreadable_and_rotation_formats():
    assert signcheck.check_pose({"frames": []})["verdict"] == "broken"
    assert signcheck.check_pose({"fps": 25, "frames": [{"q": [0, 0, 0, 1]}] * 10})["verdict"] == "unchecked"


def test_the_letters_shipped_in_git_all_pass():
    res = signcheck.check_library(signcheck.SIGNS)
    letters = {k for k in res["broken"] if k.startswith("letter-")}
    assert not letters, res["broken"]


def test_quarantined_signs_are_never_played(tmp_path, monkeypatch):
    import matcher
    lib_dir = tmp_path / "signs"
    (lib_dir / "poses").mkdir(parents=True)
    (lib_dir / "meta").mkdir()
    (lib_dir / "library.json").write_text(json.dumps({"signs": [
        {"id": "good", "gloss": "ΚΑΛΟ", "words": ["καλό"]}, {"id": "bad", "gloss": "ΚΑΚΟ", "words": ["κακό"]}]},
        ensure_ascii=False), encoding="utf-8")
    for sid in ("good", "bad"):
        (lib_dir / "poses" / f"{sid}.json").write_text(json.dumps(clip()), encoding="utf-8")
    broken = clip()
    broken["frames"][3]["h"]["Right"] = hand(x=9.0)
    (lib_dir / "poses" / "bad.json").write_text(json.dumps(broken), encoding="utf-8")
    assert signcheck.main(["--library", str(lib_dir)]) == 0
    q = json.loads((lib_dir / "meta" / "quarantine.json").read_text(encoding="utf-8"))
    assert set(q["broken"]) == {"bad"}
    lib = matcher.SignLibrary(lib_dir / "library.json")
    toks = {t["word"]: t for t in lib.match("καλό κακό")}
    assert toks["καλό"].get("pose")
    assert not toks["κακό"].get("pose")             # falls back as if nothing were recorded
    monkeypatch.setenv("SB_QUARANTINE", "off")
    lib = matcher.SignLibrary(lib_dir / "library.json")
    assert {t["word"]: t for t in lib.match("καλό κακό")}["κακό"].get("pose")
