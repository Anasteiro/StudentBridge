"""Principled pose repair for recordings flagged by server/signcheck.py.

Repair before dropping: fixes monocular tracking noise that makes valid signs fail mechanical checks
(bone-length stretching, short dropouts, stray resting-hand flickers, minor/spike joint overshoots)
while refusing to "repair" genuinely collapsed/inverted hand recordings (those stay quarantined).

    python tools/repair_poses.py --dry-run          preview repairs without touching files
    python tools/repair_poses.py                    repair flagged poses in server/signs/poses/
    python tools/repair_poses.py --library DIR      repair a specific signs/ directory

Every pose keeps its original `source` field and all provenance metadata. A `repaired` dict records
the operations applied and before/after signcheck stats.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "server"
if str(SERVER) not in sys.path:
    sys.path.insert(0, str(SERVER))

import handprior  # noqa: E402
import signcheck  # noqa: E402

VERSION = "repair_poses-1"
SIDES = ("Left", "Right")

# Kinematic tree from wrist (0) outward; parents always precede children.
TREE_EDGES = [
    (0, 1), (1, 2), (2, 3), (3, 4),
    (0, 5), (5, 6), (6, 7), (7, 8),
    (0, 9), (9, 10), (10, 11), (11, 12),
    (0, 13), (13, 14), (14, 15), (15, 16),
    (0, 17), (17, 18), (18, 19), (19, 20),
]

# Each finger chain: (parent_of_first_joint, [joints...]) so clamping propagates down the chain.
FINGER_CHAINS = [
    (0, [1, 2, 3, 4]),
    (0, [5, 6, 7, 8]),
    (0, [9, 10, 11, 12]),
    (0, [13, 14, 15, 16]),
    (0, [17, 18, 19, 20]),
]

# Joint bend ceiling in degrees (signcheck flags >120 deg; 115 deg leaves safe margin without flattening curls).
MAX_JOINT_DEG = 115.0
# Honesty gate: if post-despike active hand still has >50% impossible frames AND median worst angle >130 deg,
# the underlying tracking collapsed/inverted across the clip — refuse to invent a handshape (quarantine instead).
SEVERE_BAD_SHARE = 0.50
SEVERE_MEDIAN_DEG = 130.0
MIN_BONE_LEN = 0.04


def _unit(v: np.ndarray) -> np.ndarray:
    n = float(np.linalg.norm(v))
    return v / n if n > 1e-9 else np.zeros_like(v)


def _extract_hand_seq(frames: list, side: str) -> list:
    out = []
    for f in frames:
        h = (f.get("h") or {}).get(side) if isinstance(f, dict) else None
        if isinstance(h, list) and len(h) == 63:
            out.append(np.asarray(h, dtype=np.float64).reshape(21, 3))
        else:
            out.append(None)
    return out


def _write_hand_seq(frames: list, side: str, seq: list) -> None:
    for f, P in zip(frames, seq):
        if P is None:
            if isinstance(f.get("h"), dict) and side in f["h"]:
                f["h"].pop(side, None)
        else:
            f.setdefault("h", {})[side] = [round(float(v), 4) for v in P.reshape(-1)]


def _drop_stray_resting_hands(frames: list, ops: list) -> None:
    """Remove a non-dominant hand that briefly flickers into frame while resting at waist/lap height."""
    n = len(frames)
    if n < 5:
        return
    counts = {s: sum(1 for f in frames if (f.get("h") or {}).get(s)) for s in SIDES}
    for side in SIDES:
        other = "Right" if side == "Left" else "Left"
        if counts[side] == 0 or counts[other] / n < 0.50:
            continue
        if counts[side] / n >= 0.30:
            continue
        ys = [f["a"][side]["t"][1] for f in frames
              if isinstance(f.get("a"), dict) and isinstance(f["a"].get(side), dict) and "t" in f["a"][side]]
        if not ys:
            continue
        max_y, rise = max(ys), max(ys) - min(ys)
        if max_y < -0.75 and rise < 0.40:
            for f in frames:
                if isinstance(f.get("h"), dict):
                    f["h"].pop(side, None)
            ops.append(f"drop_stray_resting_{side.lower()}({counts[side]}/{n},max_y={max_y:.2f})")


def _bridge_short_gaps(seq: list, max_gap: int = 4) -> tuple[list, int]:
    """Linearly interpolate hand landmarks across short tracking dropouts (<= max_gap frames)."""
    out, n, i, filled = list(seq), len(seq), 0, 0
    while i < n:
        if out[i] is None:
            j = i
            while j < n and out[j] is None:
                j += 1
            if 0 < i and j < n and (j - i) <= max_gap:
                a, b = out[i - 1], out[j]
                for k in range(i, j):
                    w = (k - i + 1) / (j - i + 1)
                    out[k] = a + (b - a) * w
                    filled += 1
            i = j
        else:
            i += 1
    return out, filled


def _stabilize_bone_lengths(seq: list) -> tuple[list | None, float]:
    """Normalize palm scale and enforce per-clip median bone lengths along the hand tree.

    Preserves every bone's tracked 3D unit direction while removing monocular depth stretching.
    Returns (new_seq, max_orig_cv) or (None, 0.0) if a bone's median length is degenerate.
    """
    present = [P for P in seq if P is not None]
    if len(present) < 2:
        return list(seq), 0.0

    # Normalize each frame relative to wrist with unit palm length d(0, 9) == 1.0
    normed = []
    for P in seq:
        if P is None:
            normed.append(None)
            continue
        Q = P - P[0]
        palm = float(np.linalg.norm(Q[9]))
        if palm < 1e-6:
            return None, 0.0
        normed.append(Q / palm)

    pres_n = [Q for Q in normed if Q is not None]
    med_len = {}
    max_cv = 0.0
    for a, b in TREE_EDGES:
        ls = np.array([float(np.linalg.norm(Q[b] - Q[a])) for Q in pres_n])
        m = float(np.mean(ls))
        if m > 1e-9:
            max_cv = max(max_cv, float(np.std(ls) / m))
        med = float(np.median(ls))
        if med < MIN_BONE_LEN:
            return None, max_cv
        med_len[(a, b)] = med

    rebuilt = []
    for Q in normed:
        if Q is None:
            rebuilt.append(None)
            continue
        R = np.zeros_like(Q)
        for a, b in TREE_EDGES:
            u = _unit(Q[b] - Q[a])
            if float(np.linalg.norm(u)) < 1e-9:
                return None, max_cv
            R[b] = R[a] + u * med_len[(a, b)]
        rebuilt.append(R)
    return rebuilt, max_cv


def _joint_stats(seq: list) -> tuple[float, float]:
    """Return (bad_share > 120 deg, median worst-joint angle in degrees) across present frames."""
    present = [P for P in seq if P is not None]
    if not present:
        return 0.0, 0.0
    worsts = []
    for P in present:
        ma = 0.0
        for a, j, c in signcheck.JOINTS:
            u = P[j] - P[a]
            v = P[c] - P[j]
            ang = signcheck._angle(u.tolist(), v.tolist())
            if ang > ma:
                ma = ang
        worsts.append(ma)
    worsts.sort()
    bad_share = sum(1 for a in worsts if a > 120.0) / len(worsts)
    return bad_share, worsts[len(worsts) // 2]


def _clamp_hand_joints(P: np.ndarray, max_deg: float = MAX_JOINT_DEG) -> tuple[np.ndarray, int]:
    """Clamp finger joint angles > max_deg in-plane, propagating rigid rotations down each chain."""
    R = P.copy()
    clamped = 0
    max_rad = math.radians(max_deg)
    for root, chain in FINGER_CHAINS:
        pts = [root] + chain
        # For thumb (chain 1..4), signcheck checks joints (1,2,3) and (2,3,4); for fingers (0,5,6),(5,6,7),(6,7,8).
        start_k = 1 if chain[0] == 1 else 0
        for k in range(start_k, len(pts) - 2):
            a, j, c = pts[k], pts[k + 1], pts[k + 2]
            u = R[j] - R[a]
            v = R[c] - R[j]
            nu, nv = float(np.linalg.norm(u)), float(np.linalg.norm(v))
            if nu < 1e-9 or nv < 1e-9:
                continue
            uh, vh = u / nu, v / nv
            cos_a = max(-1.0, min(1.0, float(np.dot(uh, vh))))
            ang = math.acos(cos_a)
            if ang <= max_rad:
                continue
            clamped += 1
            # Rotate vh in the (uh, vh) plane back to max_rad from uh
            perp = vh - uh * cos_a
            np_norm = float(np.linalg.norm(perp))
            if np_norm < 1e-9:
                # 180-deg fold: pick a deterministic orthogonal direction using palm normal
                palm_n = np.cross(R[5] - R[0], R[17] - R[0])
                perp = palm_n - uh * float(np.dot(palm_n, uh))
                np_norm = float(np.linalg.norm(perp))
                if np_norm < 1e-9:
                    perp = np.cross(uh, np.array([0.0, 1.0, 0.0]))
                    np_norm = float(np.linalg.norm(perp)) or 1.0
            ph = perp / np_norm
            new_vh = uh * math.cos(max_rad) + ph * math.sin(max_rad)
            # Rotate the entire downstream sub-chain around R[j] by the same rotation (vh -> new_vh)
            axis = np.cross(vh, new_vh)
            sin_d = float(np.linalg.norm(axis))
            cos_d = max(-1.0, min(1.0, float(np.dot(vh, new_vh))))
            if sin_d > 1e-9:
                ax = axis / sin_d
                K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
                Rot = np.eye(3) + sin_d * K + (1.0 - cos_d) * (K @ K)
            else:
                Rot = np.eye(3)
            pivot = R[j].copy()
            for idx in pts[k + 2:]:
                R[idx] = pivot + Rot @ (R[idx] - pivot)
    return R, clamped


def _has_hand_swap_flicker(frames: list) -> bool:
    """Detect recordings where a single hand alternates between Left and Right IDs across frames."""
    l_set = {i for i, f in enumerate(frames) if isinstance(f, dict) and (f.get("h") or {}).get("Left")}
    r_set = {i for i, f in enumerate(frames) if isinstance(f, dict) and (f.get("h") or {}).get("Right")}
    if len(l_set) < 10 or len(r_set) < 10:
        return False
    union = l_set | r_set
    overlap = len(l_set & r_set) / len(union)
    if overlap >= 0.15:
        return False
    switches, prev = 0, None
    for i in sorted(union):
        cur = "B" if (i in l_set and i in r_set) else ("L" if i in l_set else "R")
        if prev is not None and cur != prev:
            switches += 1
        prev = cur
    return switches >= 4


def repair_pose(data: dict, *, letter: bool = False) -> dict:
    """Attempt principled repair on one pose dict.

    Returns {"status": "skipped"|"repaired"|"quarantined", "before": check, "after": check,
             "ops": [...], "reason": str, "data": repaired_dict_or_None}.
    """
    before = signcheck.check_pose(data, letter=letter)
    if before["verdict"] in ("ok", "unchecked") or letter:
        return {"status": "skipped", "before": before, "after": before, "ops": [], "reason": "already ok/unchecked", "data": None}

    # Never try to repair structural failures (unreadable, not-finite, too-short, frozen, jump)
    unfixable = [r for r in before["reasons"] if r.split(":")[0] in ("unreadable", "not-finite", "too-short", "frozen", "jump")]
    if unfixable:
        return {"status": "quarantined", "before": before, "after": before, "ops": [],
                "reason": f"structural failure: {'; '.join(unfixable)}", "data": None}

    if _has_hand_swap_flicker(data["frames"]):
        return {"status": "quarantined", "before": before, "after": before, "ops": [],
                "reason": "alternating Left/Right hand-ID swap across frames", "data": None}

    repaired = copy.deepcopy(data)
    frames = repaired["frames"]
    ops = []

    # 1. Remove stray resting-hand flickers (inactive hand barely seen at waist/lap height)
    _drop_stray_resting_hands(frames, ops)

    # 2. Bridge short tracking dropouts (<= 4 frames)
    for side in SIDES:
        seq = _extract_hand_seq(frames, side)
        if any(p is not None for p in seq):
            bridged, nfill = _bridge_short_gaps(seq, max_gap=4)
            if nfill:
                _write_hand_seq(frames, side, bridged)
                ops.append(f"bridge_gaps_{side.lower()}({nfill}f)")

    # Check if severe non-resting hand flicker remains (e.g., alternating Left/Right tracker swap)
    for side in SIDES:
        seq = _extract_hand_seq(frames, side)
        pres = sum(1 for p in seq if p is not None)
        if pres >= 2 and (len(seq) - pres) / len(seq) > signcheck.LIMITS["flicker"]:
            return {"status": "quarantined", "before": before, "after": before, "ops": ops,
                    "reason": f"persistent hand-flicker on {side} ({pres}/{len(seq)} frames present)", "data": None}

    # 3. Stabilize bone lengths per hand
    for side in SIDES:
        seq = _extract_hand_seq(frames, side)
        if sum(1 for p in seq if p is not None) >= 2:
            stab, orig_cv = _stabilize_bone_lengths(seq)
            if stab is None:
                return {"status": "quarantined", "before": before, "after": before, "ops": ops,
                        "reason": f"degenerate bone length on {side}", "data": None}
            if orig_cv > 0.02:
                _write_hand_seq(frames, side, stab)
                ops.append(f"stabilize_bones_{side.lower()}(cv={orig_cv:.2f}->0.00)")

    # 4. Temporal median smoothing of finger directions (handprior hold=2) when clip is long enough
    if len(frames) >= 5:
        frames, hp_info = handprior.apply(frames, hold=2, symmetry=False)
        repaired["frames"] = frames
        ops.append("handprior_median(hold=2)")

    # 5. Honesty Gate BEFORE clamping: refuse to repair hands that are severely collapsed/inverted across the clip
    for side in SIDES:
        seq = _extract_hand_seq(frames, side)
        bad_share, med_deg = _joint_stats(seq)
        if bad_share > SEVERE_BAD_SHARE and med_deg > SEVERE_MEDIAN_DEG:
            return {"status": "quarantined", "before": before, "after": before, "ops": ops,
                    "reason": (f"severe tracking collapse on {side}: {bad_share:.0%} frames impossible, "
                               f"median max joint {med_deg:.1f}° > {SEVERE_MEDIAN_DEG:.0f}°"),
                    "data": None}

    # 6. Clamp remaining minor/spike joint overshoots (> 115 deg) in-plane, preserving bone lengths
    for side in SIDES:
        seq = _extract_hand_seq(frames, side)
        total_clamped = 0
        new_seq = []
        for P in seq:
            if P is None:
                new_seq.append(None)
            else:
                R, c = _clamp_hand_joints(P, MAX_JOINT_DEG)
                total_clamped += c
                new_seq.append(R)
        if total_clamped:
            stab, _ = _stabilize_bone_lengths(new_seq)
            if stab is None:
                return {"status": "quarantined", "before": before, "after": before, "ops": ops,
                        "reason": f"post-clamp bone stability check failed on {side}", "data": None}
            _write_hand_seq(frames, side, stab)
            ops.append(f"clamp_joints_{side.lower()}({total_clamped}j,max={MAX_JOINT_DEG:.0f}deg)")

    # 7. Final verification with signcheck (strict: must become "ok" with zero regressions)
    after = signcheck.check_pose(repaired, letter=letter)
    if after["verdict"] != "ok":
        return {"status": "quarantined", "before": before, "after": after, "ops": ops,
                "reason": f"post-repair check still {after['verdict']}: {'; '.join(after['reasons'])}", "data": None}

    repaired["repaired"] = {
        "tool": VERSION,
        "before_verdict": before["verdict"],
        "before_reasons": before["reasons"],
        "ops": ops,
    }
    return {"status": "repaired", "before": before, "after": after, "ops": ops, "reason": "ok", "data": repaired}


def repair_library(signs_dir: Path, *, dry_run: bool = False) -> dict:
    poses = Path(signs_dir) / "poses"
    summary = {"repaired": [], "quarantined": [], "kept_warn": [], "skipped": 0}
    for p in sorted(poses.glob("*.json")) if poses.exists() else []:
        sid = p.stem
        if sid.startswith("letter-"):
            summary["skipped"] += 1
            continue
        raw = json.loads(p.read_text(encoding="utf-8"))
        res = repair_pose(raw, letter=False)
        entry = {
            "id": sid,
            "source": raw.get("source", "unknown"),
            "before_verdict": res["before"]["verdict"],
            "before_reasons": res["before"]["reasons"],
            "after_verdict": res["after"]["verdict"],
            "ops": res["ops"],
            "reason": res["reason"],
        }
        if res["status"] == "repaired":
            summary["repaired"].append(entry)
            if not dry_run:
                # Guarantee source metadata was preserved verbatim
                assert res["data"].get("source") == raw.get("source")
                p.write_text(json.dumps(res["data"], ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        elif res["status"] == "quarantined":
            if res["before"]["verdict"] == "broken":
                summary["quarantined"].append(entry)
            else:
                summary["kept_warn"].append(entry)
        else:
            summary["skipped"] += 1
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", type=Path, default=SERVER / "signs")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--json-out", type=Path)
    a = ap.parse_args()
    summary = repair_library(a.library, dry_run=a.dry_run)
    rep_b = sum(1 for e in summary["repaired"] if e["before_verdict"] == "broken")
    rep_w = sum(1 for e in summary["repaired"] if e["before_verdict"] == "warn")
    print(f"Dry-run={a.dry_run}: repaired {len(summary['repaired'])} ({rep_b} broken->ok, {rep_w} warn->ok), "
          f"quarantined {len(summary['quarantined'])} broken, kept_warn {len(summary['kept_warn'])}, skipped {summary['skipped']}")
    if a.json_out:
        a.json_out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
