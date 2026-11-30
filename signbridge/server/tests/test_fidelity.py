"""Data-independent unit tests for SA1 fidelity metric (tools/eval/fidelity.py).

Verifies synthetic pairs:
  - identical sequence -> 0 error on every channel, score 100, passed
  - speed-stretched / delayed sequence -> aligned cleanly via DTW with ~0 error
  - mirrored / swapped hands -> caught via swap_rate / mirror_suspected / body_loc_err
  - wrong handshape (curled fist vs flat open hand, or single-finger curl) -> caught via handshape_deg & per-finger channel
  - shifted body location -> caught via body_loc_err & wrist_path_err
  - broken two-hands relation -> caught via both_hands_err
  - wrong palm orientation (180-deg palm flip) -> caught via palm_orient_deg
"""
from __future__ import annotations

import copy
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / "tools" / "eval"), str(ROOT / "server")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fidelity as F  # noqa: E402


def _make_hand(curl_fingers=(), flip_palm=False) -> list[float]:
    """Synthetic right hand in avatar space: wrist at 0, fingers along +Y, palm facing +Z (or -Z if flipped)."""
    P = np.zeros((21, 3), dtype=np.float64)
    # Palm & finger bases (palm length 0->9 == 1.0)
    xs = {"thumb": 0.32, "index": 0.28, "middle": 0.0, "ring": -0.24, "little": -0.46}
    bases = {"thumb": 1, "index": 5, "middle": 9, "ring": 13, "little": 17}
    for fn, base in bases.items():
        x = xs[fn]
        curled = fn in curl_fingers
        if fn == "thumb":
            P[1] = [0.30, 0.25, 0.0]
            dirs = [[0.22, 0.22, 0.0], [0.15, 0.24, 0.0], [0.10, 0.22, 0.0]] if not curled else [[0.0, 0.22, 0.22], [-0.18, 0.08, 0.16], [-0.20, -0.05, 0.05]]
            for k, d in enumerate(dirs):
                P[1 + k + 1] = P[1 + k] + np.array(d)
        else:
            P[base] = [x, 1.0 if fn == "middle" else 0.92, 0.0]
            if not curled:
                segs = [[0.0, 0.35, 0.0], [0.0, 0.25, 0.0], [0.0, 0.20, 0.0]]
            else:
                # Curled ~90 deg into palm (+Z) then back toward wrist
                segs = [[0.0, 0.10, 0.34], [0.0, -0.18, 0.17], [0.0, -0.18, -0.08]]
            for k, d in enumerate(segs):
                P[base + k + 1] = P[base + k] + np.array(d)
    if flip_palm:
        # Rotate 180 deg around Y (flips X and Z, reversing palm normal while preserving handshape)
        P[:, 0] = -P[:, 0]
        P[:, 2] = -P[:, 2]
    return P.reshape(-1).tolist()


def _make_clip(n=15, *, two_hands=True, curl_right=(), curl_left=(), shift_right=(0, 0, 0),
               shift_left=(0, 0, 0), flip_palm_right=False, swap_sides=False, only_side=None) -> dict:
    frames = []
    for i in range(n):
        ph = i / max(1, n - 1)
        # Smooth arc motion in front of chest
        tR = [0.15 + 0.25 * math.sin(math.pi * ph) + shift_right[0],
              -0.35 + 0.30 * ph + shift_right[1],
              0.55 + 0.15 * math.cos(math.pi * ph) + shift_right[2]]
        tL = [-0.15 - 0.15 * math.sin(math.pi * ph) + shift_left[0],
              -0.40 + 0.10 * ph + shift_left[1],
              0.50 + shift_left[2]]
        hR = _make_hand(curl_fingers=curl_right, flip_palm=flip_palm_right)
        hL = _make_hand(curl_fingers=curl_left, flip_palm=False)
        a, h = {}, {}
        if only_side == "Right":
            a["Right"] = {"t": tR, "l": 1.6}
            h["Right"] = hR
        elif only_side == "Left":
            a["Left"] = {"t": tL, "l": 1.6}
            h["Left"] = hL
        elif swap_sides:
            a["Left"] = {"t": tR, "l": 1.6}
            h["Left"] = hR
            if two_hands:
                a["Right"] = {"t": tL, "l": 1.6}
                h["Right"] = hL
        else:
            a["Right"] = {"t": tR, "l": 1.6}
            h["Right"] = hR
            if two_hands:
                a["Left"] = {"t": tL, "l": 1.6}
                h["Left"] = hL
        frames.append({"a": a, "h": h})
    return {"fps": 25, "frames": frames}


def test_identical_sequences_score_zero_error():
    clip = _make_clip(16, two_hands=True)
    seq = F.from_clip(clip)
    res = F.compare_sequences(seq, copy.deepcopy(seq))
    assert res["ok"] is True
    assert res["passed"] is True
    assert res["fidelity_score"] == 100.0
    assert res["fidelity_err"] == 0.0
    assert res["wrist_path_err"] == 0.0
    assert res["body_loc_err"] == 0.0
    assert res["both_hands_err"] == 0.0
    assert res["palm_orient_deg"] == 0.0
    assert res["handshape_deg"] == 0.0
    assert res["swap_rate"] == 0.0
    assert res["mirror_suspected"] is False


def test_dtw_aligns_time_warped_identical_sign():
    src = F.from_clip(_make_clip(12, two_hands=True))
    av = F.from_clip(_make_clip(24, two_hands=True))  # 2x slower replay of the exact same trajectory
    res = F.compare_sequences(src, av)
    assert res["passed"] is True
    assert res["wrist_path_err"] < 0.03
    assert res["handshape_deg"] < 1.0
    assert res["palm_orient_deg"] < 1.0


def test_swapped_and_mirrored_hands_are_caught():
    # 1. Two-handed Left <-> Right mirror/swap (Right and Left clearly separated in body space)
    swapped = _make_clip(14, two_hands=True, shift_right=(-0.4, 0.2, 0.0), shift_left=(0.4, -0.2, 0.0))
    s_seq = F.from_clip(swapped)
    mir_seq = F._mirror_sequence(s_seq)
    res_mir = F.compare_sequences(s_seq, mir_seq)
    assert res_mir["passed"] is False
    assert res_mir["mirror_suspected"] is True or res_mir["swap_rate"] > 0.5
    assert any("mirror" in r or "swap" in r or "wrist" in r for r in res_mir["fail_reasons"])

    # 2. One-handed sign moved to the wrong hand (Right -> Left)
    one_r = F.from_clip(_make_clip(12, only_side="Right"))
    one_l = F.from_clip(_make_clip(12, only_side="Left"))
    res_side = F.compare_sequences(one_r, one_l)
    assert res_side["passed"] is False
    assert res_side["side_mismatch"] == 1.0


def test_wrong_handshape_is_caught_per_finger():
    # Flat open hand vs fist (all 4 fingers curled)
    open_seq = F.from_clip(_make_clip(12, two_hands=False))
    fist_seq = F.from_clip(_make_clip(12, two_hands=False, curl_right=("index", "middle", "ring", "little")))
    res = F.compare_sequences(open_seq, fist_seq)
    assert res["passed"] is False
    assert res["handshape_deg"] > 45.0
    assert res["wrist_path_err"] < 1e-6  # trajectory unchanged; purely handshape caught!
    assert res["palm_orient_deg"] < 1e-6  # palm orientation unchanged!

    # Single-finger difference (only index curled) caught specifically on index channel
    one_f = F.from_clip(_make_clip(12, two_hands=False, curl_right=("index",)))
    res1 = F.compare_sequences(open_seq, one_f)
    assert res1["finger_deg"]["index"] > 50.0
    assert res1["finger_deg"]["middle"] < 1.0
    assert res1["finger_deg"]["little"] < 1.0
    assert res1["passed"] is False  # caught by worst_finger_deg


def test_shifted_location_and_both_hands_relation_are_caught():
    base = F.from_clip(_make_clip(12, two_hands=True))
    # Shift both hands up by 0.6 shoulder widths -> catches location & wrist path, keeps both-hands relation intact
    shifted_both = F.from_clip(_make_clip(12, two_hands=True, shift_right=(0, 0.6, 0), shift_left=(0, 0.6, 0)))
    res_loc = F.compare_sequences(base, shifted_both)
    assert res_loc["passed"] is False
    assert res_loc["body_loc_err"] > 0.55
    assert res_loc["both_hands_err"] < 1e-6

    # Shift only right hand away by 0.5 sw -> catches both_hands_err
    shifted_one = F.from_clip(_make_clip(12, two_hands=True, shift_right=(0.5, 0, 0)))
    res_bh = F.compare_sequences(base, shifted_one)
    assert res_bh["passed"] is False
    assert res_bh["both_hands_err"] > 0.45


def test_wrong_palm_orientation_is_caught_independently():
    base = F.from_clip(_make_clip(12, two_hands=False))
    flipped = F.from_clip(_make_clip(12, two_hands=False, flip_palm_right=True))
    res = F.compare_sequences(base, flipped)
    assert res["passed"] is False
    assert res["palm_normal_deg"] > 170.0
    assert res["wrist_path_err"] < 1e-6
