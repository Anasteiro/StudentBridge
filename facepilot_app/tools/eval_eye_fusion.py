"""SIMULATED comparison of pointing methods for FacePilot's optional eye tracking (no people, no camera).

    python tools/eval_eye_fusion.py            → prints a Markdown table (docs/FACEPILOT_EYE_TRACKING.md keeps one)

What is real: the decision code (eye_gaze.EyePolicy, the same rules the app runs) and FacePilot's head-pointer
constants (main.py: MIN_SPEED, ACCELERATION, MAX_SPEED). What is ASSUMED: the webcam gaze error model (per-calibration
bias + per-frame jitter, two levels), the user's head-steering behaviour (straight axis moves, 0.35 s per direction
change, 0.25 s reaction) and that a wink click is never missed. A user study is still needed before any claim about
people; this only checks that the rules do what they were designed to do under stated assumptions.

Methods
  A  gaze pointer + dwell click (the pointer IS the gaze; the classic webcam gaze-mouse setup)
  B  head only (today's FacePilot): 4-direction head steering with acceleration, wink to click
  C  fused (this work): gaze jump to the region, head fine-tune, wink click
  D  fused + snap: as C, the jump lands on the nearest text box (OCR), with distractor labels nearby
"""
from __future__ import annotations

import math
import random
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import eye_gaze as E  # noqa: E402

MIN_SPEED, ACCELERATION, MAX_SPEED = 40, 250, 700      # main.py
SCREEN = (1920, 1080)
FPS = 30
TURN_S, REACT_S, WINK_S = 0.35, 0.25, 0.3              # assumed user behaviour


class IdentityModel(E.GazeModel):
    def __init__(self):
        super().__init__(screen=SCREEN); self.coef = np.zeros(1)

    def predict(self, f):
        return float(f[0]), float(f[1])


def head_travel_time(dist):
    """Time for the accelerating head pointer to cover dist pixels along one axis (main.py speed law)."""
    if dist <= 0:
        return 0.0
    t, x, dt = 0.0, 0.0, 1 / FPS
    while x < dist and t < 30:
        v = min(MIN_SPEED + ACCELERATION * t, MAX_SPEED)
        x += v * dt; t += dt
    return t


def head_acquire(start, target, size):
    """Steer x then y until inside the target (centre within half size − overshoot margin)."""
    t, moves = REACT_S, 0
    for axis in (0, 1):
        d = abs(target[axis] - start[axis]) - size * 0.3
        if d > 0:
            t += head_travel_time(d) + TURN_S; moves += 1
    return t + WINK_S


def gaze_sample(true, bias, jitter, rng):
    return (true[0] + bias[0] + rng.gauss(0, jitter), true[1] + bias[1] + rng.gauss(0, jitter))


def method_a(target, size, bias, jitter, rng, dwell_ms=1000):
    """Pointer follows the smoothed gaze; dwell inside a radius clicks. Success = click lands in the target."""
    sm = E.PointSmoother(0.6)
    anchor, start_t, t = None, None, 0.0
    while t < 8:
        g = sm(*gaze_sample(target, bias, jitter, rng), t)
        if anchor is None or math.dist(g, anchor) > 0.035 * min(SCREEN):
            anchor, start_t = g, t
        if t - start_t >= dwell_ms / 1000:
            inside = abs(g[0] - target[0]) <= size / 2 and abs(g[1] - target[1]) <= size / 2
            return t + REACT_S, inside
        t += 1 / FPS
    return 8.0, False


def method_c(start, target, size, bias, jitter, rng, boxes=None):
    p = E.EyePolicy(E.EyeSettings(enabled=True, snap_to_targets=boxes is not None), SCREEN)
    p.model = IdentityModel()
    t, pointer = REACT_S, start
    while t < 4:
        g = gaze_sample(target, bias, jitter, rng)
        d = p.step(E.Observation(np.array([g[0], g[1], 0, 0, 0, 0, 0, 0.0]), 1.0), t, pointer, False, boxes)
        if d.jump_to:
            pointer = d.jump_to; break
        if math.dist(pointer, target) < size * 0.3:
            break
        t += 1 / FPS
    return t + head_acquire(pointer, target, size) - REACT_S


def reading_false_clicks(bias, jitter, rng, minutes=2.0, dwell_ms=1000):
    """User reads a text column (fixations of ~250 ms moving along lines). Count unintended dwell clicks.
    A: the gaze pointer clicks whenever the gaze rests. C: dwell is off by default (0); with dwell on, it needs a
    still pointer under the gaze, and the pointer was left elsewhere while reading."""
    a_clicks = c_clicks = 0
    sm = E.PointSmoother(0.6)
    p = E.EyePolicy(E.EyeSettings(enabled=True, dwell_click=True, dwell_ms=dwell_ms), SCREEN); p.model = IdentityModel()
    anchor = start = None; last_click = -9
    t, x, y, pointer = 0.0, 300.0, 200.0, (1700, 950)
    fix_until = 0.0
    while t < minutes * 60:
        if t >= fix_until:
            x += 70
            if x > 1100:
                x, y = 300.0, y + 34 if y < 900 else 200.0
            fix_until = t + rng.choice((0.2, 0.25, 0.3, 0.45, 0.9, 1.3))   # some long fixations (thinking)
        g = sm(*gaze_sample((x, y), bias, jitter, rng), t)
        if anchor is None or math.dist(g, anchor) > 0.035 * min(SCREEN):
            anchor, start = g, t
        if t - start >= dwell_ms / 1000 and t - last_click > 1.5:
            a_clicks += 1; last_click = t; start = t
        d = p.step(E.Observation(np.array([*gaze_sample((x, y), bias, jitter, rng), 0, 0, 0, 0, 0, 0.0]), 1.0),
                   t, pointer, False)
        if d.jump_to:
            pointer = d.jump_to
        c_clicks += d.click
        t += 1 / FPS
    return a_clicks / minutes, c_clicks / minutes


def run(trials=300, seed=7):
    rng = random.Random(seed)
    rows = []
    for level, (bias_sd, jitter) in {"good webcam (assumed ~60 px bias, 25 px jitter)": (60, 25),
                                     "average webcam (assumed ~120 px bias, 45 px jitter)": (120, 45)}.items():
        res = {k: [] for k in "ABCD"}; ok = {k: 0 for k in "ABCD"}
        for _ in range(trials):
            size = rng.choice((32, 48, 64, 96))
            target = (rng.uniform(100, SCREEN[0] - 100), rng.uniform(100, SCREEN[1] - 100))
            start = (rng.uniform(0, SCREEN[0]), rng.uniform(0, SCREEN[1]))
            bias = (rng.gauss(0, bias_sd), rng.gauss(0, bias_sd))
            ta, hit = method_a(target, size, bias, jitter, rng)
            res["A"].append(ta); ok["A"] += hit
            res["B"].append(head_acquire(start, target, size)); ok["B"] += 1
            res["C"].append(method_c(start, target, size, bias, jitter, rng)); ok["C"] += 1
            # labels: the target plus 4 distractor labels 60-140 px away
            boxes = [(target[0] - size / 2, target[1] - 10, size, 20)]
            for _k in range(4):
                ang, r = rng.uniform(0, 2 * math.pi), rng.uniform(60, 140)
                boxes.append((target[0] + r * math.cos(ang) - 30, target[1] + r * math.sin(ang) - 10, 60, 20))
            res["D"].append(method_c(start, target, size, bias, jitter, rng, boxes)); ok["D"] += 1
        fa, fc = reading_false_clicks(bias_sd and (rng.gauss(0, bias_sd), rng.gauss(0, bias_sd)), jitter, rng)
        rows.append((level, res, ok, trials, fa, fc))
    return rows


def table(rows):
    names = {"A": "A gaze pointer + dwell", "B": "B head only (current)", "C": "C fused: gaze jump + head",
             "D": "D fused + OCR snap"}
    out = ["| Gaze quality | Method | Selected the right target | Median time (s) | 90th pct (s) | Unintended clicks while reading (per min) |",
           "|---|---|---|---|---|---|"]
    for level, res, ok, n, fa, fc in rows:
        for k in "ABCD":
            ts = sorted(res[k])
            fal = f"{fa:.1f}" if k == "A" else ("0 (wink)" if k == "B" else f"0 (dwell off) / {fc:.1f} (dwell on)")
            out.append(f"| {level} | {names[k]} | {100 * ok[k] / n:.0f}% | {statistics.median(ts):.2f} | "
                       f"{ts[int(0.9 * len(ts))]:.2f} | {fal} |")
    return "\n".join(out)


if __name__ == "__main__":
    print(table(run()))
    print("\nSIMULATION under stated assumptions (see module docstring). B-D success assumes wink clicks are never "
          "missed; their difference is time. Not a user study.")
