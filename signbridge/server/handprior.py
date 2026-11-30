"""Handshape priors from sign linguistics (Phase 3 research idea 3, after SGNify, Forte et al. CVPR 2023 - the idea
only; no SGNify code is used, its licence is research-only).

Two facts about signing that a frame-by-frame hand tracker does not know:

  * Within one sign the handshape is held, or changes between a few held shapes; it does not wobble frame to frame.
    -> `hold`: a running MEDIAN of each finger bone's direction over a short window. A median keeps a real change
       of handshape as a clean step (unlike an average, which would blur it) and removes one- or two-frame
       tracking errors (a finger flicking closed when the other hand passes in front, motion blur).
       Done on the bones' directions in the avatar's space, NOT in the hand's own frame: the tracked palm frame is
       the noisiest part of a hand (it rests on four points), and smoothing the fingers relative to it moved
       them with every wobble of the palm. Closed loop, tuning clips: in the hand's frame -0.9 to -1.4
       degrees WORSE; in the avatar's space 1.2 degrees better (13 of 16 clips). Bone lengths are kept.
  * In a symmetric two-handed sign both hands take the same shape (Battison's symmetry condition).
    -> `symmetry`: if, over the clip, the two hands' shapes are close (mirror-imaged), each frame's shape becomes
       the average of the two. Two noisy views of one shape are better than either.

Only finger articulation changes. Each hand keeps its own position, palm direction and the palm points
(wrist and the four knuckles), so arm targets, palm orientation and contact are untouched.

Input/output: rig frames as stored, f["h"][side] = 21 points (63 numbers), avatar axes.
"""
from __future__ import annotations

import math
import numpy as np

SIDES = ("Right", "Left")
PALM = (0, 5, 9, 13, 17)              # kept exactly as tracked
FINGERS = [i for i in range(21) if i not in PALM]
# finger bones from the palm outward (parent point, child point); children of earlier bones are rebuilt first
BONES = [(0, 1), (1, 2), (2, 3), (3, 4), (5, 6), (6, 7), (7, 8), (9, 10), (10, 11), (11, 12),
         (13, 14), (14, 15), (15, 16), (17, 18), (18, 19), (19, 20)]
TREE_ALL = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
            (0, 9), (9, 10), (10, 11), (11, 12), (0, 13), (13, 14), (14, 15), (15, 16),
            (0, 17), (17, 18), (18, 19), (19, 20)]
FINGER_CHAINS = [
    (0, [1, 2, 3, 4]),
    (0, [5, 6, 7, 8]),
    (0, [9, 10, 11, 12]),
    (0, [13, 14, 15, 16]),
    (0, [17, 18, 19, 20]),
]
# Anatomical bounds (palm-length units) for median bone lengths when rigid=True:
# prevents an occluded/collapsed tracking clip from producing near-zero bones.
BONE_MIN_LEN = 0.08
BONE_MAX_LEN = 1.25
VERSION = "handprior-2"


def _unit(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


def _frame(P):
    """Hand frame (rows s, f, n) + origin + palm length; same recipe as avatar.js handBasis / metrics.palm_basis."""
    f = _unit(P[9] - P[0])
    n = _unit(np.cross(P[5] - P[0], P[17] - P[0]))
    n = _unit(n - f * float(n @ f))
    s = np.cross(f, n)
    size = float(np.linalg.norm(P[9] - P[0]))
    return np.stack([s, f, n]), P[0], max(size, 1e-6)


def _local(P):
    R, o, k = _frame(P)
    return (P - o) @ R.T / k, (R, o, k)


def _world(Lc, frame):
    R, o, k = frame
    return o + (Lc * k) @ R


def _mirror(Lc):
    """A left hand's shape as the matching right hand's (reflection: only the palm-normal component flips)."""
    out = Lc.copy()
    out[:, 2] = -out[:, 2]
    return out


def _hands(frames, side):
    out = []
    for f in frames:
        h = (f.get("h") or {}).get(side)
        out.append(np.asarray(h, float).reshape(21, 3) if h and len(h) == 63 else None)
    return out


def shape_distance(a, b):
    """Mean distance of the finger points (palm lengths) between two hand shapes in their own frames."""
    return float(np.mean(np.linalg.norm(a[FINGERS] - b[FINGERS], axis=1)))


def _enforce_rigid_bones(H: list) -> tuple[list, bool]:
    """Enforce constant per-clip median anatomical bone lengths along the 20-segment hand tree.

    Preserves every bone's tracked 3D unit direction while removing monocular depth stretching
    (a real hand's bones never change length during a sign).
    """
    present = [P for P in H if P is not None]
    if len(present) < 2:
        return H, False
    # Normalize each frame relative to wrist with unit palm length d(0, 9) == 1.0
    normed = []
    for P in H:
        if P is None:
            normed.append(None)
            continue
        Q = P - P[0]
        pl = float(np.linalg.norm(Q[9]))
        if pl < 1e-6:
            normed.append(None)
            continue
        normed.append(Q / pl)
    pres_n = [Q for Q in normed if Q is not None]
    if len(pres_n) < 2:
        return H, False
    med_len = {}
    for a, b in TREE_ALL:
        ls = [float(np.linalg.norm(Q[b] - Q[a])) for Q in pres_n]
        med = float(np.median(ls))
        med_len[(a, b)] = max(BONE_MIN_LEN, min(BONE_MAX_LEN, med))
    rebuilt = []
    for Q in normed:
        if Q is None:
            rebuilt.append(None)
            continue
        R = np.zeros_like(Q)
        for a, b in TREE_ALL:
            u = _unit(Q[b] - Q[a])
            if float(np.linalg.norm(u)) < 1e-6:
                u = np.array([0.0, 1.0, 0.0])
            R[b] = R[a] + u * med_len[(a, b)]
        rebuilt.append(R)
    return rebuilt, True


def _clamp_joints(P: np.ndarray, max_deg: float = 115.0, side: str | None = None) -> np.ndarray:
    """Clamp finger joint bends exceeding max_deg in-plane, propagating rigid rotations down the chain.

    When `side` ("Right" or "Left") is given, also repairs monocular dorsal depth flips on deeply bent
    non-thumb PIP/DIP joints (bending >90 deg toward the back of the hand instead of into the palm).
    """
    R = P.copy()
    max_rad = math.radians(max_deg)
    # In _frame(P), anatomical palmar flexion direction is +n for Right hand, -n for Left hand.
    palm_in = None
    if side in ("Right", "Left"):
        Rf, _o, _k = _frame(R)
        palm_in = Rf[2] if side == "Right" else -Rf[2]
    for root, chain in FINGER_CHAINS:
        pts = [root] + chain
        is_thumb = chain[0] == 1
        start_k = 1 if is_thumb else 0
        for k in range(start_k, len(pts) - 2):
            a, j, c = pts[k], pts[k + 1], pts[k + 2]
            u, v = R[j] - R[a], R[c] - R[j]
            nu, nv = float(np.linalg.norm(u)), float(np.linalg.norm(v))
            if nu < 1e-9 or nv < 1e-9:
                continue
            uh, vh = u / nu, v / nv
            cos_a = max(-1.0, min(1.0, float(np.dot(uh, vh))))
            ang = math.acos(cos_a)

            # Monocular depth-flip fix: on non-thumb PIP/DIP (k >= 1), a >90 deg bend pointing dorsally
            # (away from the palm) is a depth-sign flip of a real palmar curl. Reflect onto the palmar side.
            new_vh = None
            if not is_thumb and k >= 1 and palm_in is not None and cos_a < 0.0:
                pn = float(np.dot(vh, palm_in))
                if pn < -0.15:
                    cand = _unit(vh - 2.0 * pn * palm_in)
                    new_vh = cand
                    cos_a = max(-1.0, min(1.0, float(np.dot(uh, new_vh))))
                    ang = math.acos(cos_a)
                    vh_work = new_vh
                else:
                    vh_work = vh
            else:
                vh_work = vh

            if ang > max_rad:
                perp = vh_work - uh * cos_a
                np_n = float(np.linalg.norm(perp))
                if np_n < 1e-9:
                    palm_n = palm_in if palm_in is not None else np.cross(R[5] - R[0], R[17] - R[0])
                    perp = palm_n - uh * float(np.dot(palm_n, uh))
                    np_n = float(np.linalg.norm(perp))
                    if np_n < 1e-9:
                        perp = np.cross(uh, np.array([0.0, 1.0, 0.0]))
                        np_n = float(np.linalg.norm(perp)) or 1.0
                perp_u = perp / np_n
                if not is_thumb and k >= 1 and palm_in is not None and float(np.dot(perp_u, palm_in)) < -0.15:
                    perp_u = _unit(perp_u - 2.0 * float(np.dot(perp_u, palm_in)) * palm_in)
                new_vh = _unit(uh * math.cos(max_rad) + perp_u * math.sin(max_rad))

            if new_vh is None:
                continue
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
    return R


def apply(frames, hold=2, symmetry=False, sym_max=0.35, sym_min_share=0.5, rigid=False, clamp_joints=False,
          max_joint_deg=115.0):
    """frames -> (new frames, info). hold = frames each side of the running median (0 = off).
    rigid=True enforces constant clip-median anatomical bone lengths (eliminating monocular bones-stretch).
    clamp_joints=True clamps impossible >max_joint_deg finger bends in-plane."""
    n = len(frames)
    loc = {s: [None] * n for s in SIDES}
    fr = {s: [None] * n for s in SIDES}
    for s in SIDES:
        for i, P in enumerate(_hands(frames, s)):
            if P is not None:
                loc[s][i], fr[s][i] = _local(P)
    info = {"version": VERSION, "hold": hold, "symmetry": False, "rigid": bool(rigid), "clamp_joints": bool(clamp_joints)}
    # symmetry: decided once per clip, from the frames that show both hands
    both = [i for i in range(n) if loc["Right"][i] is not None and loc["Left"][i] is not None]
    present = sum(1 for i in range(n) if loc["Right"][i] is not None or loc["Left"][i] is not None)
    if symmetry and both and present:
        d = [shape_distance(loc["Right"][i], _mirror(loc["Left"][i])) for i in both]
        info["sym_distance"] = round(float(np.median(d)), 3)
        info["sym_share"] = round(len(both) / present, 3)
        if np.median(d) <= sym_max and len(both) / present >= sym_min_share:
            info["symmetry"] = True
            for i in both:
                m = 0.5 * (loc["Right"][i] + _mirror(loc["Left"][i]))
                loc["Right"][i] = loc["Right"][i].copy()
                loc["Left"][i] = loc["Left"][i].copy()
                loc["Right"][i][FINGERS] = m[FINGERS]
                loc["Left"][i][FINGERS] = _mirror(m)[FINGERS]
    world = {s: [_world(loc[s][i], fr[s][i]) if loc[s][i] is not None else None for i in range(n)] for s in SIDES}
    # hold: running median of each bone's direction where the hand is seen
    if hold > 0:
        for s in SIDES:
            H = world[s]
            new = list(H)
            for i in range(n):
                if H[i] is None:
                    continue
                win = [H[j] for j in range(i - hold, i + hold + 1) if 0 <= j < n and H[j] is not None]
                if len(win) < 3:
                    continue
                P = H[i].copy()
                for a, b in BONES:
                    D = np.stack([w[b] - w[a] for w in win])
                    D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9)
                    m = np.median(D, axis=0)
                    if np.linalg.norm(m) < 1e-9:
                        continue
                    P[b] = P[a] + _unit(m) * float(np.linalg.norm(H[i][b] - H[i][a]))
                new[i] = P
            world[s] = new
    if rigid:
        for s in SIDES:
            world[s], _ = _enforce_rigid_bones(world[s])
    if clamp_joints:
        for s in SIDES:
            world[s] = [_clamp_joints(P, max_joint_deg, side=s) if P is not None else None for P in world[s]]
    out = []
    for i, f in enumerate(frames):
        g = dict(f)
        if f.get("h"):
            h = dict(f["h"])
            for s in SIDES:
                if world[s][i] is not None:
                    h[s] = [round(float(v), 4) for v in world[s][i].reshape(-1)]
            g["h"] = h
        out.append(g)
    return out, info
