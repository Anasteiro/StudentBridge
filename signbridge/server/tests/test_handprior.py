"""handprior: off changes nothing; on, only finger points move; palm and position stay exactly as tracked."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import handprior  # noqa: E402

rng = np.random.default_rng(1)
BASE = rng.normal(0, 0.3, (21, 3)) + np.array([0, 1.0, 0]) * np.arange(21)[:, None] / 20


def _frames(n=20, noise=0.0, left=True):
    out = []
    for i in range(n):
        R = BASE + rng.normal(0, noise, (21, 3))
        h = {"Right": [float(v) for v in R.reshape(-1)]}
        if left:
            L = BASE * np.array([-1, 1, 1]) + rng.normal(0, noise, (21, 3)) + np.array([3, 0, 0])
            h["Left"] = [float(v) for v in L.reshape(-1)]
        out.append({"h": h, "a": {"Right": {"t": [0, 0, 0]}}})
    return out


def test_off_is_identity():
    fr = _frames(noise=0.02)
    out, info = handprior.apply(fr, hold=0, symmetry=False)
    for a, b in zip(fr, out):
        assert np.allclose(a["h"]["Right"], b["h"]["Right"], atol=1e-3)
        assert a["a"] == b["a"]


def test_palm_points_kept_and_noise_reduced():
    fr = _frames(noise=0.05, left=False)
    out, _ = handprior.apply(fr, hold=2, symmetry=False)
    def jit(frames):    # frame-to-frame turn of the index fingertip bone
        d = [np.asarray(f["h"]["Right"]).reshape(21, 3) for f in frames]
        d = [(p[8] - p[7]) / np.linalg.norm(p[8] - p[7]) for p in d]
        return np.mean([np.arccos(np.clip(a @ b, -1, 1)) for a, b in zip(d, d[1:])])
    assert jit(out) < jit(fr)
    for a, b in zip(fr, out):
        A, B = (np.asarray(x["h"]["Right"]).reshape(21, 3) for x in (a, b))
        assert np.allclose(A[list(handprior.PALM)], B[list(handprior.PALM)], atol=1e-3)


def test_mirror_image_hands_count_as_symmetric():
    fr = _frames(noise=0.0)
    _, info = handprior.apply(fr, hold=0, symmetry=True, sym_max=0.1)
    assert info["symmetry"] and info["sym_distance"] < 0.01


def test_rigid_bones_and_joint_clamping_eliminate_stretch_and_impossible_bends():
    import signcheck
    # Build a 12-frame flat hand with wild per-frame bone length jitter (50%+) and a 150-deg finger fold
    frames = []
    for i in range(12):
        P = np.zeros((21, 3), float)
        xs = {5: 0.25, 9: 0.0, 13: -0.22, 17: -0.42}
        P[1], P[2], P[3], P[4] = [0.3, 0.25, 0], [0.45, 0.45, 0], [0.55, 0.65, 0], [0.65, 0.85, 0]
        stretch = 0.55 if i % 2 == 0 else 1.55
        for b, x in xs.items():
            P[b] = [x, 1.0, 0]
            P[b + 1] = [x, 1.0 + 0.35 * stretch, 0]
            P[b + 2] = [x, 1.0 + 0.60 * stretch, 0]
            P[b + 3] = [x, 1.0 + 0.80 * stretch, 0]
        # Impossible 155-deg fold back onto middle phalanx on index distal in 6 frames
        if i < 6:
            P[8] = P[7] + np.array([0.0, -0.25, 0.05])
        frames.append({"a": {"Right": {"t": [0.1, -0.2 + 0.02 * i, 0.6], "l": 1.6}},
                       "h": {"Right": P.reshape(-1).tolist()}})
    before = signcheck.check_pose({"fps": 25, "frames": frames})
    assert before["verdict"] == "broken"

    out, info = handprior.apply(frames, hold=2, symmetry=False, rigid=True, clamp_joints=True)
    assert info["rigid"] is True and info["clamp_joints"] is True
    after = signcheck.check_pose({"fps": 25, "frames": out})
    assert after["verdict"] == "ok", f"expected ok after rigid+clamp, got {after}"
    assert after["stats"]["bone_cv_Right"] < 0.01
    assert after["stats"]["bad_hand_Right"] == 0.0
