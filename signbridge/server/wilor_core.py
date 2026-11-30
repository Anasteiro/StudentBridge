"""WiLoR 3D hands: the arithmetic around the network (numpy only, no torch) so it can be unit-tested anywhere.

WiLoR (Potamias et al., CVPR 2025) reconstructs a full 3D hand (the MANO hand model) from one picture. For every
hand it returns 21 joints in real 3D (metres, camera space) - a physically valid hand with fixed bone lengths and
true depth. MediaPipe gives 21 points whose depth is a rough guess. Our character's palm direction and finger
directions are computed from exactly these 21 points, so better points = better hands, with no other change.

Two jobs here:
  * apply_hints: WiLoR's own detector decides "left or right hand" from a small crop and can get it wrong when
    hands cross. Our whole-body model (RTMW) knows which arm each hand belongs to, so its opinion overrides.
  * landmarks: turn WiLoR's metric 3D joints into the landmark convention the rest of the pipeline already uses
    (x, y as a fraction of the picture, z = depth relative to the wrist on the same scale as x, smaller = nearer).
"""
import numpy as np

MAX_HANDS = 2


def _area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def overlap(a, b) -> float:
    """Shared area as a share of the SMALLER box (a keypoint box sits inside a detector box, so plain IoU is low)."""
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    small = min(_area(a), _area(b))
    return (ix * iy) / small if small > 0 else 0.0


def pad_box(b, w, h, by=0.25):
    dx, dy = (b[2] - b[0]) * by, (b[3] - b[1]) * by
    return [max(0.0, b[0] - dx), max(0.0, b[1] - dy), min(float(w), b[2] + dx), min(float(h), b[3] + dy)]


def apply_hints(dets, hints, w, h, min_overlap=0.5, add_score=0.6):
    """dets: [{box:[x1,y1,x2,y2], right:0/1, conf}], hints: [{box, right, score}] (pixels of the same picture).

    Each detection takes the side of the hint it overlaps best (one hint per detection). A confident hint with
    no detection at all becomes a detection itself (the detector missed a hand the whole-body model sees).
    Returns at most MAX_HANDS, each with 'hinted': True/False."""
    dets = [dict(d, hinted=False) for d in dets]
    pairs = sorted(((overlap(d["box"], hn["box"]), i, j) for i, d in enumerate(dets) for j, hn in enumerate(hints)),
                   reverse=True)
    used_d, used_h = set(), set()
    for ov, i, j in pairs:
        if ov < min_overlap or i in used_d or j in used_h:
            continue
        used_d.add(i)
        used_h.add(j)
        dets[i]["right"] = 1 if hints[j]["right"] else 0
        dets[i]["hinted"] = True
    for j, hn in enumerate(hints):
        if j in used_h or hn.get("score", 0) < add_score or _area(hn["box"]) < 16:
            continue
        dets.append({"box": pad_box(hn["box"], w, h), "right": 1 if hn["right"] else 0, "conf": 0.0, "hinted": True})
    dets.sort(key=lambda d: (not d["hinted"], -d.get("conf", 0.0)))
    out = []
    for d in dets:                       # never two results for the same hand
        if all(overlap(d["box"], o["box"]) < 0.8 for o in out):
            out.append(d)
        if len(out) == MAX_HANDS:
            break
    return out


def landmarks(kp3d, cam_t, focal, w, h):
    """21 metric 3D joints (camera space, x right / y down / z away) + camera translation -> 21 [x, y, z]
    landmarks. The hand keeps its exact 3D shape (weak perspective around the wrist): only its position and
    size on the picture come from the projection. Returns None when the numbers are not usable."""
    kp = np.asarray(kp3d, dtype=np.float64).reshape(-1, 3)
    t = np.asarray(cam_t, dtype=np.float64).reshape(3)
    if kp.shape[0] != 21 or not (np.isfinite(kp).all() and np.isfinite(t).all()):
        return None
    zw = kp[0, 2] + t[2]
    if not zw > 1e-6 or not focal > 0:
        return None
    s = focal / zw                                        # pixels per metre at the wrist
    wx = w / 2.0 + (kp[0, 0] + t[0]) * s
    wy = h / 2.0 + (kp[0, 1] + t[1]) * s
    d = kp - kp[0]
    out = np.stack([(wx + d[:, 0] * s) / w, (wy + d[:, 1] * s) / h, d[:, 2] * s / w], axis=1)
    if not np.isfinite(out).all():
        return None
    return [[round(float(v), 5) for v in p] for p in out]


def hand_ok(lm) -> bool:
    """A last sanity check: the hand has a sensible size on the picture (not a dot, not the whole frame)."""
    if not lm:
        return False
    a = np.asarray(lm)
    span = float(np.hypot(a[:, 0].max() - a[:, 0].min(), a[:, 1].max() - a[:, 1].min()))
    return 0.01 < span < 1.2
