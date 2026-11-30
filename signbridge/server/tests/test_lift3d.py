"""lift3d: a synthetic signer with known 3D arms, seen by an orthographic camera, must be recovered."""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lift3d  # noqa: E402

W, H, S = 640.0, 480.0, 120.0           # picture size, pixels per shoulder width
L1, L2 = 1.0, 0.95


def _arm(t, side):
    """True 3D (avatar axes, shoulder widths) of one arm at time t: elbow and wrist in front of the body."""
    sx = -0.5 if side == "Right" else 0.5
    a = 0.6 + 0.5 * math.sin(t)                     # elbow swing forward
    b = 0.9 + 0.6 * math.cos(1.3 * t)               # forearm raise
    sh = np.array([sx, 0.0, 0.0])
    el = sh + L1 * np.array([0.15 * np.sign(sx), -math.cos(a), math.sin(a)])
    el = sh + L1 * (el - sh) / np.linalg.norm(el - sh)
    fd = np.array([-0.3 * np.sign(sx), math.sin(b - 0.9), math.cos(b - 0.9)])
    wr = el + L2 * fd / np.linalg.norm(fd)
    return sh, el, wr


def _rec(t):
    pose = [[0.5, 0.5, 0.0, 1.0] for _ in range(33)]
    world = [[0.0, 0.0, 0.0] for _ in range(33)]
    for side, idx in lift3d.POSE.items():
        for p, i in zip(_arm(t, side), idx):
            pose[i] = [1 - (p[0] * S + W / 2) / W, 0.4 - p[1] * S / H, 0.0, 1.0]
            world[i] = [p[0] * 0.4, -p[1] * 0.4, -p[2] * 0.4]
    return {"pose": pose, "poseWorld": world, "right": None, "left": None}


def _truth(t, side):
    sh, el, wr = _arm(t, side)
    return el - sh, wr - sh


def test_recovers_known_arms():
    ts = np.linspace(0, 6, 120)
    arms, info = lift3d.lift([_rec(t) for t in ts], W, H, mirrored=True, yaw=False)
    assert info["ok"]
    errs = []
    for t, a in zip(ts, arms):
        for side in ("Right", "Left"):
            e, w = _truth(t, side)
            errs.append(np.linalg.norm(np.array(a[side]["t"]) - w))
            errs.append(np.linalg.norm(np.array(a[side]["e"]) - e))
    assert float(np.median(errs)) < 0.1, float(np.median(errs))


def test_signer_profile_lengths():
    clips = [([_rec(t) for t in np.linspace(k, k + 3, 60)], W, H) for k in range(4)]
    prof = lift3d.signer_lengths(clips)
    assert prof and prof["clips"] == 4
    assert abs(prof["L1"] - L1) < 0.08 and abs(prof["L2"] - L2) < 0.08
    assert lift3d.signer_lengths(clips[:2]) is None        # too few clips: no profile, per-clip guess stays


def test_depth_sign_is_in_front():
    ts = np.linspace(0, 6, 60)
    arms, _ = lift3d.lift([_rec(t) for t in ts], W, H, yaw=False)
    zs = [a["Right"]["t"][2] for a in arms if a.get("Right")]
    assert np.median(zs) > 0                          # hands in front of the body, as in the truth


def test_missing_pose_is_not_invented():
    arms, info = lift3d.lift([{"pose": None, "poseWorld": None}] * 5, W, H)
    assert not info["ok"]


def test_depth_smoothing_leaves_picture_plane_alone():
    ts = np.linspace(0, 6, 80)
    arms, _ = lift3d.lift([_rec(t) for t in ts], W, H, yaw=False)
    before = [list(a["Right"]["t"]) for a in arms]
    noisy = [dict(a, Right=dict(a["Right"], t=[*a["Right"]["t"][:2], a["Right"]["t"][2] + (0.2 if i % 2 else -0.2)]))
             for i, a in enumerate(arms)]
    lift3d.smooth_depth(noisy, 2)
    after = [a["Right"]["t"] for a in noisy]
    assert all(b[:2] == a[:2] for b, a in zip(before, after))          # x, y untouched
    err = np.median([abs(a[2] - b[2]) for a, b in zip(after, before)])
    assert err < 0.1                                                  # the +-0.2 alternation is mostly removed


def test_uses_rtmw_corrected_pose_when_present():
    ts = np.linspace(0, 6, 40)
    good = [_rec(t) for t in ts]
    bad = []
    for r in good:
        wrong = [list(p) for p in r["pose"]]
        for i in (13, 14, 15, 16):
            wrong[i][0] += 0.05                       # raw body points off; the fused ones are right
        bad.append(dict(r, pose=wrong, poseFused=r["pose"]))
    a1, _ = lift3d.lift(good, W, H, yaw=False)
    a2, _ = lift3d.lift(bad, W, H, yaw=False)
    assert a1[5]["Right"]["t"] == a2[5]["Right"]["t"]


def test_without_a_profile_lengths_never_go_below_the_adult_prior():
    ts = np.linspace(0, 6, 60)
    _, info = lift3d.lift([_rec(t) for t in ts], W, H, yaw=False, floor={"L1": 1.2, "L2": 1.2})
    assert info["L_upper"] >= 1.2 and info["L_fore"] >= 1.2
    _, info2 = lift3d.lift([_rec(t) for t in ts], W, H, yaw=False, lengths={"L1": 0.9, "L2": 0.9, "clips": 5},
                           floor={"L1": 1.2, "L2": 1.2})
    assert info2["L_upper"] == 0.9                     # a real signer profile wins over the prior


def _rec_behind(t):
    """A clip where the right elbow swings BEHIND the shoulder for a while (the prior says that is rare), with
    no body-model depth and a correct RTMW3D-style depth (z away from the camera, COCO indices)."""
    pose = [[0.5, 0.5, 0.0, 1.0] for _ in range(33)]
    z3d = [[0.5, 0.5, 0.0, 0.9] for _ in range(17)]
    for side, idx in lift3d.POSE.items():
        sh, el, wr = _arm(t, side)
        if side == "Right":
            el = sh + (el - sh) * np.array([1, 1, -1])      # elbow behind, wrist follows
            wr = el + (wr - _arm(t, side)[1])
        for p, i, c in zip((sh, el, wr), idx, lift3d.Z3D[side]):
            pose[i] = [1 - (p[0] * S + W / 2) / W, 0.4 - p[1] * S / H, 0.0, 1.0]
            z3d[c] = [0.5, 0.5, -p[2] * 0.4, 0.9]            # model z grows away from the camera
    return {"pose": pose, "poseWorld": None, "right": None, "left": None, "z3d": z3d}


def test_rtmw3d_cue_overrides_prior_when_evidence_is_clear():
    ts = np.linspace(0, 6, 120)
    recs = [_rec_behind(t) for t in ts]
    true_e = [(_arm(t, "Right")[1] - _arm(t, "Right")[0]) * np.array([1, 1, -1]) for t in ts]

    def elbow_err(cue):
        arms, info = lift3d.lift(recs, W, H, yaw=False, cue=cue)
        assert info["cue"] == cue
        return float(np.median([np.linalg.norm(np.array(a["Right"]["e"]) - e) for a, e in zip(arms, true_e)])), info
    without, _ = elbow_err("body")              # no body-model depth in these records: prior + continuity only
    with3d, info = elbow_err("rtmw3d")
    assert with3d < 0.1 < without, (with3d, without)
    assert info["sides"]["Right"]["z3d_elbow_front"] < 0.5   # reported: the model saw the elbow behind


def test_rtmw3d_cue_absent_changes_nothing():
    ts = np.linspace(0, 6, 60)
    recs = [_rec(t) for t in ts]
    a, _ = lift3d.lift(recs, W, H, yaw=False, cue="body")
    b, _ = lift3d.lift(recs, W, H, yaw=False, cue="both")   # no z3d in the records: identical result
    assert a == b


def test_fuse3d_helps_when_2d_is_noisy_and_model_depth_is_good():
    rng = np.random.default_rng(3)
    ts = np.linspace(0, 6, 150)
    recs, truth = [], []
    for t in ts:
        r = _rec(t)
        r["poseWorld"] = None
        z3d = [[0.5, 0.5, 0.0, 0.9] for _ in range(17)]
        for side, idx in lift3d.POSE.items():
            pts = _arm(t, side)
            for p, i, c in zip(pts, idx, lift3d.Z3D[side]):
                if i not in (11, 12):             # 2D noise on elbows and wrists: 0.06 shoulder widths
                    r["pose"][i][0] += rng.normal(0, 0.06 * S / W)
                    r["pose"][i][1] += rng.normal(0, 0.06 * S / H)
                z3d[c] = [0.5, 0.5, -p[2] * 0.4 + rng.normal(0, 0.01), 0.9]
        r["z3d"] = z3d
        recs.append(r)
        truth.append(_truth(t, "Right"))

    def zerr(**kw):
        arms, info = lift3d.lift(recs, W, H, yaw=False, lengths={"L1": L1, "L2": L2}, cue="rtmw3d", **kw)
        return float(np.mean([abs(a["Right"]["t"][2] - w[2]) for a, (e, w) in zip(arms, truth)])), info
    plain, _ = zerr()
    fused, info = zerr(fuse3d=True)
    assert info["sides"]["Right"]["z3d_fused_frames"] > 100
    assert 2.0 < info["sides"]["Right"]["z3d_scale"] < 3.0     # 1 / 0.4 model units per shoulder width
    assert fused < 0.8 * plain, (fused, plain)
