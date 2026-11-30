"""Optional eye tracking (src/eye_gaze.py): features, calibration, honest grading and the gaze + head fusion rules.
No camera: synthetic faces and synthetic gaze."""
import math
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import eye_gaze as E  # noqa: E402

SCREEN = (1920, 1080)


def face(iris_u=0.0, iris_v=0.0, open_=0.3):
    """478 landmarks: two eyes 0.1 wide, irises shifted by iris_u/iris_v eye widths."""
    pts = [SimpleNamespace(x=0.5, y=0.5, z=0.0) for _ in range(478)]
    for e, cx in ((E.EYE_A, 0.4), (E.EYE_B, 0.6)):
        inner_left = e is E.EYE_A
        pts[e["outer"]] = SimpleNamespace(x=cx - 0.05 if inner_left else cx + 0.05, y=0.45, z=0)
        pts[e["inner"]] = SimpleNamespace(x=cx + 0.05 if inner_left else cx - 0.05, y=0.45, z=0)
        pts[e["top"]] = SimpleNamespace(x=cx, y=0.45 - open_ * 0.05, z=0)
        pts[e["bottom"]] = SimpleNamespace(x=cx, y=0.45 + open_ * 0.05, z=0)
        sign = 1 if inner_left else -1   # eye axis runs outer → inner
        pts[e["iris"]] = SimpleNamespace(x=cx + sign * iris_u * 0.1, y=0.45 + sign * iris_v * 0.1, z=0)
    return pts


def test_extract_features_confidence_and_blink():
    o = E.extract(face(0.1, 0.0), np.eye(4))
    assert o.features is not None and o.confidence == 1.0
    assert o.features[2] == pytest.approx(0.1, abs=1e-6)
    assert E.extract(face(open_=0.05), np.eye(4)).features is None, "closed eyes never steer the pointer"
    assert E.extract(face(), np.eye(4), blink_scores=(0.9, 0.1)).confidence == 0.0
    assert E.extract(None).confidence == 0.0
    assert E.extract(face(0.48), np.eye(4)).confidence < 0.6


def test_head_pose_from_matrix():
    a = math.radians(20)
    m = np.eye(4); m[:3, :3] = [[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]
    yaw, pitch, roll, *_ = E.head_pose(m)
    assert yaw == pytest.approx(20, abs=0.01) and abs(pitch) < 1e-6 and abs(roll) < 1e-6


def synth_features(tx, ty, rng, noise=0.01):
    """A person looking at normalised (tx, ty): mostly head + some eye, plus jitter; posture features ~ constant."""
    yaw, pitch = (tx - 0.5) * 30, (ty - 0.5) * 18
    u, v = (tx - 0.5) * 0.18, (ty - 0.5) * 0.08
    f = np.array([yaw, pitch, u, v, 0.0, 0.0, 0.0, -40.0])
    return f + rng.normal(0, noise, 8) * np.array([30, 18, 0.2, 0.1, 2, 0.5, 0.5, 1])


def run_calibration(rng, noise=0.01, lose_dot=None):
    cal = E.Calibration()
    t = 0.0
    while not cal.done:
        tx, ty = cal.target
        visible = cal.index != lose_dot
        f = synth_features(tx, ty, rng, noise) if visible else None
        cal.feed(E.Observation(f, 1.0 if visible else 0.0), t)
        t += 1 / 30
    return cal, t


def test_calibration_is_short_and_fits_with_honest_error():
    rng = np.random.default_rng(1)
    cal, seconds = run_calibration(rng)
    assert seconds < 16, "9 dots in about 15 s"
    m = cal.fit(SCREEN)
    label, px = E.grade(m.cv_error, SCREEN)
    assert px < 60 and label in ("Πολύ καλή", "Καλή")
    gx, gy = m.predict(synth_features(0.25, 0.75, rng, 0.0))
    assert abs(gx - 0.25 * 1920) < 120 and abs(gy - 0.75 * 1080) < 120
    m2 = E.GazeModel.from_dict(m.to_dict())
    assert m2.predict(synth_features(0.5, 0.5, rng, 0)) == pytest.approx(m.predict(synth_features(0.5, 0.5, rng, 0)))


def test_noisy_webcam_grades_lower_and_lost_dot_is_skipped():
    rng = np.random.default_rng(2)
    good = run_calibration(rng, 0.01)[0].fit(SCREEN)
    bad = run_calibration(rng, 0.12)[0].fit(SCREEN)
    assert bad.cv_error > good.cv_error
    cal, _ = run_calibration(rng, 0.01, lose_dot=4)
    assert cal.skipped == [4] and len({s[2] for s in cal.samples}) == 8


def test_too_few_points_refused():
    cal = E.Calibration(points=E.calibration_points(5))
    cal.samples = [(np.zeros(8), (0.5, 0.5), 0)] * 10
    with pytest.raises(ValueError):
        cal.fit(SCREEN)


class FixedModel(E.GazeModel):
    """Reports exactly the gaze point stored in feature 0/1 (pixels), to test the rules alone."""
    def __init__(self):
        super().__init__(screen=SCREEN); self.coef = np.zeros(1)

    def predict(self, f):
        return float(f[0]), float(f[1])


def obs(x, y, conf=1.0):
    return E.Observation(np.array([x, y, 0, 0, 0, 0, 0, 0], float), conf)


def policy(**kw):
    p = E.EyePolicy(E.EyeSettings(enabled=True, smoothing=0.0, **kw), SCREEN)
    p.model = FixedModel()
    return p


def feed(p, gaze, pointer, seconds, t0=0.0, head=False, conf=1.0, fps=30):
    out, t = [], t0
    while t < t0 + seconds:
        d = p.step(obs(*gaze, conf), t, pointer, head)
        out.append(d)
        if d.jump_to:
            pointer = d.jump_to
        t += 1 / fps
    return out, pointer, t


def test_gaze_jumps_only_after_resting_far_from_the_pointer():
    p = policy(settle_ms=300)
    out, ptr, t = feed(p, (1500, 800), (200, 200), 0.2)
    assert not any(d.jump_to for d in out), "a glance shorter than the settle time does nothing"
    out, ptr, t = feed(p, (1500, 800), (200, 200), 0.4, t)
    jumps = [d.jump_to for d in out if d.jump_to]
    assert jumps == [(1500, 800)] and ptr == (1500, 800)
    out, ptr, t = feed(p, (1530, 790), ptr, 1.0, t)
    assert not any(d.jump_to for d in out), "near the pointer: head fine-tunes, gaze stays quiet"


def test_head_control_and_manual_mouse_win():
    p = policy()
    out, _, t = feed(p, (1500, 800), (200, 200), 1.0, head=True)
    assert not any(d.jump_to for d in out)
    p2 = policy()
    p2.step(obs(1500, 800), 0.0, (200, 200), False)
    p2.step(obs(1500, 800), 0.03, (260, 230), False)          # the user moved the mouse
    out, _, _ = feed(p2, (1500, 800), (260, 230), 0.9, t0=0.06)
    assert not any(d.jump_to for d in out), "1 s grace after manual mouse movement"


def test_low_confidence_never_moves_or_clicks():
    p = policy(dwell_click=True, dwell_ms=600, dwell_needs_head=False)
    out, _, _ = feed(p, (1500, 800), (200, 200), 2.0, conf=0.3)
    assert all(d.state == "low" and not d.jump_to and not d.click for d in out)


def test_dwell_click_off_by_default_and_once_per_visit_when_on():
    p = policy()
    out, _, _ = feed(p, (500, 500), (500, 500), 3.0)
    assert not any(d.click for d in out), "dwell click is opt-in"
    p = policy(dwell_click=True, dwell_ms=800, dwell_needs_head=False)
    out, _, t = feed(p, (505, 500), (500, 500), 3.0)
    clicks = [d for d in out if d.click]
    assert len(clicks) == 1, "no repeated clicks while the gaze stays (Midas touch)"
    assert any(0 < d.dwell < 1 for d in out), "progress is shown before the click"
    out, _, t = feed(p, (900, 500), (500, 500), 0.2, t)        # look away (not long enough to jump)
    out, _, t = feed(p, (505, 500), (500, 500), 1.5, t)
    assert sum(d.click for d in out) == 1, "re-armed after the gaze left the spot"


def test_pause_and_disable():
    p = policy(); p.paused = True
    out, _, _ = feed(p, (1500, 800), (200, 200), 1.0)
    assert all(d.state == "paused" and not d.jump_to for d in out)
    p = policy(); p.s.enabled = False
    assert p.step(obs(1, 1), 0, (0, 0), False).state == "off"
    q = E.EyePolicy(E.EyeSettings(enabled=True), SCREEN)
    assert q.step(obs(1, 1), 0, (0, 0), False).state == "uncalibrated"


def test_snap_to_nearest_target_within_radius():
    boxes = [(1000, 500, 80, 30), (1200, 700, 60, 30)]
    assert E.snap((1020, 560), boxes, 100) == (1040, 515)
    assert E.snap((100, 100), boxes, 100) == (100, 100)
    p = policy(snap_to_targets=True)
    d = None
    t = 0.0
    while t < 1:
        d = p.step(obs(1020, 560), t, (100, 100), False, targets=boxes)
        if d.jump_to:
            break
        t += 1 / 30
    assert d.jump_to == (1040, 515)


def test_settings_are_clamped():
    s = E.EyeSettings(jump_fraction=5, dwell_ms=10, min_confidence=0).clamp()
    assert s.jump_fraction == 0.4 and s.dwell_ms == 500 and s.min_confidence == 0.2


def test_dwell_needs_a_head_fine_tune_first_by_default():
    p = policy(dwell_click=True, dwell_ms=600)
    out, _, t = feed(p, (505, 500), (500, 500), 2.0)
    assert not any(d.click for d in out), "resting eyes alone (reading) never click"
    out, _, t = feed(p, (505, 500), (500, 500), 0.2, t, head=True)    # the user nudges with the head
    out, _, t = feed(p, (505, 500), (500, 500), 2.5, t)
    assert sum(d.click for d in out) == 1
