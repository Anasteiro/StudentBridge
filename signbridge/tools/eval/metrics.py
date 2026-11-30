"""Phase 2 metrics: turn the raw records of one evaluation run into per-item numbers and a summary.

Three kinds of run (see run.py), three families of metrics, never mixed into one score:

  track  (stage A, real videos, NO ground truth)  - reference-free signals: was each hand found where the body
         model sees a wrist, which hand is which, are bone lengths and joint angles physically possible, how
         much does the motion jitter. These say "this looks wrong"; they cannot say "this is right".
  rig    (stage B, exact)                          - the avatar's actual joints against the targets it was given:
         wrist position, palm direction, every finger bone, delay and loss of amplitude from the easing.
  loop   (stage A with a synthetic truth)          - the avatar is rendered, tracked again, and the result is
         compared with the avatar's own joints. Measures geometry/conversion errors, not real-video robustness.

Every metric is documented in METRICS below (what it measures, unit, what counts as a failure). report.py quotes
these definitions.
"""
import csv
import json
import math
import statistics
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))

SIDES = ("Right", "Left")
CHAIN = [("ThumbMetacarpal", 1, 2), ("ThumbProximal", 2, 3), ("ThumbDistal", 3, 4),
         ("IndexProximal", 5, 6), ("IndexIntermediate", 6, 7), ("IndexDistal", 7, 8),
         ("MiddleProximal", 9, 10), ("MiddleIntermediate", 10, 11), ("MiddleDistal", 11, 12),
         ("RingProximal", 13, 14), ("RingIntermediate", 14, 15), ("RingDistal", 15, 16),
         ("LittleProximal", 17, 18), ("LittleIntermediate", 18, 19), ("LittleDistal", 19, 20)]
SEGMENTS = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20)]
# finger joints as (before, joint, after) landmark triples: MCP, PIP, DIP of the four fingers + thumb MCP, IP
JOINTS = [(0, 5, 6), (5, 6, 7), (6, 7, 8), (0, 9, 10), (9, 10, 11), (10, 11, 12), (0, 13, 14), (13, 14, 15),
          (14, 15, 16), (0, 17, 18), (17, 18, 19), (18, 19, 20), (1, 2, 3), (2, 3, 4)]

METRICS = {
    # ---- stage A, real video, no truth ----
    "pose_found": ("share of frames with a body pose", "0-1", "below 0.9: the signer is not framed or not visible"),
    "hand_recall_R": ("rig-Right hand found, over frames where the body model sees that wrist inside the picture", "0-1", "below 0.8"),
    "hand_recall_L": ("same for rig-Left", "0-1", "below 0.8"),
    "gap_max": ("longest run of frames with a visible wrist but no hand, either side", "frames", "over 6 (0.24 s): a lost hand the 4-frame gap fill cannot bridge"),
    "id_disagree": ("share of hand frames where the assigned side disagrees with the body model's nearest wrist", "0-1", "above 0.05"),
    "id_switch": ("hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better", "count per clip", "any"),
    "wrist_gap_med": ("median distance between the hand model's wrist and the body model's wrist", "shoulder widths", "above 0.25"),
    "wrist_gap_bad": ("share of hand frames where that distance exceeds 0.5 shoulder widths", "0-1", "above 0.05"),
    "bone_cv3d": ("variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length)", "coefficient of variation", "above 0.15: unstable depth or a broken hand"),
    "bone_cv2d": ("same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d)", "coefficient of variation", "context only"),
    "joint_bad": ("share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees", "0-1", "above 0.05"),
    "palm_flip": ("palm direction turning over 90 degrees between two consecutive frames (1/25 s)", "count per clip", "any: almost always an error"),
    "jit_h_raw": ("mean frame-to-frame acceleration of the 21 hand points, as tracked", "palm lengths per frame^2", "compare runs"),
    "jit_h_smooth": ("same after the server smoothing (datasets.refine_frames) = what is stored", "palm lengths per frame^2", "compare runs"),
    "jit_a_raw": ("mean frame-to-frame acceleration of the wrist targets, as tracked", "shoulder widths per frame^2", "compare runs"),
    "jit_a_smooth": ("same after smoothing", "shoulder widths per frame^2", "compare runs"),
    "z_floor": ("share of wrist targets stuck at the -0.4 depth floor", "0-1", "above 0.1: depth is being clipped"),
    "out_of_frame": ("share of hand frames with a landmark outside the picture", "0-1", "context: framing"),
    "palm_px": ("median palm length in pixels (wrist to middle knuckle)", "px", "below 20: too few pixels for finger detail"),
    "overlap": ("share of frames where the two hands' boxes overlap, or a hand overlaps the face", "0-1", "context: occlusion"),
    "recall_overlap": ("hand recall in those overlap frames", "0-1", "compare with hand recall"),
    "ms_frame": ("tracking time per frame on this machine", "ms", "context"),
    "kept_frames": ("frames kept after the feeder's trimming (= stored clip length)", "frames", "context"),
    # ---- stage B, exact ----
    "wrist_err": ("avatar wrist vs the wrist target while signing (arm not hanging), production easing", "avatar shoulder widths", "above 0.15"),
    "wrist_err_p95": ("95th percentile of the same", "avatar shoulder widths", "above 0.3"),
    "wrist_err_geo": ("the same with easing switched off: the error left by limits, reach and body collisions alone", "avatar shoulder widths", "above 0.1"),
    "rest_err_geo": ("hanging (resting) arms only: avatar wrist vs target with easing off", "avatar shoulder widths", "context: the resting hand is placed by the body rules, not the target"),
    "lag_ms": ("delay of the avatar wrist behind its target (best-matching shift)", "ms", "above 80"),
    "amp_ratio": ("path length of the avatar wrist / path length of its target", "ratio", "below 0.85: movement is being shrunk"),
    "palm_n_err": ("angle between the avatar's palm normal and the target's", "degrees", "above 20"),
    "palm_f_err": ("angle between the avatar's hand direction (wrist to middle knuckle) and the target's", "degrees", "above 20"),
    "finger_err": ("mean angle between each avatar finger bone and its target segment, production easing", "degrees", "above 15"),
    "finger_err_geo": ("the same with easing off: finger limits and solver alone", "degrees", "above 10"),
    "thumb_err_geo": ("the same, thumb bones only", "degrees", "above 15"),
    "clamp_reach": ("share of frames whose wrist target lies beyond the avatar's reach (99.5 %)", "0-1", "context"),
    "clamp_close": ("share of frames whose wrist target lies inside 25 % of reach", "0-1", "context"),
    "geo_bad": ("share of frames where, with easing off, the wrist misses its target by over 0.1 shoulder widths", "0-1", "above 0.1"),
    # ---- loop, synthetic truth ----
    "loop_recall_R": ("rig-Right hand found in the rendered frames", "0-1", "below 0.9"),
    "loop_recall_L": ("rig-Left hand found", "0-1", "below 0.9"),
    "loop_swap": ("share of frames where the reconstructed hand is nearer the OTHER true hand", "0-1", "any"),
    "loop_t_xy": ("wrist target error in the picture plane (x, y), reconstructed vs true", "shoulder widths", "above 0.15"),
    "loop_t_z": ("wrist target error in depth", "shoulder widths", "above 0.3"),
    "loop_t_reach": ("wrist error after both are divided by arm length (what the avatar's IK actually uses)", "fraction of arm length", "above 0.1"),
    "loop_t_z_bias": ("mean signed depth error (+ = reconstructed hand too far forward)", "shoulder widths", "far from 0: systematic bias"),
    "loop_e_reach": ("elbow error after both are divided by arm length", "fraction of arm length", "above 0.1"),
    "loop_e_z": ("elbow depth error, divided by arm length", "fraction of arm length", "above 0.15"),
    "loop_palm_n": ("palm normal angle error, reconstructed vs true", "degrees", "above 25"),
    "loop_finger": ("mean finger bone direction error, reconstructed vs true", "degrees", "above 20"),
}


# ------------------------------------------------------------------------------------------------ helpers
def _nan(x):
    return x is None or (isinstance(x, float) and math.isnan(x))


def rnd(x, n=4):
    return None if _nan(x) else round(float(x), n)


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v, axis=-1, keepdims=True)
    return v / np.maximum(n, 1e-12)


def angle(a, b):
    a, b = unit(a), unit(b)
    return np.degrees(np.arccos(np.clip(np.sum(a * b, axis=-1), -1, 1)))


def palm_basis(p0, p5, p9, p17):
    """Same recipe as avatar.js handBasis: f = wrist->middle knuckle, n = (index x little) normal, made orthogonal."""
    f = unit(np.asarray(p9) - p0)
    n = np.cross(np.asarray(p5) - p0, np.asarray(p17) - p0)
    n = unit(n)
    n = unit(n - f * np.sum(n * f, axis=-1, keepdims=True))
    return f, n


def pts21(h):
    return np.asarray(h, float).reshape(21, 3)


def jitter(seq):
    """mean |second difference| over a list of equal-length vectors (None = missing, skipped)."""
    acc = []
    for a, b, c in zip(seq, seq[1:], seq[2:]):
        if a is None or b is None or c is None:
            continue
        a, b, c = (np.asarray(x, float) for x in (a, b, c))
        acc.append(np.mean(np.abs(a - 2 * b + c)))
    return float(np.mean(acc)) if acc else None


def pct(v, q):
    v = [x for x in v if not _nan(x)]
    return float(np.percentile(v, q)) if v else None


def mean(v):
    v = [x for x in v if not _nan(x)]
    return float(np.mean(v)) if v else None


# ------------------------------------------------------------------------------------------------ stage A
def track_item(rec: dict) -> dict:
    import datasets
    raws, frames, flags = rec["raws"], rec["frames"], rec["flags"]
    W, H = rec.get("width") or 1, rec.get("height") or 1
    n = len(raws)
    out = {"frames": n, "tracker": rec.get("tracker"), "width": W, "height": H}
    if not n:
        return out
    pose_ok = [r["pose"] is not None for r in raws]
    out["pose_found"] = sum(pose_ok) / n

    def vis_in(p):
        return p is not None and p[3] > 0.5 and 0 <= p[0] <= 1 and 0 <= p[1] <= 1

    # rig Right <- pose 15 (as assignHands), rig Left <- pose 16; coordinates are of the mirrored picture
    POSE_W = {"Right": 15, "Left": 16}
    recall, gaps, wgap, idd, hand_frames = {}, [], [], [], 0
    sizes, oof, bones3, bones2, joint_bad, palm_flip = [], 0, [], [], 0, 0
    overlap, ov_found, ov_expect = 0, 0, 0
    prev_n = {}
    for side in SIDES:
        key = side.lower()
        exp = got = 0
        run = 0
        for r in raws:
            pw = r["pose"][POSE_W[side]] if r["pose"] else None
            seen = r[key] is not None
            if vis_in(pw):
                exp += 1
                got += seen
                run = 0 if seen else run + 1
                gaps.append(run)
        recall[side] = got / exp if exp else None
    out["hand_recall_R"], out["hand_recall_L"] = recall["Right"], recall["Left"]
    out["gap_max"] = max(gaps) if gaps else 0

    switches = 0
    prev = None
    for r in raws:
        pose = r["pose"]
        sw = None
        if pose:
            sw = math.hypot((pose[11][0] - pose[12][0]) * W, (pose[11][1] - pose[12][1]) * H) or None
        hands_now = {}
        for side in SIDES:
            lm = r[side.lower()]
            if lm is None:
                continue
            hand_frames += 1
            P = np.asarray(lm, float)
            hands_now[side] = P
            px = P[:, :2] * [W, H]
            palm = np.linalg.norm(px[9] - px[0])
            sizes.append(palm)
            if (P[:, 0] < 0).any() or (P[:, 0] > 1).any() or (P[:, 1] < 0).any() or (P[:, 1] > 1).any():
                oof += 1
            if pose and sw:
                mine, other = pose[POSE_W[side]], pose[POSE_W["Left" if side == "Right" else "Right"]]
                d_mine = math.hypot((P[0, 0] - mine[0]) * W, (P[0, 1] - mine[1]) * H)
                d_other = math.hypot((P[0, 0] - other[0]) * W, (P[0, 1] - other[1]) * H)
                wgap.append(d_mine / sw)
                idd.append(1 if d_other < d_mine else 0)
            # 3D in pixel-like units: MediaPipe z is on the scale of x (picture width)
            P3 = np.c_[P[:, 0] * W, P[:, 1] * H, P[:, 2] * W]
            pl3 = np.linalg.norm(P3[9] - P3[0]) or 1e-6
            pl2 = np.linalg.norm(P3[9, :2] - P3[0, :2]) or 1e-6
            bones3.append([np.linalg.norm(P3[b] - P3[a]) / pl3 for a, b in SEGMENTS])
            bones2.append([np.linalg.norm(P3[b, :2] - P3[a, :2]) / pl2 for a, b in SEGMENTS])
            f, nrm = palm_basis(P3[0], P3[5], P3[9], P3[17])
            joint_bad += 1 if implausible_joints(P3) else 0
            if side in prev_n and prev_n[side] is not None:
                if float(angle(prev_n[side], nrm)) > 90:
                    palm_flip += 1
            prev_n[side] = nrm
        for side in SIDES:
            if side not in hands_now:
                prev_n[side] = None
        # overlap: the two hands' boxes, or a hand on the face (nose..ears box)
        boxes = [(P[:, 0].min(), P[:, 1].min(), P[:, 0].max(), P[:, 1].max()) for P in hands_now.values()]
        ov = False
        if len(boxes) == 2:
            a, b = boxes
            ov = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
        if pose and not ov:
            fx = [pose[i][0] for i in range(0, 11)]
            fy = [pose[i][1] for i in range(0, 11)]
            fb = (min(fx), min(fy), max(fx), max(fy))
            for bx in boxes:
                if bx[0] < fb[2] and fb[0] < bx[2] and bx[1] < fb[3] and fb[1] < bx[3]:
                    ov = True
        # an overlap also counts when a hand vanished while the two wrists are close (one hand hides the other)
        if pose and len(hands_now) < 2 and vis_in(pose[15]) and vis_in(pose[16]) and sw:
            if math.hypot((pose[15][0] - pose[16][0]) * W, (pose[15][1] - pose[16][1]) * H) < 0.6 * sw:
                ov = True
        if ov:
            overlap += 1
            ov_expect += 2
            ov_found += len(hands_now)
        # identity switch: both hands now and before, crossed matching fits much better
        if prev and len(hands_now) == 2 and len(prev) == 2:
            same = np.linalg.norm(hands_now["Right"][0, :2] - prev["Right"][0, :2]) + np.linalg.norm(hands_now["Left"][0, :2] - prev["Left"][0, :2])
            cross = np.linalg.norm(hands_now["Right"][0, :2] - prev["Left"][0, :2]) + np.linalg.norm(hands_now["Left"][0, :2] - prev["Right"][0, :2])
            if cross < 0.5 * same and same > 0.05:
                switches += 1
        prev = hands_now
    out["id_switch"] = switches
    out["id_disagree"] = mean(idd)
    out["wrist_gap_med"] = pct(wgap, 50)
    out["wrist_gap_bad"] = mean([1 if g > 0.5 else 0 for g in wgap])
    if len(bones3) >= 3:
        B3, B2 = np.asarray(bones3), np.asarray(bones2)
        out["bone_cv3d"] = float(np.mean(B3.std(0) / np.maximum(B3.mean(0), 1e-6)))
        out["bone_cv2d"] = float(np.mean(B2.std(0) / np.maximum(B2.mean(0), 1e-6)))
    out["joint_bad"] = joint_bad / hand_frames if hand_frames else None
    out["palm_flip"] = palm_flip
    out["out_of_frame"] = oof / hand_frames if hand_frames else None
    out["palm_px"] = pct(sizes, 50)
    out["overlap"] = overlap / n
    out["recall_overlap"] = ov_found / ov_expect if ov_expect else None
    out["ms_frame"] = pct([r["ms"]["total"] for r in raws], 50)

    # representation: raw rig frames vs what the feeder would store (trim + refine_frames)
    def series(frs, key, side):
        s = []
        for f in frs:
            v = (f.get(key) or {}).get(side)
            if key == "a":
                v = v.get("t") if v else None
            s.append(v if v and (key != "h" or len(v) == 63) else None)
        return s
    kept = trim_like_feeder(frames, flags)
    stored = datasets.refine_frames(datasets.trim_idle(kept)) if len(kept) >= 3 else kept
    out["kept_frames"] = len(stored)
    jh_r, jh_s, ja_r, ja_s, zf = [], [], [], [], []
    for side in SIDES:
        jh_r.append(jitter(series(kept, "h", side)))
        jh_s.append(jitter(series(stored, "h", side)))
        ja_r.append(jitter(series(kept, "a", side)))
        ja_s.append(jitter(series(stored, "a", side)))
        zf += [1 if abs(t[2] + 0.4) < 1e-6 else 0 for t in series(kept, "a", side) if t]
    out["jit_h_raw"], out["jit_h_smooth"] = mean(jh_r), mean(jh_s)
    out["jit_a_raw"], out["jit_a_smooth"] = mean(ja_r), mean(ja_s)
    out["z_floor"] = mean(zf)
    return {k: (rnd(v) if isinstance(v, float) else v) for k, v in out.items()}


def implausible_joints(P3) -> bool:
    """A finger joint folded past 120 degrees, or bent the OPPOSITE way to the hand's other bent finger joints
    by more than 30 degrees (hyperextension). Bending direction is read about the knuckle line (index to little
    knuckle), so it needs no knowledge of which hand this is; with fewer than 3 clearly bent joints only the
    120-degree rule applies. A proxy: it flags impossible shapes, it cannot confirm a shape is right."""
    lat = unit(P3[5] - P3[17])
    signs, bad = [], False
    for a, j, c in JOINTS:
        u, v = P3[j] - P3[a], P3[c] - P3[j]
        ang = float(angle(u, v))
        if ang > 120:
            bad = True
        if a in (1, 2):           # thumb: only the fold rule
            continue
        s = float(np.dot(np.cross(u, v), lat))
        signs.append((ang, 1 if s > 0 else -1))
    bent = [s for ang, s in signs if ang > 15]
    if len(bent) >= 3:
        major = 1 if sum(bent) >= 0 else -1
        if any(ang > 30 and s != major for ang, s in signs):
            bad = True
    return bad


def trim_like_feeder(frames, flags):
    """feeder.js trim(): cut the still parts at the start and end (no hands), keeping 3 frames of margin."""
    if not any(flags):
        return []
    a0 = flags.index(True)
    b0 = len(flags) - 1 - flags[::-1].index(True)
    return frames[max(0, a0 - 3): min(len(frames), b0 + 4)]


# ------------------------------------------------------------------------------------------------ stage B
def target_at(clip, t):
    """The frame the avatar is driven by at clip time t: the same linear blend as avatar.js blendFrames."""
    fr = clip["frames"]
    fps = clip.get("fps") or 25
    x = t * fps
    i = int(math.floor(x))
    if i < 0 or i >= len(fr):
        return None
    A, B = fr[i], fr[i + 1] if i + 1 < len(fr) else None
    w = x - i
    out = {"a": {}, "h": {}}
    for side, a in (A.get("a") or {}).items():
        b = (B.get("a") or {}).get(side) if B else None
        if a and a.get("t"):
            tt = np.asarray(a["t"], float)
            if b and b.get("t") and w > 0:
                tt = tt + (np.asarray(b["t"], float) - tt) * w
            out["a"][side] = {"t": tt, "l": a.get("l")}
    for side, h in (A.get("h") or {}).items():
        g = (B.get("h") or {}).get(side) if B else None
        if h and len(h) == 63:
            hh = np.asarray(h, float)
            if g and len(g) == 63 and w > 0:
                hh = hh + (np.asarray(g, float) - hh) * w
            out["h"][side] = pts21(hh)
    return out


def rig_run(clip, run, geom):
    """Errors of one playback (production or instant) against the clip targets."""
    per = {"wrist": [], "rest": [], "palm_n": [], "palm_f": [], "finger": [], "thumb": [], "reach_far": [], "reach_near": [], "bad": []}
    traj = {s: ([], []) for s in SIDES}   # target wrist, avatar wrist
    for st in run["steps"]:
        t = st.get("t")
        if t is None or t < 0:
            continue
        tg = target_at(clip, t)
        if not tg:
            continue
        for side in SIDES:
            g = geom.get(side)
            s = st.get(side)
            if not g or not s:
                continue
            sw, R = g["sw"], g["L1"] + g["L2"]
            a = tg["a"].get(side)
            if a is not None:
                l = s.get("reach") or 1.6
                want = np.asarray(s["S"]) + a["t"] * R / l
                got = np.asarray(s["W"])
                e = float(np.linalg.norm(got - want) / sw)
                if a["t"][1] < -1.3:            # a hanging arm (avatar.js "hang" rule): resting, not signing
                    per["rest"].append(e)
                    continue
                per["wrist"].append(e)
                per["bad"].append(1 if e > 0.1 else 0)
                d = float(np.linalg.norm(a["t"] * R / l)) / R
                per["reach_far"].append(1 if d > 0.995 else 0)
                per["reach_near"].append(1 if d < 0.25 else 0)
                traj[side][0].append(want)
                traj[side][1].append(got)
            h = tg["h"].get(side)
            if h is not None and s.get("palm") and all(k in s["palm"] for k in ("0", "5", "9", "17")):
                fT, nT = palm_basis(h[0], h[5], h[9], h[17])
                pp = s["palm"]
                fA, nA = palm_basis(np.asarray(pp["0"]), np.asarray(pp["5"]), np.asarray(pp["9"]), np.asarray(pp["17"]))
                per["palm_f"].append(float(angle(fT, fA)))
                per["palm_n"].append(float(angle(nT, nA)))
                errs, terrs = [], []
                for bone, i, j in CHAIN:
                    d = s["dirs"].get(bone)
                    seg = h[j] - h[i]
                    if d is None or np.linalg.norm(seg) < 1e-6:
                        continue
                    e = float(angle(seg, d))
                    (terrs if bone.startswith("Thumb") else errs).append(e)
                if errs:
                    per["finger"].append(float(np.mean(errs)))
                if terrs:
                    per["thumb"].append(float(np.mean(terrs)))
    return per, traj


def lag_and_amp(traj, hz=60, settle=15):
    """Delay and amplitude after the first `settle` steps (0.25 s), so the arrival from rest is not counted."""
    lags, amps = [], []
    for side, (want, got) in traj.items():
        if len(want) < 20 + settle:
            continue
        A, B = np.asarray(want)[settle:], np.asarray(got)[settle:]
        path = np.sum(np.linalg.norm(np.diff(A, axis=0), axis=1))
        if path < 0.05:          # the hand hardly moves: no delay to measure
            continue
        best, bk = None, 0
        for k in range(0, min(31, len(A) - 10)):
            d = np.mean(np.linalg.norm(B[k:] - A[: len(A) - k], axis=1))
            if best is None or d < best:
                best, bk = d, k
        lags.append(bk * 1000 / hz)
        amps.append(float(np.sum(np.linalg.norm(np.diff(B, axis=0), axis=1)) / path))
    return mean(lags), mean(amps)


def rig_item(rec: dict, clip: dict) -> dict:
    out = {"frames": len(clip.get("frames") or [])}
    prod, inst = rec["prod"], rec["instant"]
    geom = prod["geometry"]
    p, traj = rig_run(clip, prod, geom)
    g, _ = rig_run(clip, inst, geom)
    out["wrist_err"] = mean(p["wrist"])
    out["wrist_err_p95"] = pct(p["wrist"], 95)
    out["wrist_err_geo"] = mean(g["wrist"])
    out["rest_err_geo"] = mean(g["rest"])
    out["geo_bad"] = mean(g["bad"])
    out["lag_ms"], out["amp_ratio"] = lag_and_amp(traj)
    out["palm_n_err"] = mean(p["palm_n"])
    out["palm_f_err"] = mean(p["palm_f"])
    out["palm_n_err_geo"] = mean(g["palm_n"])
    out["finger_err"] = mean(p["finger"])
    out["finger_err_geo"] = mean(g["finger"])
    out["thumb_err_geo"] = mean(g["thumb"])
    out["clamp_reach"] = mean(g["reach_far"])
    out["clamp_close"] = mean(g["reach_near"])
    return {k: (rnd(v) if isinstance(v, float) else v) for k, v in out.items()}


# ------------------------------------------------------------------------------------------------ loop
def loop_item(rec: dict) -> dict:
    """Reconstructed rig frames vs the rendered avatar's own joints, frame by frame."""
    truth, frames = rec["truth"], rec["frames"]
    geom = rec["geometry"]
    out = {"frames": len(frames)}
    found = {s: [] for s in SIDES}
    swap, txy, tz, treach, pn, fe, ee, ez, tzb = [], [], [], [], [], [], [], [], []
    for tr, fr in zip(truth, frames):
        gt_t = {}
        for side in SIDES:
            s, g = tr.get(side), geom.get(side)
            if not s or not g:
                continue
            gt_t[side] = (np.asarray(s["W"]) - np.asarray(s["S"])) / g["sw"]
        for side in SIDES:
            g, s = geom.get(side), tr.get(side)
            if not g or not s or side not in gt_t:
                continue
            a = (fr.get("a") or {}).get(side)
            h = (fr.get("h") or {}).get(side)
            found[side].append(1 if h else 0)
            if a and a.get("t"):
                t = np.asarray(a["t"], float)
                other = "Left" if side == "Right" else "Right"
                if other in gt_t:
                    swap.append(1 if np.linalg.norm(t[:2] - gt_t[other][:2]) < np.linalg.norm(t[:2] - gt_t[side][:2]) else 0)
                txy.append(float(np.linalg.norm(t[:2] - gt_t[side][:2])))
                tz.append(abs(float(t[2] - gt_t[side][2])))
                tzb.append(float(t[2] - gt_t[side][2]))
                l_true = (g["L1"] + g["L2"]) / g["sw"]
                l_rec = a.get("l") or 1.6
                treach.append(float(np.linalg.norm(t / l_rec - gt_t[side] / l_true)))
                if a.get("e") and s.get("E"):
                    e_true = (np.asarray(s["E"]) - np.asarray(s["S"])) / g["sw"]
                    e_rec = np.asarray(a["e"], float)
                    ee.append(float(np.linalg.norm(e_rec / l_rec - e_true / l_true)))
                    ez.append(abs(float(e_rec[2] / l_rec - e_true[2] / l_true)))
            if h and len(h) == 63:
                P = pts21(h)
                pp = s["palm"]
                if all(k in pp for k in ("0", "5", "9", "17")):
                    _, nT = palm_basis(np.asarray(pp["0"]), np.asarray(pp["5"]), np.asarray(pp["9"]), np.asarray(pp["17"]))
                    _, nR = palm_basis(P[0], P[5], P[9], P[17])
                    pn.append(float(angle(nT, nR)))
                errs = []
                for bone, i, j in CHAIN:
                    d = s["dirs"].get(bone)
                    seg = P[j] - P[i]
                    if d is not None and np.linalg.norm(seg) > 1e-6:
                        errs.append(float(angle(seg, d)))
                if errs:
                    fe.append(float(np.mean(errs)))
    out["loop_recall_R"] = mean(found["Right"])
    out["loop_recall_L"] = mean(found["Left"])
    out["loop_swap"] = mean(swap)
    out["loop_t_xy"] = mean(txy)
    out["loop_t_z"] = mean(tz)
    out["loop_t_reach"] = mean(treach)
    out["loop_e_reach"] = mean(ee)
    out["loop_e_z"] = mean(ez)
    out["loop_t_z_bias"] = mean(tzb)
    out["loop_palm_n"] = mean(pn)
    out["loop_finger"] = mean(fe)
    return {k: (rnd(v) if isinstance(v, float) else v) for k, v in out.items()}


# ------------------------------------------------------------------------------------------------ run level
def summarise(run_dir) -> dict:
    run_dir = Path(run_dir)
    job = json.loads((run_dir / "job.json").read_text(encoding="utf-8"))
    from serve import safe_name
    rows, failed = [], []
    for it in job["items"]:
        p = run_dir / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        row = {"id": it["id"], **{k: v for k, v in it.items() if k not in ("id", "path", "clip")}}
        if not rec.get("ok"):
            failed.append({"id": it["id"], "error": rec.get("error", "")[:300]})
            continue
        try:
            if job["kind"] == "track":
                row.update(track_item(rec))
            elif job["kind"] == "rig":
                clip = json.loads(Path(it["clip"]).read_text(encoding="utf-8"))
                row.update(rig_item(rec, clip))
            else:
                row.update(loop_item(rec))
        except Exception as e:  # a metric bug must not hide the other items
            failed.append({"id": it["id"], "error": f"metrics: {e!r}"})
            continue
        rows.append(row)
    out_dir = run_dir / "metrics"
    out_dir.mkdir(exist_ok=True)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(out_dir / "items.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    summary = {"kind": job["kind"], "items": len(job["items"]), "measured": len(rows), "failed": failed,
               "metrics": {}}
    for k in keys:
        vals = [r.get(k) for r in rows if isinstance(r.get(k), (int, float)) and not isinstance(r.get(k), bool) and not _nan(r.get(k))]
        if k in METRICS and vals:
            summary["metrics"][k] = {"n": len(vals), "mean": rnd(statistics.fmean(vals)), "median": rnd(statistics.median(vals)),
                                     "p90": rnd(float(np.percentile(vals, 90))), "min": rnd(min(vals)), "max": rnd(max(vals))}
    (out_dir / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# {run_dir.name} ({job['kind']})", "", f"{len(rows)} of {len(job['items'])} items measured, {len(failed)} failed.", "",
             "| metric | n | median | mean | p90 | unit | meaning |", "|---|---|---|---|---|---|---|"]
    for k, s in summary["metrics"].items():
        what, u, _ = METRICS[k]
        lines.append(f"| {k} | {s['n']} | {s['median']} | {s['mean']} | {s['p90']} | {u} | {what} |")
    (out_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return summary


if __name__ == "__main__":
    summarise(sys.argv[1])
