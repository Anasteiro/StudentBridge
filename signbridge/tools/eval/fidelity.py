"""SA1 — Fidelity to the source video: frame-aligned (DTW) comparison between source keypoints and avatar replay.

Measures what reference-free checks (signcheck / Stage A) cannot: whether the avatar is making the RIGHT
sign (wrist trajectory, per-finger handshape, palm orientation, location relative to body, both-hands
spatial relation, face/head when present, and hand swap / mirroring).

Canonical per-frame representation (avatar axes: +X signer's left, +Y up, +Z forward out of chest):
  - wrists[side]            : 3D wrist relative to same-side shoulder, in shoulder widths (reach-scaled)
  - body_wrists[side]       : 3D wrist relative to shoulder midpoint (body center), in shoulder widths
  - palm_f[side], palm_n[s] : orthonormal palm forward (0->9) and palm normal ((5-0)x(17-0)) unit vectors
  - finger_dirs_local[side] : dict of 15 finger bone unit vectors in the hand's OWN palm frame [s, f, n]
  - finger_pts_local[side]  : (16, 3) non-palm finger landmarks in palm frame (palm-length units)
  - face                    : optional {"neck_q": [x,y,z,w], "expr": {name: val}}

Usage (from signbridge/):
  python tools/eval/fidelity.py --rig-run <eval_run_name> [--out-dir server/signs/meta/runs/sa1_...]
  python tools/eval/fidelity.py --replay-library server/signs --run sa1_baseline_rig [--sample 0]
"""
from __future__ import annotations

import argparse
import csv
import datetime
import json
import math
import os
import re
import socket
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "server"
for _p in (str(HERE), str(SERVER)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import lift3d  # noqa: E402
import metrics as M  # noqa: E402

SIDES = ("Right", "Left")
FINGER_NAMES = ("thumb", "index", "middle", "ring", "little")
FINGER_BONES = {
    "thumb":  [("ThumbMetacarpal", 1, 2), ("ThumbProximal", 2, 3), ("ThumbDistal", 3, 4)],
    "index":  [("IndexProximal", 5, 6), ("IndexIntermediate", 6, 7), ("IndexDistal", 7, 8)],
    "middle": [("MiddleProximal", 9, 10), ("MiddleIntermediate", 10, 11), ("MiddleDistal", 11, 12)],
    "ring":   [("RingProximal", 13, 14), ("RingIntermediate", 14, 15), ("RingDistal", 15, 16)],
    "little": [("LittleProximal", 17, 18), ("LittleIntermediate", 18, 19), ("LittleDistal", 19, 20)],
}
ALL_BONES = [b for fn in FINGER_NAMES for b in FINGER_BONES[fn]]
PALM_IDX = (0, 5, 9, 13, 17)
FINGER_PT_IDX = [i for i in range(21) if i not in PALM_IDX]

# Canonical knuckle positions & bone lengths (palm-length units) for reconstructing local finger points
# from avatar replay bone directions when 21-pt hand landmarks are not directly stored.
CANON_KNUCKLE = {
    "thumb":  np.array([0.28, 0.25, 0.08]),
    "index":  np.array([0.28, 0.94, 0.00]),
    "middle": np.array([0.00, 1.00, 0.00]),
    "ring":   np.array([-0.24, 0.90, 0.00]),
    "little": np.array([-0.46, 0.76, 0.00]),
}
CANON_BONE_LEN = {
    "thumb":  (0.32, 0.30, 0.24),
    "index":  (0.36, 0.24, 0.21),
    "middle": (0.40, 0.27, 0.23),
    "ring":   (0.36, 0.25, 0.22),
    "little": (0.28, 0.20, 0.19),
}
SHOULDER_OFFSET = {"Right": np.array([-0.5, 0.0, 0.0]), "Left": np.array([0.5, 0.0, 0.0])}

# Accuracy gate thresholds (documented starting points; never silently loosened).
THRESHOLDS = {
    "wrist_path_err": 0.25,     # shoulder widths
    "body_loc_err": 0.30,       # shoulder widths
    "both_hands_err": 0.30,     # shoulder widths (two-handed signs)
    "palm_orient_deg": 30.0,    # degrees
    "handshape_deg": 25.0,      # degrees (mean across active fingers)
    "worst_finger_deg": 40.0,   # degrees (single finger max error)
    "swap_rate": 0.10,          # share of frames where hands are crossed/swapped
    "side_mismatch": 0.25,      # share of frames where active sides disagree
}


def _unit(v: np.ndarray) -> np.ndarray:
    v = np.asarray(v, dtype=np.float64)
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else np.zeros_like(v)


def _ang_deg(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    c = max(-1.0, min(1.0, float(np.dot(a, b) / (na * nb))))
    return math.degrees(math.acos(c))


def _quat_angle_deg(q1, q2) -> float:
    a = np.asarray(q1, dtype=np.float64)
    b = np.asarray(q2, dtype=np.float64)
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    d = min(1.0, abs(float(np.dot(a / na, b / nb))))
    return math.degrees(2.0 * math.acos(d))


def hand_frame(p0: np.ndarray, p5: np.ndarray, p9: np.ndarray, p17: np.ndarray):
    """Orthonormal hand frame R (rows: s, f, n) where f = 0->9, n = (5-0)x(17-0) orthogonalized, s = f x n."""
    f = _unit(p9 - p0)
    n = _unit(np.cross(p5 - p0, p17 - p0))
    n = _unit(n - f * float(np.dot(n, f)))
    s = _unit(np.cross(f, n))
    R = np.stack([s, f, n], axis=0)
    return R, f, n


def _hand_from_pts21(P: np.ndarray) -> dict | None:
    """Extract palm orientation + palm-local finger bone directions & local finger points from 21x3 landmarks."""
    P = np.asarray(P, dtype=np.float64).reshape(21, 3)
    palm_len = float(np.linalg.norm(P[9] - P[0]))
    if palm_len < 1e-6:
        return None
    R, f, n = hand_frame(P[0], P[5], P[9], P[17])
    dirs_local = {}
    for bone, i, j in ALL_BONES:
        seg = P[j] - P[i]
        if float(np.linalg.norm(seg)) > 1e-6:
            dirs_local[bone] = R @ _unit(seg)
    pts_local = ((P - P[0]) / palm_len) @ R.T
    return {
        "palm_f": f,
        "palm_n": n,
        "dirs_local": dirs_local,
        "pts_local": pts_local[FINGER_PT_IDX],
    }


def _hand_from_rig_snapshot(snap_side: dict, side: str) -> dict | None:
    """Extract palm orientation + palm-local finger directions & local points from an evalpage.js rig snapshot."""
    pp = snap_side.get("palm") or {}
    if not all(k in pp for k in ("0", "5", "9", "17")):
        return None
    p0 = np.asarray(pp["0"], dtype=np.float64)
    p5 = np.asarray(pp["5"], dtype=np.float64)
    p9 = np.asarray(pp["9"], dtype=np.float64)
    p17 = np.asarray(pp["17"], dtype=np.float64)
    if float(np.linalg.norm(p9 - p0)) < 1e-6:
        return None
    R, f, n = hand_frame(p0, p5, p9, p17)
    dirs_world = snap_side.get("dirs") or {}
    dirs_local = {}
    for bone, _, _ in ALL_BONES:
        d = dirs_world.get(bone)
        if d is not None:
            du = _unit(np.asarray(d, dtype=np.float64))
            if float(np.linalg.norm(du)) > 0.5:
                dirs_local[bone] = R @ du

    # Reconstruct local finger points in palm-normalized space using canonical segment lengths
    # (for Left hand, palm normal flips in canonical knuckle X? Wait: R = [s, f, n] where s = f x n.
    # For Right hand (palm along -Y, fingers -X): f=(-1,0,0), n=(0,-1,0), s=f x n=(0,0,1) -> thumb is +s!
    # For Left hand (palm along -Y, fingers +X): f=(+1,0,0), n=(0,-1,0), s=f x n=(0,0,-1) -> thumb is -s!
    # Check actual thumb knuckle side from p5 - p17 projected onto s.)
    sgn = 1.0 if float(np.dot(p5 - p17, R[0])) >= 0 else -1.0
    pts_full = np.zeros((21, 3), dtype=np.float64)
    for fn in FINGER_NAMES:
        kn = CANON_KNUCKLE[fn].copy()
        kn[0] *= sgn
        cur = kn
        bones = FINGER_BONES[fn]
        lens = CANON_BONE_LEN[fn]
        # For thumb, point 1 is the knuckle; for fingers, point 5/9/13/17 is the palm knuckle (excluded from FINGER_PT_IDX)
        if fn == "thumb":
            pts_full[1] = cur
        for (bname, _i, j), blen in zip(bones, lens):
            dl = dirs_local.get(bname)
            if dl is None:
                dl = np.array([0.0, 1.0, 0.0])
            cur = cur + dl * blen
            pts_full[j] = cur
    return {
        "palm_f": f,
        "palm_n": n,
        "dirs_local": dirs_local,
        "pts_local": pts_full[FINGER_PT_IDX],
    }


# -------------------------------------------------------------------------------------- sequence extractors
def from_clip(clip: dict, *, arm_reach_scale: float | None = None) -> list[dict]:
    """Convert a stored SignBridge clip (poses/<id>.json) to canonical fidelity frames."""
    idle = set(clip.get("idle") or [])
    out = []
    for f in clip.get("frames") or []:
        if not isinstance(f, dict):
            continue
        wrists, body_wrists, hands = {}, {}, {}
        for side in SIDES:
            if side in idle:
                continue
            a = (f.get("a") or {}).get(side)
            hanging = False
            if isinstance(a, dict) and a.get("t"):
                t = np.asarray(a["t"], dtype=np.float64)
                if t[1] >= -1.3:  # skip hanging/resting arm (avatar.js hang rule relaxes it to REST)
                    l_clip = float(a.get("l") or 1.6)
                    scale = (arm_reach_scale / l_clip) if arm_reach_scale else 1.0
                    ts = t * scale
                    wrists[side] = ts
                    body_wrists[side] = ts + SHOULDER_OFFSET[side]
                else:
                    hanging = True
            h = (f.get("h") or {}).get(side)
            if not hanging and isinstance(h, list) and len(h) == 63:
                hd = _hand_from_pts21(np.asarray(h, dtype=np.float64).reshape(21, 3))
                if hd is not None:
                    hands[side] = hd
        face = {}
        q = f.get("q") or {}
        if isinstance(q, dict) and q.get("neck"):
            face["neck_q"] = [float(x) for x in q["neck"]]
        e = f.get("e") or {}
        if isinstance(e, dict) and e:
            face["expr"] = {k: float(v) for k, v in e.items() if isinstance(v, (int, float))}
        if wrists or hands:
            out.append({"wrists": wrists, "body_wrists": body_wrists, "hands": hands, "face": face or None})
    return out


def from_rig_run(run: dict, *, clip: dict | None = None) -> list[dict]:
    """Convert an evalpage.js rig replay (`prod` or `instant`) to canonical fidelity frames.

    Samples only frames during active clip playback (t >= 0) and skips idle/hanging arms that the clip does not drive.
    """
    geom = run.get("geometry") or {}
    steps = run.get("steps") or []
    clip_idle = set(clip.get("idle") or []) if clip is not None else set()
    clip_active_sides = None
    clip_hand_sides = None
    clip_frames = (clip.get("frames") or []) if clip is not None else []
    clip_fps = float(clip.get("fps") or 25.0) if clip is not None else 25.0
    if clip is not None:
        clip_seq = from_clip(clip)
        clip_active_sides = {
            side for fr in clip_seq for side in SIDES
            if side in fr["wrists"] or side in fr["hands"]
        }
        clip_hand_sides = {
            side for fr in clip_seq for side in SIDES
            if side in fr["hands"]
        }
    out = []
    for st in steps:
        t = st.get("t")
        if t is None or t < 0:
            continue
        sR, sL = st.get("Right"), st.get("Left")
        if not sR or not sL:
            continue
        SR = np.asarray(sR["S"], dtype=np.float64)
        SL = np.asarray(sL["S"], dtype=np.float64)
        mid = 0.5 * (SR + SL)
        sw = float(np.linalg.norm(SL - SR))
        if sw < 1e-6:
            gR = geom.get("Right") or {}
            sw = float(gR.get("sw") or 1.0)

        # Look up the corresponding clip frame at time t so we don't compare resting REST arms/hands
        # on frames where the clip didn't drive that side.
        cframe = None
        if clip_frames:
            ci = min(len(clip_frames) - 1, max(0, int(round(t * clip_fps))))
            cframe = clip_frames[ci]

        wrists, body_wrists, hands = {}, {}, {}
        for side in SIDES:
            if side in clip_idle:
                continue
            if clip_active_sides is not None and side not in clip_active_sides:
                continue
            if cframe is not None:
                ca = (cframe.get("a") or {}).get(side)
                ch = (cframe.get("h") or {}).get(side)
                c_has_a = isinstance(ca, dict) and bool(ca.get("t")) and float(ca["t"][1]) >= -1.3
                c_has_h = isinstance(ch, list) and len(ch) == 63 and (not isinstance(ca, dict) or not ca.get("t") or float(ca["t"][1]) >= -1.3)
                if not c_has_a and not c_has_h:
                    continue
            else:
                c_has_a = True
                c_has_h = True
            s = st.get(side)
            g = geom.get(side)
            if not s or not g:
                continue
            S = np.asarray(s["S"], dtype=np.float64)
            W = np.asarray(s["W"], dtype=np.float64)
            R_av = float(g["L1"] + g["L2"])
            l_reach = float(s.get("reach") or 1.6)
            w_rel = (W - S) / sw
            w_body = (W - mid) / sw
            if clip is not None and R_av > 1e-6:
                scale = (l_reach * sw) / R_av
                w_rel = w_rel * scale
                w_body = w_rel + SHOULDER_OFFSET[side]
            if w_rel[1] < -1.3:
                continue
            if c_has_a:
                wrists[side] = w_rel
                body_wrists[side] = w_body
            if c_has_h and (clip_hand_sides is None or side in clip_hand_sides):
                hd = _hand_from_rig_snapshot(s, side)
                if hd is not None:
                    hands[side] = hd
        if wrists or hands:
            out.append({"wrists": wrists, "body_wrists": body_wrists, "hands": hands, "face": None})
    return out


def from_raws(raws: list[dict], width: float, height: float, mirrored: bool = True, trim: bool = True, yaw: bool = False) -> list[dict]:
    """Convert raw video-tracked frames (feeder .src.json or eval track raws) to canonical fidelity frames."""
    if not raws:
        return []
    W, H = float(width or 1), float(height or 1)
    arms, _info = lift3d.lift(raws, W, H, mirrored=mirrored, yaw=yaw, floor=lift3d.PRIOR_LENGTHS)
    yaws = _info.get("yaw") or [0.0] * len(raws)
    if trim:
        has_h = [bool(r.get("right") or r.get("left")) for r in raws]
        if any(has_h):
            a0 = max(0, has_h.index(True) - 3)
            b0 = min(len(raws), len(has_h) - has_h[::-1].index(True) + 3)
            raws = raws[a0:b0]
            arms = arms[a0:b0]
            yaws = yaws[a0:b0]
    out = []
    for r, a_frame, yaw in zip(raws, arms, yaws):
        wrists, body_wrists, hands = {}, {}, {}
        for side in SIDES:
            a = a_frame.get(side)
            hanging = False
            if a and a.get("t"):
                t = np.asarray(a["t"], dtype=np.float64)
                if t[1] >= -1.3:
                    wrists[side] = t
                    body_wrists[side] = t + SHOULDER_OFFSET[side]
                else:
                    hanging = True
            lm = r.get(side.lower())
            if not hanging and lm and len(lm) == 21:
                P = np.array([
                    [((1.0 - p[0]) if mirrored else p[0]) * W, -p[1] * H, -(p[2] if len(p) > 2 else 0.0) * W]
                    for p in lm
                ], dtype=np.float64)
                P = P - P[0]
                s = float(np.linalg.norm(P[9]))
                if s > 1e-6:
                    P = P / s
                    if abs(yaw) > 1e-6:
                        P = P @ lift3d._rot_y(-yaw).T
                    hd = _hand_from_pts21(P)
                    if hd is not None:
                        hands[side] = hd
        if wrists or hands:
            out.append({"wrists": wrists, "body_wrists": body_wrists, "hands": hands, "face": None})
    return out


# -------------------------------------------------------------------------------------- DTW & comparison
def _frame_feature(fr: dict) -> np.ndarray:
    """Compact multi-channel feature vector for DTW temporal alignment."""
    v = []
    for side in SIDES:
        w = fr["body_wrists"].get(side)
        v.extend(w.tolist() if w is not None else [0.0, -1.5, 0.0])
        h = fr["hands"].get(side)
        if h is not None:
            v.extend((h["palm_n"] * 0.4).tolist())
            v.extend((h["palm_f"] * 0.4).tolist())
        else:
            v.extend([0.0] * 6)
    return np.asarray(v, dtype=np.float64)


def dtw_align(src_seq: list[dict], av_seq: list[dict]) -> list[tuple[int, int]]:
    """Optimal monotonic frame alignment between source and avatar sequences via DTW."""
    n, m = len(src_seq), len(av_seq)
    if n == 0 or m == 0:
        return []
    # Subsample very long 60 Hz sequences to <= 180 frames for fast O(NM) alignment while preserving timing
    step_a = max(1, m // 180)
    av_idx = list(range(0, m, step_a))
    if av_idx[-1] != m - 1:
        av_idx.append(m - 1)
    A = np.stack([_frame_feature(f) for f in src_seq], axis=0)
    B = np.stack([_frame_feature(av_seq[j]) for j in av_idx], axis=0)
    mm = len(av_idx)
    # Pairwise Euclidean distance matrix
    diff = A[:, None, :] - B[None, :, :]
    D = np.linalg.norm(diff, axis=2)

    acc = np.full((n + 1, mm + 1), np.inf, dtype=np.float64)
    ptr = np.zeros((n + 1, mm + 1), dtype=np.int8)
    acc[0, 0] = 0.0
    for i in range(1, n + 1):
        row_d = D[i - 1]
        for j in range(1, mm + 1):
            c0 = acc[i - 1, j - 1]
            c1 = acc[i - 1, j]
            c2 = acc[i, j - 1]
            if c0 <= c1 and c0 <= c2:
                acc[i, j] = row_d[j - 1] + c0
                ptr[i, j] = 0
            elif c1 <= c2:
                acc[i, j] = row_d[j - 1] + c1
                ptr[i, j] = 1
            else:
                acc[i, j] = row_d[j - 1] + c2
                ptr[i, j] = 2

    path = []
    i, j = n, mm
    while i > 0 and j > 0:
        path.append((i - 1, av_idx[j - 1]))
        p = ptr[i, j]
        if p == 0:
            i -= 1
            j -= 1
        elif p == 1:
            i -= 1
        else:
            j -= 1
    path.reverse()
    return path


def _mirror_sequence(seq: list[dict]) -> list[dict]:
    """Mirror a sequence across X and swap Right <-> Left (used to test for mirrored/swapped recordings)."""
    flip = np.array([-1.0, 1.0, 1.0])
    out = []
    for f in seq:
        w2, bw2, h2 = {}, {}, {}
        for side in SIDES:
            other = "Left" if side == "Right" else "Right"
            if side in f["wrists"]:
                w2[other] = f["wrists"][side] * flip
            if side in f["body_wrists"]:
                bw2[other] = f["body_wrists"][side] * flip
            if side in f["hands"]:
                hd = f["hands"][side]
                h2[other] = {
                    "palm_f": hd["palm_f"] * flip,
                    "palm_n": -(hd["palm_n"] * flip),
                    "dirs_local": hd["dirs_local"],
                    "pts_local": hd["pts_local"],
                }
        out.append({"wrists": w2, "body_wrists": bw2, "hands": h2, "face": f.get("face")})
    return out


def _channel_errors(src_seq: list[dict], av_seq: list[dict], path: list[tuple[int, int]]) -> dict:
    wrist_errs, body_errs, both_errs = [], [], []
    palm_n_errs, palm_f_errs = [], []
    finger_errs = {fn: [] for fn in FINGER_NAMES}
    hs_dists = []
    face_errs = []
    swaps, swap_checks = 0, 0
    side_mismatches = 0

    for i, j in path:
        sf, af = src_seq[i], av_seq[j]
        s_sides = set(sf["wrists"]) | set(sf["hands"])
        a_sides = set(af["wrists"]) | set(af["hands"])
        if s_sides != a_sides:
            side_mismatches += 1

        # Wrist path & body location + hand-swap check
        for side in SIDES:
            other = "Left" if side == "Right" else "Right"
            sw = sf["wrists"].get(side)
            aw = af["wrists"].get(side)
            if sw is not None and aw is not None:
                wrist_errs.append(float(np.linalg.norm(aw - sw)))
            sb = sf["body_wrists"].get(side)
            ab = af["body_wrists"].get(side)
            if sb is not None and ab is not None:
                body_errs.append(float(np.linalg.norm(ab - sb)))
                # Swap check: is avatar's hand closer to the OTHER source hand in body space?
                sb_other = sf["body_wrists"].get(other)
                if sb_other is not None:
                    d_same = float(np.linalg.norm(ab - sb))
                    d_cross = float(np.linalg.norm(ab - sb_other))
                    # Only count as swap if the two source hands are clearly separated (>0.15 sw)
                    if float(np.linalg.norm(sb - sb_other)) > 0.15:
                        swap_checks += 1
                        if d_cross + 0.05 < d_same:
                            swaps += 1

        # Both-hands spatial relation
        if "Right" in sf["body_wrists"] and "Left" in sf["body_wrists"] and "Right" in af["body_wrists"] and "Left" in af["body_wrists"]:
            rel_s = sf["body_wrists"]["Right"] - sf["body_wrists"]["Left"]
            rel_a = af["body_wrists"]["Right"] - af["body_wrists"]["Left"]
            both_errs.append(float(np.linalg.norm(rel_a - rel_s)))

        # Palm orientation & per-finger handshape (in palm-local frame)
        for side in SIDES:
            sh = sf["hands"].get(side)
            ah = af["hands"].get(side)
            if sh is None or ah is None:
                continue
            palm_n_errs.append(_ang_deg(sh["palm_n"], ah["palm_n"]))
            palm_f_errs.append(_ang_deg(sh["palm_f"], ah["palm_f"]))
            for fn in FINGER_NAMES:
                ferrs = []
                for bname, _, _ in FINGER_BONES[fn]:
                    ds = sh["dirs_local"].get(bname)
                    da = ah["dirs_local"].get(bname)
                    if ds is not None and da is not None:
                        ferrs.append(_ang_deg(ds, da))
                if ferrs:
                    finger_errs[fn].append(float(np.mean(ferrs)))
            if sh.get("pts_local") is not None and ah.get("pts_local") is not None:
                hs_dists.append(float(np.mean(np.linalg.norm(sh["pts_local"] - ah["pts_local"], axis=1))))

        # Face / head (optional)
        sfc, afc = sf.get("face"), af.get("face")
        if sfc and afc:
            if sfc.get("neck_q") and afc.get("neck_q"):
                face_errs.append(_quat_angle_deg(sfc["neck_q"], afc["neck_q"]))

    def _mean(xs):
        return float(np.mean(xs)) if xs else None

    def _p95(xs):
        return float(np.percentile(xs, 95)) if xs else None

    per_finger = {fn: _mean(finger_errs[fn]) for fn in FINGER_NAMES}
    valid_fingers = [v for v in per_finger.values() if v is not None]
    palm_n = _mean(palm_n_errs)
    palm_f = _mean(palm_f_errs)
    palm_orient = _mean([x for x in (palm_n, palm_f) if x is not None])

    return {
        "aligned_frames": len(path),
        "wrist_path_err": _mean(wrist_errs),
        "wrist_path_p95": _p95(wrist_errs),
        "body_loc_err": _mean(body_errs),
        "both_hands_err": _mean(both_errs),
        "palm_normal_deg": palm_n,
        "palm_forward_deg": palm_f,
        "palm_orient_deg": palm_orient,
        "handshape_deg": _mean(valid_fingers),
        "worst_finger_deg": max(valid_fingers) if valid_fingers else None,
        "finger_deg": per_finger,
        "handshape_dist": _mean(hs_dists),
        "face_deg": _mean(face_errs),
        "swap_rate": (swaps / swap_checks) if swap_checks else 0.0,
        "side_mismatch": (side_mismatches / len(path)) if path else 1.0,
    }


def compare_sequences(src_seq: list[dict], av_seq: list[dict], *, thresholds: dict | None = None) -> dict:
    """Compare a source trajectory against an avatar replay trajectory (frame-aligned by DTW).

    Returns per-channel errors, per-finger breakdown, mirror/swap flags, overall score (0-100, 100=identical),
    and gate verdict (`passed`, `fail_reasons`).
    """
    th = dict(THRESHOLDS, **(thresholds or {}))
    if not src_seq or not av_seq:
        return {
            "ok": False,
            "passed": False,
            "fidelity_score": 0.0,
            "fidelity_err": 1.0,
            "fail_reasons": ["empty_sequence"],
            "mirror_suspected": False,
        }

    path = dtw_align(src_seq, av_seq)
    ch = _channel_errors(src_seq, av_seq, path)

    # Mirror / left-right swap check: would mirroring avatar (X flip + Right<->Left) dramatically improve fit?
    mir_seq = _mirror_sequence(av_seq)
    mir_path = dtw_align(src_seq, mir_seq)
    mir_ch = _channel_errors(src_seq, mir_seq, mir_path)

    def _loc_cost(c):
        vals = [x for x in (c.get("wrist_path_err"), c.get("body_loc_err")) if x is not None]
        # Penalize side mismatch heavily so 1-handed Left-vs-Right flip is always detected
        base = float(np.mean(vals)) if vals else 1.0
        return base + 1.5 * float(c.get("side_mismatch") or 0.0)

    normal_cost = _loc_cost(ch)
    mir_cost = _loc_cost(mir_ch)
    mirror_suspected = (mir_cost + 0.15 < normal_cost) and (mir_cost < 0.6 * normal_cost)

    # Normalized channel errors (0 = identical, 1.0 = at failure threshold)
    norm_terms = {}
    fail_reasons = []

    def _check(key, label=None):
        val = ch.get(key)
        lim = th[key]
        if val is None:
            return
        norm_terms[key] = val / lim
        if val > lim:
            fail_reasons.append(f"{label or key}: {val:.3g} > {lim:g}")

    _check("wrist_path_err")
    _check("body_loc_err")
    _check("both_hands_err")
    _check("palm_orient_deg")
    _check("handshape_deg")
    _check("worst_finger_deg")
    _check("swap_rate")
    _check("side_mismatch")
    if mirror_suspected:
        fail_reasons.append(f"mirrored_or_swapped_hands: normal_cost={normal_cost:.3f} vs mirrored={mir_cost:.3f}")
        norm_terms["mirror"] = 1.5

    # Weighted normalized fidelity error (0.0 = identical, >= 1.0 fails gate)
    if norm_terms:
        mean_norm = float(np.mean(list(norm_terms.values())))
        max_norm = float(max(norm_terms.values()))
        # Blend mean + worst channel so a single catastrophic channel (e.g. swapped hand or wrong finger) can't hide
        fidelity_err = 0.5 * mean_norm + 0.5 * max_norm
    else:
        fidelity_err = 1.0
        fail_reasons.append("no_overlapping_channels")

    fidelity_score = max(0.0, min(100.0, 100.0 * (1.0 - 0.5 * fidelity_err)))
    passed = len(fail_reasons) == 0

    def _r(v, d=4):
        return None if v is None else round(float(v), d)

    return {
        "ok": True,
        "passed": passed,
        "fidelity_score": round(fidelity_score, 2),
        "fidelity_err": round(fidelity_err, 4),
        "fail_reasons": fail_reasons,
        "mirror_suspected": bool(mirror_suspected),
        "aligned_frames": ch["aligned_frames"],
        "src_frames": len(src_seq),
        "av_frames": len(av_seq),
        "wrist_path_err": _r(ch["wrist_path_err"]),
        "wrist_path_p95": _r(ch["wrist_path_p95"]),
        "body_loc_err": _r(ch["body_loc_err"]),
        "both_hands_err": _r(ch["both_hands_err"]),
        "palm_orient_deg": _r(ch["palm_orient_deg"], 2),
        "palm_normal_deg": _r(ch["palm_normal_deg"], 2),
        "palm_forward_deg": _r(ch["palm_forward_deg"], 2),
        "handshape_deg": _r(ch["handshape_deg"], 2),
        "worst_finger_deg": _r(ch["worst_finger_deg"], 2),
        "finger_deg": {fn: _r(v, 2) for fn, v in ch["finger_deg"].items()},
        "handshape_dist": _r(ch["handshape_dist"]),
        "face_deg": _r(ch["face_deg"], 2),
        "swap_rate": _r(ch["swap_rate"]),
        "side_mismatch": _r(ch["side_mismatch"]),
    }


# -------------------------------------------------------------------------------------- headless Chrome rig runner
def find_chrome() -> str:
    candidates = [
        os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
        os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise SystemExit("Google Chrome not found; pass --chrome-exe")


def run_rig_headless(library: Path, run_name: str, *, ids: list[str] | None = None, sample: int = 0,
                     include_all_kinds: bool = True, chrome_exe: str = "", timeout_s: int = 3600,
                     cfg_extra: dict | None = None) -> Path:
    """Replay clips through the real SignAvatar (evalpage.js rig mode) using headless Chrome (no visible window)."""
    import run as R

    poses_dir = library / "poses"
    files = sorted(poses_dir.glob("*.json"))
    items = []
    for f in files:
        if ids and f.stem not in ids:
            continue
        if re.search(r"\.v\d+$", f.stem):
            continue
        try:
            head = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        frames = head.get("frames") or []
        if not frames:
            continue
        has_ah = any(isinstance(fr, dict) and (fr.get("a") or fr.get("h")) for fr in frames)
        if not has_ah:
            continue
        src = str(head.get("source", ""))
        kind = "dictasign" if src.startswith("dictasign") else "dataset" if src.startswith("dataset") else "letter" if f.stem.startswith("letter-") else "other"
        if not include_all_kinds and kind not in ("dictasign", "dataset"):
            continue
        items.append({"id": f.stem, "clip": str(f.resolve()), "source_kind": kind, "source": src[:80]})
    if sample and not ids:
        items = items[:sample]
    if not items:
        raise SystemExit("No eligible clips to replay.")

    av = library / "avatars" / "default.vrm"
    if not av.exists():
        av = SERVER / "signs" / "avatars" / "default.vrm"
    share = ROOT / "web" / "eval_avatar"
    share.mkdir(exist_ok=True)
    if not (share / av.name).exists():
        import shutil
        shutil.copyfile(av, share / av.name)

    run_dir = R.RUNS / run_name
    cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": True,
           "avatar": f"/web/eval_avatar/{av.name}", "avatar_file": str(av.resolve()), "library": str(library.resolve())}
    cfg.update(cfg_extra or {})
    R.write_job(run_dir, "rig", cfg, items)

    left = R.remaining(run_dir)
    print(f"SA1 rig replay ({run_name}): {len(items)} items, {left} remaining -> {run_dir}", flush=True)
    if left == 0:
        return run_dir

    port = R.free_port()
    srv = R.serve(run_dir, port, wilor=False)
    url = f"http://127.0.0.1:{port}/eval.html"
    exe = chrome_exe or find_chrome()
    prof = run_dir / "chrome-headless-profile"
    cmd = [
        exe,
        "--headless=new",
        f"--user-data-dir={prof}",
        "--disable-gpu",
        "--use-gl=angle",
        "--use-angle=swiftshader",
        "--enable-unsafe-swiftshader",
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--no-first-run",
        "--no-default-browser-check",
        "--autoplay-policy=no-user-gesture-required",
        url,
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    last_left = left
    stall_t = t0
    try:
        while True:
            cur = R.remaining(run_dir)
            if cur != last_left:
                done = len(items) - cur
                elapsed = time.time() - t0
                rate = done / max(elapsed, 0.1)
                eta = cur / max(rate, 1e-6)
                print(f"  [{done}/{len(items)}] {rate:.1f} clips/s, ETA {eta:.0f}s", flush=True)
                last_left = cur
                stall_t = time.time()
            if cur == 0:
                break
            if time.time() - t0 > timeout_s:
                raise SystemExit(f"Timeout after {timeout_s}s ({cur} remaining)")
            if time.time() - stall_t > 120:
                raise SystemExit(f"Headless Chrome stalled for 120s ({cur} remaining)")
            if proc.poll() is not None and cur > 0:
                raise SystemExit(f"Headless Chrome exited early with code {proc.returncode} ({cur} remaining)")
            time.sleep(1.5)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        srv.should_exit = True
    return run_dir


# -------------------------------------------------------------------------------------- library evaluation
def evaluate_rig_run(run_dir: Path, *, takes_dir: Path | None = None, out_dir: Path | None = None) -> dict:
    """Compute SA1 fidelity metrics over a completed rig evaluation run (clip->avatar AND raw_src->avatar where available)."""
    from serve import safe_name

    run_dir = Path(run_dir)
    job = json.loads((run_dir / "job.json").read_text(encoding="utf-8"))
    out_dir = Path(out_dir) if out_dir else (run_dir / "fidelity")
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    src_video_rows = []
    failed_items = []
    for it in job["items"]:
        sid = it["id"]
        raw_p = run_dir / "raw" / safe_name(sid)
        if not raw_p.exists():
            continue
        rec = json.loads(raw_p.read_text(encoding="utf-8"))
        if not rec.get("ok"):
            failed_items.append({"id": sid, "error": rec.get("error", "")[:200]})
            continue
        clip = json.loads(Path(it["clip"]).read_text(encoding="utf-8"))
        src_seq = from_clip(clip)
        av_seq = from_rig_run(rec["prod"], clip=clip)
        res = compare_sequences(src_seq, av_seq)
        row = {
            "id": sid,
            "source_kind": it.get("source_kind", ""),
            "mode": "clip_vs_avatar",
            **{k: v for k, v in res.items() if k not in ("finger_deg", "fail_reasons")},
            "thumb_deg": (res.get("finger_deg") or {}).get("thumb"),
            "index_deg": (res.get("finger_deg") or {}).get("index"),
            "middle_deg": (res.get("finger_deg") or {}).get("middle"),
            "ring_deg": (res.get("finger_deg") or {}).get("ring"),
            "little_deg": (res.get("finger_deg") or {}).get("little"),
            "fail_reasons": "; ".join(res.get("fail_reasons") or []),
        }
        rows.append(row)

        # If raw tracked source video keypoints exist in feeder_data/takes/<id>/*.src.json
        # AND belong to the SAME source video as the clip, also score source->avatar!
        if takes_dir and (takes_dir / sid).is_dir():
            clip_src = str(clip.get("source", ""))
            clip_src_clean = clip_src.removeprefix("dataset:").strip()
            matched_src = None
            for sp in sorted((takes_dir / sid).glob("*.src.json")):
                meta_p = sp.with_name(sp.name.replace(".src.json", ".json"))
                if meta_p.exists():
                    try:
                        tm = json.loads(meta_p.read_text(encoding="utf-8"))
                        tsrc = str(tm.get("source", "")).strip()
                        if tsrc and (tsrc == clip_src or tsrc == clip_src_clean):
                            matched_src = sp
                            break
                    except Exception:
                        continue
            if matched_src is not None:
                try:
                    sd = json.loads(matched_src.read_text(encoding="utf-8"))
                    raw_seq = from_raws(sd.get("raws") or [], sd.get("width") or 1, sd.get("height") or 1,
                                        mirrored=bool(sd.get("mirrored", True)))
                    if raw_seq:
                        r_src = compare_sequences(raw_seq, av_seq)
                        src_video_rows.append({
                            "id": sid,
                            "source_kind": it.get("source_kind", ""),
                            "mode": "source_video_vs_avatar",
                            **{k: v for k, v in r_src.items() if k not in ("finger_deg", "fail_reasons")},
                            "thumb_deg": (r_src.get("finger_deg") or {}).get("thumb"),
                            "index_deg": (r_src.get("finger_deg") or {}).get("index"),
                            "middle_deg": (r_src.get("finger_deg") or {}).get("middle"),
                            "ring_deg": (r_src.get("finger_deg") or {}).get("ring"),
                            "little_deg": (r_src.get("finger_deg") or {}).get("little"),
                            "fail_reasons": "; ".join(r_src.get("fail_reasons") or []),
                        })
                except Exception:
                    pass

    def _agg(rs: list[dict]) -> dict:
        if not rs:
            return {"count": 0}
        metric_keys = [
            "fidelity_score", "fidelity_err", "wrist_path_err", "wrist_path_p95", "body_loc_err",
            "both_hands_err", "palm_orient_deg", "palm_normal_deg", "palm_forward_deg",
            "handshape_deg", "worst_finger_deg", "thumb_deg", "index_deg", "middle_deg",
            "ring_deg", "little_deg", "handshape_dist", "swap_rate", "side_mismatch",
        ]
        stats = {}
        for k in metric_keys:
            vals = [r[k] for r in rs if isinstance(r.get(k), (int, float)) and not isinstance(r.get(k), bool)]
            if vals:
                stats[k] = {
                    "n": len(vals),
                    "median": round(float(statistics.median(vals)), 4),
                    "mean": round(float(statistics.fmean(vals)), 4),
                    "p90": round(float(np.percentile(vals, 90)), 4),
                    "max": round(float(max(vals)), 4),
                }
        passed = sum(1 for r in rs if r.get("passed"))
        by_kind = {}
        for kind in sorted({r["source_kind"] for r in rs}):
            sub = [r for r in rs if r["source_kind"] == kind]
            pk = sum(1 for r in sub if r.get("passed"))
            by_kind[kind] = {
                "count": len(sub),
                "passed": pk,
                "pass_rate": round(100.0 * pk / len(sub), 1),
                "median_score": round(float(statistics.median(r["fidelity_score"] for r in sub)), 2),
                "median_wrist_err": round(float(statistics.median(r["wrist_path_err"] for r in sub if r.get("wrist_path_err") is not None)), 4) if any(r.get("wrist_path_err") is not None for r in sub) else None,
                "median_palm_deg": round(float(statistics.median(r["palm_orient_deg"] for r in sub if r.get("palm_orient_deg") is not None)), 2) if any(r.get("palm_orient_deg") is not None for r in sub) else None,
                "median_handshape_deg": round(float(statistics.median(r["handshape_deg"] for r in sub if r.get("handshape_deg") is not None)), 2) if any(r.get("handshape_deg") is not None for r in sub) else None,
            }
        reason_counts = {}
        for r in rs:
            for part in (r.get("fail_reasons") or "").split("; "):
                if part:
                    rk = part.split(":", 1)[0]
                    reason_counts[rk] = reason_counts.get(rk, 0) + 1
        worst = sorted(rs, key=lambda r: r["fidelity_score"])[:25]
        return {
            "count": len(rs),
            "passed": passed,
            "failed": len(rs) - passed,
            "pass_rate": round(100.0 * passed / len(rs), 1),
            "metrics": stats,
            "by_source_kind": by_kind,
            "fail_reason_counts": dict(sorted(reason_counts.items(), key=lambda kv: -kv[1])),
            "worst_25": [{"id": r["id"], "source_kind": r["source_kind"], "score": r["fidelity_score"],
                          "wrist": r["wrist_path_err"], "palm_deg": r["palm_orient_deg"],
                          "hs_deg": r["handshape_deg"], "reasons": r["fail_reasons"]} for r in worst],
        }

    if rows:
        with open(out_dir / "fidelity_items.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    if src_video_rows:
        with open(out_dir / "fidelity_source_video.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(src_video_rows[0].keys()))
            w.writeheader()
            w.writerows(src_video_rows)

    summary = {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "run_dir": str(run_dir),
        "thresholds": THRESHOLDS,
        "replay_errors": failed_items,
        "clip_vs_avatar": _agg(rows),
        "source_video_vs_avatar": _agg(src_video_rows),
    }
    (out_dir / "fidelity_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SA1 fidelity evaluation (source/clip vs avatar replay).")
    ap.add_argument("--replay-library", default="", help="Replay all clips in this signs dir using headless Chrome")
    ap.add_argument("--run", default="sa1_baseline_rig", help="Evaluation run folder name under eval_runs/")
    ap.add_argument("--ids", default="", help="Comma-separated sign IDs (optional)")
    ap.add_argument("--sample", type=int, default=0, help="Limit to N clips (0 = all)")
    ap.add_argument("--rig-run", default="", help="Score an existing eval_runs/<name> rig run")
    ap.add_argument("--takes-dir", default=str(SERVER / "feeder_data" / "takes"), help="Folder with raw .src.json takes")
    ap.add_argument("--out-dir", default="", help="Output folder for fidelity CSV/JSON")
    ap.add_argument("--cfg", default="", help="JSON object merged into the replay config, e.g. {\"hand_ease\": 1e-12}")
    a = ap.parse_args(argv)

    if a.replay_library:
        ids = [x for x in a.ids.split(",") if x] if a.ids else None
        run_dir = run_rig_headless(Path(a.replay_library), a.run, ids=ids, sample=a.sample,
                                   cfg_extra=json.loads(a.cfg) if a.cfg else None)
    elif a.rig_run:
        run_dir = ROOT / "eval_runs" / a.rig_run
    else:
        ap.error("Specify --replay-library DIR or --rig-run NAME")

    takes = Path(a.takes_dir) if a.takes_dir and Path(a.takes_dir).is_dir() else None
    out_dir = Path(a.out_dir) if a.out_dir else None
    summary = evaluate_rig_run(run_dir, takes_dir=takes, out_dir=out_dir)

    cva = summary["clip_vs_avatar"]
    sva = summary["source_video_vs_avatar"]
    print(f"SA1 clip->avatar: {cva['count']} signs, {cva['passed']} passed ({cva.get('pass_rate', 0)}%), "
          f"median score {cva['metrics']['fidelity_score']['median'] if cva['count'] else 0}")
    if sva["count"]:
        print(f"SA1 source_video->avatar: {sva['count']} signs, {sva['passed']} passed ({sva.get('pass_rate', 0)}%), "
              f"median score {sva['metrics']['fidelity_score']['median']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
