"""3D arm reconstruction for video-tracked signs (Phase 3).

The problem it solves (measured in Phase 2): the old path took wrist and elbow x/y from the 2D picture and their
depth from MediaPipe's body model, damped by 0.6. Tracked depth followed the true depth with a correlation of
0.13, and every video-tracked sign played with its hands too close to the body.

The method here is geometric, not learned (Taylor 2000, "Reconstruction of articulated objects from point
correspondences in a single uncalibrated image"):

  * 2D positions are the reliable part of any tracker. Keep them.
  * An arm bone has a fixed length. If a bone of length L appears d long in the picture, its end lies
    dz = sqrt(L^2 - d^2) nearer to or further from the camera than its start. That is the depth, up to a sign.
  * The sign (towards or away from the camera) is chosen for the whole clip at once (Viterbi): a prior from real
    signing (in Dicta-Sign's SMPL-X fits, the elbow is in front of the shoulder in 99.6 % of frames and the
    wrist in front of the elbow in 100 %), the body model's own depth guess, and continuity (no jumps).
  * Bone lengths are per signer and per clip: the longest the bone ever looks in the picture (a lower bound)
    and the body model's 3D bone length, both in shoulder widths, the larger kept, the two arms averaged.
  * The shoulder line gives the signer's turn (yaw): it looks shorter when the body turns. Arms are expressed
    in the chest's own frame, like the SMPL-X path, so a turned signer does not inflate every target.

What stays uncertain and is reported, not hidden: when a bone points almost straight at the camera, d is
small and dz depends mostly on the length estimate; when it lies flat, the sign of dz does not matter. Each
side gets a per-frame depth uncertainty (in shoulder widths) and the clip gets a summary.

Pure numpy; no models, no downloads. Input: the raw per-frame records the evaluation tools and the feeder's
source layer keep (normalised image landmarks of the mirrored picture the trackers see).
"""
from __future__ import annotations

import math

import numpy as np

SIDES = ("Right", "Left")
# rig side -> MediaPipe pose indices (shoulder, elbow, wrist): the person's real right arm in the mirrored picture
POSE = {"Right": (11, 13, 15), "Left": (12, 14, 16)}
# depth sign priors from real signing (Dicta-Sign SMPL-X fits in the library, 55,407 frames)
P_ELBOW_FRONT = 0.99
P_WRIST_FRONT_OF_ELBOW = 0.995
VIS = 0.5
SIGMA_2D = 0.03                 # typical 2D keypoint noise, in shoulder widths (used for the uncertainty only)
LEN_RANGE = (0.45, 1.6)
# Typical adult bone lengths in shoulder widths, for a signer with no profile (one clip rarely shows a bone flat to
# the camera, so its own estimate is a lower bound that runs short - the forearm most). Median of the six CERTH
# signer profiles measured with RTMW-x on the PC (upper 0.82-1.00, forearm 0.82-0.98).
PRIOR_LENGTHS = {"L1": 0.86, "L2": 0.85}         # plausible bone length / shoulder width; outside means a tracking problem
VERSION = "lift3d-1"
# Optional second depth cue (Phase 3 research idea 1): RTMW3D-x, a whole-body model that also predicts each point's
# depth (OpenMMLab RTMPose3D, Apache-2.0). The browser stores it per frame as raw["z3d"] = 17 COCO body points
# [x, y, z, score] (x/y normalised, z in the model's own units, roughly metres). Only the SIGN of a bone's depth
# change is used, as one more vote in the Viterbi below; the magnitude still comes from the bone length.
# COCO body indices of (shoulder, elbow, wrist) for each rig side: rig Right is the person's left arm (as POSE).
Z3D = {"Right": (5, 7, 9), "Left": (6, 8, 10)}
Z3D_TOWARD = -1.0   # model z grows away from the camera (closed loop: right sign in 84 % elbow / 67 % wrist frames)
# Option R, 60 closed-loop signs on the PC: the sign vote changed nothing (the lift is already 98.6 / 99.2 %
# right) and fuse3d made depth WORSE (wrist 0.284 -> 0.388 shoulder widths). Both stay off; kept for future data.
Z3D_TAU = 0.03      # depth difference (model units) at which the cue is ~73 % sure of its sign; fixed a priori
Z3D_MIN_SCORE = 0.3
# Fusing the model's depth MAGNITUDE too (fuse3d): the geometric depth sqrt(L^2 - d^2) is very sensitive to 2D error
# when a bone lies almost flat to the camera, and those frames carry most of the remaining depth error (closed loop,
# the half of frames with the larger own uncertainty hold 76 % of it). The model's depth is converted to
# shoulder widths per clip (from the frames where the geometry is sure) and averaged with the geometric depth,
# each weighted by its uncertainty. Z3D_SD = RTMPose3D's published ~57 mm joint error over a ~0.38 m shoulder width.
Z3D_SD = 0.15
CUES = ("body", "rtmw3d", "both")


def _pose(r):
    """The body points the production path uses: RTMW-x-corrected (poseFused) when RTMW ran, else MediaPipe's."""
    return r.get("poseFused") or r.get("pose")


def _xy(p, W, H, mirrored):
    """normalised landmark -> picture plane in pixels, x = avatar's left, y = up (as avatar.js armTargets)."""
    return np.array([((1 - p[0]) if mirrored else p[0]) * W, -p[1] * H], float)


def _vis(p):
    return p is not None and (len(p) < 4 or p[3] >= VIS)


def _toward(Wd, i):
    """MediaPipe world z: smaller = nearer the camera. Returned as 'towards the camera' = +."""
    return -float(Wd[i][2])


def _clip_geometry(recs, W, H, mirrored):
    """Per clip: frontal shoulder width in pixels, and bone lengths in shoulder widths."""
    sw2d, l1_2d, l2_2d, l1_w, l2_w = [], {s: [] for s in SIDES}, {s: [] for s in SIDES}, [], []
    for r in recs:
        P, Wd = _pose(r), r.get("poseWorld")
        if not P or not _vis(P[11]) or not _vis(P[12]):
            continue
        a, b = _xy(P[11], W, H, mirrored), _xy(P[12], W, H, mirrored)
        sw2d.append(np.linalg.norm(a - b))
        for s in SIDES:
            sh, el, wr = POSE[s]
            if _vis(P[el]):
                l1_2d[s].append(np.linalg.norm(_xy(P[el], W, H, mirrored) - _xy(P[sh], W, H, mirrored)))
                w2 = _wrist2d(r, s, W, H, mirrored)
                if w2 is not None:
                    l2_2d[s].append(np.linalg.norm(w2 - _xy(P[el], W, H, mirrored)))
        if Wd:
            sww = np.linalg.norm(np.subtract(Wd[11], Wd[12]))
            if sww > 1e-6:
                for s in SIDES:
                    sh, el, wr = POSE[s]
                    l1_w.append(np.linalg.norm(np.subtract(Wd[sh], Wd[el])) / sww)
                    l2_w.append(np.linalg.norm(np.subtract(Wd[el], Wd[wr])) / sww)
    if len(sw2d) < 2:
        return None
    sw = float(np.percentile(sw2d, 90))          # the most frontal moments of this clip
    if sw < 1e-3:
        return None

    def est(v2d, vw, fallback):
        a = max((float(np.percentile(v, 95)) / sw for v in v2d.values() if len(v) >= 3), default=0.0)
        b = float(np.median(vw)) if vw else 0.0
        L = max(a, b) or fallback
        return float(np.clip(L, *LEN_RANGE)), {"from_picture": round(a, 3), "from_body_model": round(b, 3)}
    L1, s1 = est(l1_2d, l1_w, 0.95)
    L2, s2 = est(l2_2d, l2_w, 0.85)
    return {"sw_px": sw, "L1": L1, "L2": L2, "evidence": {"upper": s1, "fore": s2}, "frames_used": len(sw2d)}


def _wrist2d(r, side, W, H, mirrored):
    hand = r.get(side.lower())
    if hand:                                          # the hand model's wrist is the precise one
        return _xy(hand[0], W, H, mirrored)
    P = _pose(r)
    sh, el, wr = POSE[side]
    if P and _vis(P[wr]):
        return _xy(P[wr], W, H, mirrored)
    return None


def _yaw(r, g, W, H, mirrored):
    """Turn of the shoulder line (radians, + = the rig-Left shoulder nearer the camera) and its frame axes."""
    P, Wd = _pose(r), r.get("poseWorld")
    v = (_xy(P[12], W, H, mirrored) - _xy(P[11], W, H, mirrored)) / g["sw_px"]
    c = min(1.0, float(np.linalg.norm(v)))
    dz = math.sqrt(max(0.0, 1.0 - c * c))
    if c > 0.97:                                      # inside the noise of a frontal pose: no turn
        dz = 0.0
    sign = 1.0
    if Wd:
        sign = 1.0 if _toward(Wd, 12) >= _toward(Wd, 11) else -1.0
    return math.atan2(sign * dz, max(c, 1e-6))


def _cue3d(r, side):
    """RTMW3D's depth change shoulder->elbow and elbow->wrist, 'towards the camera' = +, or (None, None)."""
    z = r.get("z3d")
    if not z or len(z) < 11:
        return None, None
    sh, el, wr = Z3D[side]
    ok = lambda i: z[i] is not None and len(z[i]) >= 4 and z[i][3] >= Z3D_MIN_SCORE
    ce = Z3D_TOWARD * (z[el][2] - z[sh][2]) if ok(sh) and ok(el) else None
    cw = Z3D_TOWARD * (z[wr][2] - z[el][2]) if ok(el) and ok(wr) else None
    return ce, cw


def _sign_cost(s, dz):
    """-log P(sign s | the 3D model says dz): a logistic in dz with scale Z3D_TAU."""
    x = -s * dz / Z3D_TAU
    return math.log1p(math.exp(x)) if x < 30 else x


def _candidates(d1, L1, d2, L2):
    """The four depth hypotheses (elbow sign, wrist sign) for one arm: (dz_elbow, dz_wrist_rel)."""
    z1 = math.sqrt(max(0.0, L1 * L1 - d1 * d1))
    z2 = math.sqrt(max(0.0, L2 * L2 - d2 * d2))
    return [(s1 * z1, s2 * z2, s1, s2) for s1 in (1, -1) for s2 in (1, -1)], z1, z2


def signer_lengths(clips, mirrored=True):
    """Bone lengths of ONE signer from several clips [(recs, width, height), ...]: a person's proportions do not
    change between signs, and one short clip rarely shows each bone flat to the camera. Pooling the picture
    lengths of all clips gives a much better lower bound than any single clip."""
    up, fo, upw, fow, n = [], [], [], [], 0
    for recs, W, H in clips:
        g = _clip_geometry(recs, float(W), float(H), mirrored)
        if not g:
            continue
        n += 1
        up.append(g["evidence"]["upper"]["from_picture"])
        fo.append(g["evidence"]["fore"]["from_picture"])
        upw.append(g["evidence"]["upper"]["from_body_model"])
        fow.append(g["evidence"]["fore"]["from_body_model"])
    if n < 3:
        return None
    # picture: a lower bound, pooled (p90 of clips); body model: a direct but often short 3D estimate. Larger wins.
    L1 = float(np.clip(max(np.percentile(up, 90), np.median(upw)), *LEN_RANGE))
    L2 = float(np.clip(max(np.percentile(fo, 90), np.median(fow)), *LEN_RANGE))
    return {"L1": L1, "L2": L2, "clips": n}


def smooth_depth(arms, half=2):
    """Depth-only smoothing, weighted by each frame's own depth uncertainty (sz) and a Gaussian in time.
    Picture-plane x/y are left exactly as tracked: they are measured, depth is inferred and noisier
    (sqrt(L^2 - d^2) amplifies 2D noise when a bone lies nearly flat). half = frames each side; 0 = off."""
    if half <= 0:
        return arms
    n = len(arms)
    for side in SIDES:
        idx = [i for i in range(n) if arms[i].get(side)]
        if not idx:
            continue
        for key in ("t", "e"):
            z = {i: arms[i][side][key][2] for i in idx if key in arms[i][side]}
            w = {i: 1.0 / max(arms[i][side].get("sz", 0.1), 0.03) ** 2 for i in z}
            new = {}
            for i in z:
                num = den = 0.0
                for j in range(i - half, i + half + 1):
                    if j in z:
                        g = math.exp(-0.5 * ((j - i) / max(half / 1.5, 0.5)) ** 2) * w[j]
                        num += g * z[j]
                        den += g
                new[i] = num / den
            for i, v in new.items():
                arms[i][side][key][2] = round(float(v), 4)
    return arms


def _z3d_scale(cand, obs, best, L1, L2):
    """Shoulder widths per model depth unit for one arm of one clip: median ratio of geometric to model depth
    change, over the frames where the geometry is sure of the magnitude (bone well out of the picture plane)."""
    ratios = []
    for i, st in enumerate(best):
        if st is None or obs[i] is None or len(obs[i]) < 7:
            continue
        E3, W3, z1, z2 = cand[i][st]
        for zg, zm, L in ((z1, obs[i][5], L1), (z2, obs[i][6], L2)):
            if zg is not None and zm is not None and zg > 0.5 * L and abs(zm) > 0.02:
                ratios.append(zg / abs(zm))
    return float(np.median(ratios)) if len(ratios) >= 10 else None


def _fuse(zg, sdg, zm, sdm):
    w1, w2 = 1.0 / max(sdg, 0.02) ** 2, 1.0 / sdm ** 2
    return (w1 * zg + w2 * zm) / (w1 + w2), (w1 + w2) ** -0.5


def lift(recs, width, height, mirrored=True, yaw=True, lengths=None, scale="clip", floor=None, cue="body", fuse3d=False):
    """recs: per-frame raw records (pose, poseWorld, right, left). Returns (arms, info):
    arms[i][side] = {"t": [x,y,z], "e": [x,y,z], "l": L, "sz": depth uncertainty} in shoulder widths, chest frame;
    info = per-clip geometry and diagnostics."""
    W, H = float(width), float(height)
    g = _clip_geometry(recs, W, H, mirrored)
    n = len(recs)
    arms = [dict() for _ in range(n)]
    if not g:
        return arms, {"ok": False, "reason": "shoulders not seen in enough frames", "version": VERSION}
    if floor and not lengths:                         # no profile: never shorter than a typical adult
        g["evidence"]["floor"] = dict(floor)
        g["L1"], g["L2"] = max(g["L1"], floor["L1"]), max(g["L2"], floor["L2"])
    if lengths:                                       # a signer profile (signer_lengths) beats one clip's guess
        g["L1"], g["L2"] = lengths["L1"], lengths["L2"]
        g["evidence"]["profile"] = {k: round(v, 3) if isinstance(v, float) else v for k, v in lengths.items()}
    L1, L2, swp = g["L1"], g["L2"], g["sw_px"]
    yaws = np.zeros(n)
    for i, r in enumerate(recs):
        P = _pose(r)
        if P and _vis(P[11]) and _vis(P[12]) and yaw:
            yaws[i] = _yaw(r, g, W, H, mirrored)
    # the body does not spin in 1/25 s: a short median removes single-frame shoulder errors
    if n >= 3:
        yaws = np.array([float(np.median(yaws[max(0, i - 2): i + 3])) for i in range(n)])
    swc = swp
    if cue not in CUES:
        raise ValueError(f"cue must be one of {CUES}")
    info = {"ok": True, "version": VERSION, "scale": scale, "cue": cue, "fuse3d": fuse3d, "sw_px": round(swp, 2), "L_upper": round(L1, 3), "L_fore": round(L2, 3),
            "evidence": g["evidence"], "yaw_deg_median": round(float(np.degrees(np.median(np.abs(yaws)))), 1),
            "sides": {}, "yaw": [round(float(y), 4) for y in yaws]}
    for side in SIDES:
        sh, el, wr = POSE[side]
        obs = []                                     # per frame: None or (S2, E2, W2, cue_e, cue_w, d1, d2)
        for i, r in enumerate(recs):
            P, Wd = _pose(r), r.get("poseWorld")
            if not P or not _vis(P[sh]):
                obs.append(None)
                continue
            W2 = _wrist2d(r, side, W, H, mirrored)
            if W2 is None:
                obs.append(None)
                continue
            swp = swc
            if scale == "frame":                         # this frame's own shoulder width (what the old path did)
                f = float(np.linalg.norm(_xy(P[11], W, H, mirrored) - _xy(P[12], W, H, mirrored)))
                if f > 0.5 * swc:
                    swp = f
            S2 = _xy(P[sh], W, H, mirrored) / swp
            E2 = _xy(P[el], W, H, mirrored) / swp if _vis(P[el]) else None
            W2 = W2 / swp
            cue_e = cue_w = None
            if Wd and cue in ("body", "both"):
                sww = np.linalg.norm(np.subtract(Wd[11], Wd[12])) or 1e-6
                cue_e = (_toward(Wd, el) - _toward(Wd, sh)) / sww
                cue_w = (_toward(Wd, wr) - _toward(Wd, el)) / sww
            c3e, c3w = _cue3d(r, side) if cue in ("rtmw3d", "both") else (None, None)
            obs.append((S2, E2, W2, cue_e, cue_w, c3e, c3w))
        # Viterbi over (elbow sign, wrist sign)
        states = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        prior = {(1, 1): -math.log(P_ELBOW_FRONT * P_WRIST_FRONT_OF_ELBOW),
                 (1, -1): -math.log(P_ELBOW_FRONT * (1 - P_WRIST_FRONT_OF_ELBOW)),
                 (-1, 1): -math.log((1 - P_ELBOW_FRONT) * P_WRIST_FRONT_OF_ELBOW),
                 (-1, -1): -math.log((1 - P_ELBOW_FRONT) * (1 - P_WRIST_FRONT_OF_ELBOW))}
        cand = []                                    # per frame: dict state -> (E3 rel S, W3 rel S, z1, z2) or None
        for o in obs:
            if o is None:
                cand.append(None)
                continue
            S2, E2, W2, ce, cw = o[:5]
            if E2 is None:
                # no elbow: lift the whole arm as one segment of the typical bent length (less certain)
                d = float(np.linalg.norm(W2 - S2))
                reach = 0.85 * (L1 + L2)
                z = math.sqrt(max(0.0, reach * reach - d * d))
                Wrel = np.array([*(W2 - S2), z])
                cand.append({st: (None, Wrel, None, z) for st in states})
                continue
            d1 = float(np.linalg.norm(E2 - S2))
            d2 = float(np.linalg.norm(W2 - E2))
            hyps, z1, z2 = _candidates(d1, L1, d2, L2)
            c = {}
            for dz1, dz2, s1, s2 in hyps:
                E3 = np.array([*(E2 - S2), dz1])
                W3 = np.array([*(W2 - S2), dz1 + dz2])
                c[(s1, s2)] = (E3, W3, z1, z2)
            cand.append(c)
        best = _viterbi(cand, obs, states, prior)
        k3 = _z3d_scale(cand, obs, best, L1, L2) if fuse3d else None
        zsd, amb, used, fused = [], 0, 0, 0
        for i, st in enumerate(best):
            if st is None:
                continue
            E3, W3, z1, z2 = cand[i][st]
            used += 1
            sd_fused = None
            if k3 and E3 is not None and len(obs[i]) > 6 and obs[i][5] is not None and obs[i][6] is not None:
                dz1, sd1 = _fuse(E3[2], _depth_sd(z1, L1), k3 * obs[i][5], Z3D_SD)
                dz2, sd2 = _fuse(W3[2] - E3[2], _depth_sd(z2, L2), k3 * obs[i][6], Z3D_SD)
                E3 = np.array([E3[0], E3[1], dz1])
                W3 = np.array([W3[0], W3[1], dz1 + dz2])
                sd_fused = math.hypot(sd1, sd2)
                fused += 1
            R = _rot_y(-yaws[i])                     # into the chest frame
            t = R @ W3
            out = {"t": [round(float(v), 4) for v in t], "l": round(L1 + L2, 4)}
            if E3 is not None:
                out["e"] = [round(float(v), 4) for v in (R @ E3)]
            # depth uncertainty: 2D noise and a 10 % bone-length error propagated through dz = sqrt(L^2 - d^2)
            sd = _depth_sd(z1, L1) if z1 is not None else 0.0
            sd = math.hypot(sd, _depth_sd(z2, L2) if z2 is not None else 0.25 * (L1 + L2))
            if sd_fused is not None:
                sd = min(sd, sd_fused)
            out["sz"] = round(min(sd, L1 + L2), 3)
            zsd.append(out["sz"])
            # a large dz whose sign the evidence barely decided
            if z1 is not None and z1 > 0.3 and st[0] == -1:
                amb += 1
            arms[i][side] = out
        info["sides"][side] = {"frames": used, "depth_sd_median": round(float(np.median(zsd)), 3) if zsd else None,
                               "elbow_behind_frames": amb}
        n3 = [o[5] for o in obs if o is not None and len(o) > 5 and o[5] is not None]
        if n3:   # what the 3D model says, for the report (the prior says the elbow is in front ~99 % of the time)
            info["sides"][side]["z3d_frames"] = len(n3)
            info["sides"][side]["z3d_elbow_front"] = round(sum(1 for v in n3 if v > 0) / len(n3), 3)
        if fuse3d:
            info["sides"][side]["z3d_scale"] = round(k3, 3) if k3 else None
            info["sides"][side]["z3d_fused_frames"] = fused
    return arms, info


def _depth_sd(z, L):
    if z is None:
        return 0.0
    zz = max(z, 0.05)
    d = math.sqrt(max(0.0, L * L - z * z))
    return math.hypot(d / zz * SIGMA_2D, L / zz * 0.1 * L)


def _rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def _viterbi(cand, obs, states, prior, w_cue=1.5, w_move=4.0, w_3d=1.0):
    """Choose one (elbow sign, wrist sign) per frame for the whole clip: prior + body-model cue(s) + continuity.
    The RTMW3D vote counts only where the sign matters: weighted by how far the bone leaves the picture plane."""
    n = len(cand)
    best = [None] * n
    # process each contiguous run of observed frames separately
    i = 0
    while i < n:
        if cand[i] is None:
            i += 1
            continue
        j = i
        while j < n and cand[j] is not None:
            j += 1
        cost = [{} for _ in range(i, j)]
        back = [{} for _ in range(i, j)]
        for k in range(i, j):
            o = obs[k]
            ce, cw = o[3], o[4]
            for st in states:
                E3, W3, z1, z2 = cand[k][st]
                u = prior[st]
                if E3 is not None and ce is not None and z1 is not None:
                    u += w_cue * abs(E3[2] - ce) / max(0.2, z1 + 0.2)
                if E3 is not None and cw is not None and z2 is not None:
                    u += w_cue * abs((W3[2] - E3[2]) - cw) / max(0.2, z2 + 0.2)
                if len(o) > 5 and E3 is not None:
                    if o[5] is not None and z1 is not None:
                        u += w_3d * min(1.0, z1 / 0.3) * _sign_cost(st[0], o[5])
                    if o[6] is not None and z2 is not None:
                        u += w_3d * min(1.0, z2 / 0.3) * _sign_cost(st[1], o[6])
                if k == i:
                    cost[0][st] = u
                    continue
                prev = cand[k - 1]
                bc, bs = None, None
                for ps in states:
                    PE, PW = prev[ps][0], prev[ps][1]
                    mv = float(np.linalg.norm(W3 - PW)) + (float(np.linalg.norm(E3 - PE)) if E3 is not None and PE is not None else 0.0)
                    c = cost[k - i - 1][ps] + w_move * mv
                    if bc is None or c < bc:
                        bc, bs = c, ps
                cost[k - i][st] = bc + u
                back[k - i][st] = bs
        st = min(cost[-1], key=cost[-1].get)
        for k in range(j - 1, i - 1, -1):
            best[k] = st
            if k > i:
                st = back[k - i][st]
        i = j
    return best


def rotate_hand(h, yaw):
    """21 hand points (avatar world directions) into the chest frame, the same turn as the arms."""
    if not h or len(h) != 63 or abs(yaw) < 1e-6:
        return h
    P = np.asarray(h, float).reshape(21, 3) @ _rot_y(-yaw).T
    return [round(float(v), 4) for v in P.reshape(-1)]


def apply(frames, recs, width, height, mirrored=True, yaw=True, lengths=None, depth_smooth=0, scale="clip", floor=None,
          cue="body", fuse3d=False):
    """Replace the arm targets of rig frames (as solveRig made them) with the 3D lift. Hands keep their shape;
    with yaw on they are turned into the chest frame too. Frames without a lift keep what they had."""
    arms, info = lift(recs, width, height, mirrored, yaw, lengths, scale, floor, cue, fuse3d)
    smooth_depth(arms, depth_smooth)
    info["depth_smooth"] = depth_smooth
    out = []
    yaws = info.get("yaw") or [0.0] * len(frames)
    for f, a, y in zip(frames, arms, yaws):
        g = dict(f)
        if a:
            g["a"] = {**(f.get("a") or {}), **a}
        if yaw and f.get("h"):
            g["h"] = {s: rotate_hand(v, y) for s, v in f["h"].items()}
        out.append(g)
    return out, info
