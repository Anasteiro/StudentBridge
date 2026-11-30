"""SMPL-X motion -> the character's own motion format, by POSITION instead of by joint angle.

Copying joint angles from one body to another (what the first importer did) only works when both bodies have
the same proportions. The dataset's body is a slim unclothed model; our characters have other arm lengths,
shoulder widths, clothes. Same angles, different body -> a hand that touched the chin now floats beside it,
or ends up inside the shirt, and fingers that follow another hand's rest shape.

What a sign really consists of is WHERE the hands are relative to the body, which way the palms face, and
what the fingers do. So here the dataset's skeleton is posed (forward kinematics) and those things are read
off it, in the same format the video tracker produces:

    a[side] = { t: wrist relative to the shoulder, e: elbow relative to the shoulder (both in shoulder widths),
                l: arm length in shoulder widths }
    h[side] = 21 hand points (wrist, 4 per finger), relative to the wrist, in units of the palm length

The character then reaches those places with its own arms (inverse kinematics) and points its own fingers
along the same directions - whatever its proportions are. One playback path for every source of signs.

Axes everywhere: X to the signer's left, Y up, Z out of the chest (towards the viewer). Angles are measured
relative to the chest, so a signer who leans in their chair does not make the character lean.
"""
import numpy as np

import datasets

# ---- a generic adult skeleton, T-pose, metres. Only proportions matter: everything is divided by the shoulder width.
PARENT = {3: 0, 6: 3, 9: 6, 12: 9, 15: 12, 13: 9, 14: 9, 16: 13, 17: 14, 18: 16, 19: 17, 20: 18, 21: 19}
OFFSET = {3: (0, 0.11, 0), 6: (0, 0.13, 0), 9: (0, 0.05, 0), 12: (0, 0.21, 0), 15: (0, 0.09, 0),
          13: (0.07, 0.11, 0), 16: (0.12, 0.03, 0), 18: (0.26, 0, 0), 20: (0.25, 0, 0),
          14: (-0.07, 0.11, 0), 17: (-0.12, 0.03, 0), 19: (-0.26, 0, 0), 21: (-0.25, 0, 0)}
ARM = {"Left": (13, 16, 18, 20), "Right": (14, 17, 19, 21)}     # collar, shoulder, elbow, wrist
SHOULDER_WIDTH = 2 * (0.07 + 0.12)
ARM_LENGTH = (0.26 + 0.25) / SHOULDER_WIDTH

# ---- a generic RIGHT hand lying flat (the MANO hand model's rest pose): fingers along -X, palm down (-Y),
# thumb towards +Z. Knuckle positions relative to the wrist, then per finger: direction and three bone lengths.
# MANO's finger order is index, middle, little, ring, thumb.
KNUCKLE = np.array([[-0.0885, -0.0050, 0.0207], [-0.0947, -0.0060, -0.0035], [-0.0688, -0.0099, -0.0432],
                    [-0.0820, -0.0031, -0.0271], [-0.0240, -0.0157, 0.0258]])
FINGER_DIR = np.array([[-0.998, 0.0, 0.06], [-1.0, 0.0, 0.0], [-0.97, 0.0, -0.24], [-0.995, 0.0, -0.10], [-0.62, -0.22, 0.75]])
FINGER_DIR = FINGER_DIR / np.linalg.norm(FINGER_DIR, axis=1, keepdims=True)
FINGER_LEN = np.array([[0.033, 0.022, 0.022], [0.036, 0.025, 0.024], [0.022, 0.017, 0.020], [0.032, 0.024, 0.023], [0.030, 0.030, 0.027]])
# where each MANO finger goes in the 21-point layout (wrist, thumb 1-4, index 5-8, middle 9-12, ring 13-16, little 17-20)
POINT_BASE = [5, 9, 17, 13, 1]
MIRROR = np.array([-1.0, 1.0, 1.0])

# MANO's average relaxed hand: finger angles in the files are stored relative to it (see smplx_import.py).
HANDS_MEAN_RIGHT = np.array([
    [0.11167871, -0.04289218, 0.41644183], [0.10881133, 0.06598568, 0.75622],
    [-0.09639297, 0.09091566, 0.18845929], [-0.11809504, -0.05094385, 0.5295845],
    [-0.14369841, -0.0552417, 0.7048571], [-0.01918292, 0.09233685, 0.3379135],
    [-0.45703298, 0.19628395, 0.6254575], [-0.21465237, 0.06599829, 0.50689423],
    [-0.36972436, 0.06034463, 0.07949023], [-0.1418697, 0.08585263, 0.63552827],
    [-0.3033416, 0.05788098, 0.6313892], [-0.17612089, 0.13209307, 0.37335458],
    [0.8509643, -0.27692273, 0.09154807], [-0.49983943, -0.02655647, -0.05288088],
    [0.5355592, -0.04596104, 0.27735803],
])
HANDS_MEAN = {"Right": HANDS_MEAN_RIGHT, "Left": HANDS_MEAN_RIGHT * np.array([1.0, -1.0, -1.0])}
COLS = {"body": (3, 66), "Left": (66, 111), "Right": (111, 156)}


def rotmats(aa: np.ndarray) -> np.ndarray:
    """(..., 3) axis-angle -> (..., 3, 3) rotation matrices."""
    aa = np.asarray(aa, dtype=np.float64)
    th = np.linalg.norm(aa, axis=-1, keepdims=True)
    k = aa / np.maximum(th, 1e-12)
    x, y, z = k[..., 0], k[..., 1], k[..., 2]
    zero = np.zeros_like(x)
    K = np.stack([np.stack([zero, -z, y], -1), np.stack([z, zero, -x], -1), np.stack([-y, x, zero], -1)], -2)
    th = th[..., None]
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


def body_fk(smplx: np.ndarray):
    """Pose the skeleton. Returns (R, P): per joint, rotation matrices (T, 3, 3) and positions (T, 3), in the
    pelvis frame (the dataset's global turn is a camera matter and is left out)."""
    T = len(smplx)
    a, b = COLS["body"]
    rot = rotmats(smplx[:, a:b].reshape(T, 21, 3))            # joint j is row j - 1
    R = {0: np.broadcast_to(np.eye(3), (T, 3, 3)).copy()}
    P = {0: np.zeros((T, 3))}
    for j in sorted(PARENT, key=lambda j: (len(_path(j)), j)):
        p = PARENT[j]
        P[j] = P[p] + R[p] @ np.array(OFFSET[j], dtype=np.float64)
        R[j] = R[p] @ rot[:, j - 1]
    return R, P


def _path(j):
    out = []
    while j in PARENT:
        j = PARENT[j]
        out.append(j)
    return out


def hand_points(Rw: np.ndarray, pose: np.ndarray, side: str) -> np.ndarray:
    """Rw: wrist rotation (T, 3, 3). pose: (T, 15, 3) finger angles INCLUDING the mean. -> (T, 21, 3) points,
    wrist at the origin, in the same frame as Rw."""
    T = len(pose)
    m = MIRROR if side == "Left" else np.ones(3)
    rot = rotmats(pose)
    pts = np.zeros((T, 21, 3))
    for f in range(5):
        d = FINGER_DIR[f] * m
        R = Rw
        p = (Rw @ (KNUCKLE[f] * m))
        for k in range(3):
            pts[:, POINT_BASE[f] + k] = p
            R = R @ rot[:, f * 3 + k]
            p = p + R @ (d * FINGER_LEN[f, k])
        pts[:, POINT_BASE[f] + 3] = p
    return pts


def _smooth(x: np.ndarray, win: int = 5) -> np.ndarray:
    """Light smoothing along time that keeps the ends (moving average on an edge-padded copy)."""
    if len(x) < win:
        return x
    k = np.ones(win) / win
    pad = win // 2
    xp = np.pad(x, [(pad, pad)] + [(0, 0)] * (x.ndim - 1), mode="edge")
    return np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), 0, xp)


def active_sides(P: dict, a: int, b: int, whole_rest: dict) -> list:
    """Which arms take part in the sign between frames a and b. An arm that stays down in the lap, hardly
    moving, belongs to the signer's sitting posture: on the character that arm simply hangs at rest."""
    out = []
    for side, (_, _, _, wr) in ARM.items():
        w = P[wr][a:b]
        rise = float(w[:, 1].max() - whole_rest[side])
        travel = float(np.linalg.norm(np.diff(w, axis=0), axis=1).sum()) if len(w) > 1 else 0.0
        if rise >= 0.10 or travel >= 0.30:
            out.append(side)
    return out or ["Right"]


def frames(smplx: np.ndarray, a: int = 0, b: int = None):
    """(T, 182) SMPL-X -> (frames, idle) for the span [a, b): position-based frames and the sides that rest."""
    smplx = np.asarray(smplx, dtype=np.float64)
    b = len(smplx) if b is None else b
    R, P = body_fk(smplx)
    chest_inv = np.transpose(R[9], (0, 2, 1))                       # everything is expressed relative to the chest
    rest_h = {s: float(np.concatenate([P[ARM[s][3]][:3, 1], P[ARM[s][3]][-3:, 1]]).mean()) for s in ARM}
    sides = active_sides(P, a, b, rest_h)
    per_side = {}
    for side in sides:
        _, sh, el, wr = ARM[side]
        t = np.einsum("tij,tj->ti", chest_inv, P[wr] - P[sh]) / SHOULDER_WIDTH
        e = np.einsum("tij,tj->ti", chest_inv, P[el] - P[sh]) / SHOULDER_WIDTH
        ca, cb = COLS[side]
        pose = smplx[:, ca:cb].reshape(len(smplx), 15, 3) + HANDS_MEAN[side]
        pts = hand_points(chest_inv @ R[wr], pose, side)
        palm = np.linalg.norm(pts[:, 9], axis=1, keepdims=True)[:, None]
        pts = pts / np.maximum(palm, 1e-6)
        per_side[side] = (_smooth(t)[a:b], _smooth(e)[a:b], _smooth(pts, 3)[a:b])
    # the head: only its MOVEMENT (nods, turns), softened - not the signer's sitting posture
    head = None
    if 12 in R and 15 in R:
        rel = _smooth(smplx[:, 3 + 11 * 3: 3 + 12 * 3] + smplx[:, 3 + 14 * 3: 3 + 15 * 3], 7)
        head = ((rel - np.median(rel, axis=0)) * 0.6)[a:b]
    out = []
    for i in range(b - a):
        fr = {"a": {}, "h": {}}
        for side, (t, e, pts) in per_side.items():
            tz = max(-0.4, float(t[i, 2]))
            fr["a"][side] = {"t": [round(float(t[i, 0]), 4), round(float(t[i, 1]), 4), round(tz, 4)],
                             "e": [round(float(v), 4) for v in e[i]], "l": round(ARM_LENGTH, 4)}
            fr["h"][side] = [round(float(v), 4) for v in pts[i].reshape(-1)]
        if head is not None:
            v = np.clip(head[i], -0.35, 0.35)
            ang = float(np.linalg.norm(v))
            q = [0.0, 0.0, 0.0, 1.0] if ang < 1e-6 else [*(v / ang * np.sin(ang / 2)), float(np.cos(ang / 2))]
            fr["q"] = {"neck": [round(float(x), 5) for x in q]}
        out.append(fr)
    if len(out) >= 3:
        heads = [f.get("q") for f in out]
        out = datasets.refine_frames(out)            # fills short gaps, removes one-frame glitches, smooths
        for f, q in zip(out, heads):
            if q:
                f["q"] = q
            for k in ("b", "e"):                      # nothing to say about the torso or the face: leave them out
                if not f.get(k):
                    f.pop(k, None)
    return out, [s for s in ARM if s not in sides]
