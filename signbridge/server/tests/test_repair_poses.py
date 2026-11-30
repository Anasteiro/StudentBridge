"""Tests for tools/repair_poses.py: principled hand-pose repair and honesty gates."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(ROOT / "tools"))

import repair_poses  # noqa: E402
import signcheck  # noqa: E402


def _make_hand(scale=1.0, index_tip_stretch=1.0, curl_deg=30.0, motion_shift=0.0):
    """Build a valid 21x3 hand pose with controllable bone stretch and middle-finger bend."""
    pts = [[0.0, 0.0, 0.0]] * 21
    pts[0] = [0.0, 0.0, 0.0]
    # Thumb
    pts[1] = [-0.35, 0.25, 0.1]
    pts[2] = [-0.55, 0.50, 0.15]
    pts[3] = [-0.70, 0.72, 0.18]
    pts[4] = [-0.82, 0.90, 0.20]
    # Four fingers (x offsets, y upward, slight curl in z)
    bases = [(5, -0.30, 0.95), (9, 0.0, 1.0), (13, 0.28, 0.94), (17, 0.52, 0.82)]
    rad = math.radians(curl_deg)
    for base, bx, by in bases:
        pts[base] = [bx, by, 0.0]
        # Proximal along +Y
        pts[base + 1] = [bx, by + 0.35, 0.0]
        # Intermediate curled by curl_deg toward +Z
        dy = 0.25 * math.cos(rad)
        dz = 0.25 * math.sin(rad)
        pts[base + 2] = [bx, pts[base + 1][1] + dy, dz]
        # Distal continuing same direction (stretchable on index tip)
        ext = 0.20 * (index_tip_stretch if base == 5 else 1.0)
        pts[base + 3] = [bx, pts[base + 2][1] + ext * math.cos(rad), pts[base + 2][2] + ext * math.sin(rad)]
    # Add small motion shift to fingertips/knuckles so clip isn't frozen
    out = []
    for i, p in enumerate(pts):
        if i == 0:
            out.extend([0.0, 0.0, 0.0])
        else:
            out.extend([p[0] * scale, (p[1] + motion_shift) * scale, p[2] * scale])
    return out


def _clip(frames, source="test:unit"):
    return {"id": "test_sign", "fps": 25, "source": source, "frames": frames}


def test_stabilizes_stretching_bones_and_preserves_source():
    frames = []
    for i in range(12):
        stretch = 0.3 if i % 2 == 0 else 1.8
        frames.append({
            "a": {"Right": {"t": [0.1, -0.2 + i * 0.03, 0.2]}},
            "h": {"Right": _make_hand(index_tip_stretch=stretch, motion_shift=i * 0.01)},
        })
    raw = _clip(frames, source="dictasign:gsl_999")
    assert signcheck.check_pose(raw)["verdict"] == "broken"
    res = repair_poses.repair_pose(raw)
    assert res["status"] == "repaired"
    assert res["after"]["verdict"] == "ok"
    assert res["data"]["source"] == "dictasign:gsl_999"
    assert res["data"]["repaired"]["before_verdict"] == "broken"


def test_clamps_slight_fist_overshoot_to_plausible_angle():
    frames = []
    for i in range(12):
        frames.append({
            "a": {"Right": {"t": [0.1, -0.2 + i * 0.02, 0.2]}},
            "h": {"Right": _make_hand(curl_deg=121.0, motion_shift=i * 0.01)},
        })
    raw = _clip(frames)
    assert signcheck.check_pose(raw)["verdict"] == "broken"
    res = repair_poses.repair_pose(raw)
    assert res["status"] == "repaired"
    assert res["after"]["verdict"] == "ok"


def test_refuses_to_repair_severely_collapsed_hand():
    frames = []
    for i in range(12):
        frames.append({
            "a": {"Right": {"t": [0.1, -0.2 + i * 0.02, 0.2]}},
            "h": {"Right": _make_hand(curl_deg=165.0, motion_shift=i * 0.01)},
        })
    raw = _clip(frames)
    assert signcheck.check_pose(raw)["verdict"] == "broken"
    res = repair_poses.repair_pose(raw)
    assert res["status"] == "quarantined"
    assert res["data"] is None
    assert "severe tracking collapse" in res["reason"]


def test_drops_stray_resting_nondominant_hand_flicker():
    frames = []
    for i in range(20):
        f = {
            "a": {
                "Right": {"t": [0.1, -0.1 + i * 0.02, 0.2]},
                "Left": {"t": [-0.3, -1.05, 0.0]},
            },
            "h": {"Right": _make_hand(index_tip_stretch=1.5 if i % 2 else 0.5, motion_shift=i * 0.01)},
        }
        if 15 <= i <= 17:
            f["h"]["Left"] = _make_hand(curl_deg=160.0)
        frames.append(f)
    raw = _clip(frames)
    res = repair_poses.repair_pose(raw)
    assert res["status"] == "repaired"
    assert res["after"]["verdict"] == "ok"
    assert all("Left" not in (f.get("h") or {}) for f in res["data"]["frames"])


def test_refuses_alternating_left_right_hand_swap():
    frames = []
    for i in range(30):
        side = "Left" if (i // 2) % 2 == 0 else "Right"
        frames.append({
            "a": {side: {"t": [0.0, -0.2 + i * 0.01, 0.2]}},
            "h": {side: _make_hand(index_tip_stretch=1.8 if i % 2 else 0.3, motion_shift=i * 0.01)},
        })
    raw = _clip(frames)
    res = repair_poses.repair_pose(raw)
    assert res["status"] == "quarantined"
    assert res["data"] is None
    assert "hand-ID swap" in res["reason"]


def test_repair_library_writes_only_repaired_and_preserves_quarantined(tmp_path):
    poses = tmp_path / "poses"
    poses.mkdir()
    good_fix = _clip([
        {"a": {"Right": {"t": [0.0, -0.1 + i * 0.02, 0.2]}},
         "h": {"Right": _make_hand(index_tip_stretch=1.8 if i % 2 else 0.3, motion_shift=i * 0.01)}}
        for i in range(12)
    ], source="dataset:demo/ok")
    bad_keep = _clip([
        {"a": {"Right": {"t": [0.0, -0.1 + i * 0.02, 0.2]}},
         "h": {"Right": _make_hand(curl_deg=165.0, motion_shift=i * 0.01)}}
        for i in range(12)
    ], source="dataset:demo/bad")
    (poses / "fixme.json").write_text(json.dumps(good_fix), encoding="utf-8")
    (poses / "keepbad.json").write_text(json.dumps(bad_keep), encoding="utf-8")
    orig_bad = (poses / "keepbad.json").read_text(encoding="utf-8")

    summary = repair_poses.repair_library(tmp_path, dry_run=False)
    assert [e["id"] for e in summary["repaired"]] == ["fixme"]
    assert [e["id"] for e in summary["quarantined"]] == ["keepbad"]
    assert (poses / "keepbad.json").read_text(encoding="utf-8") == orig_bad
    check = signcheck.check_library(tmp_path)
    assert check["ok"] == 1 and list(check["broken"].keys()) == ["keepbad"]
