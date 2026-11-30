"""Generate face-movement fixtures and the ORIGINAL Python detector's answers for them.

    python facepilot/tests/fixtures/make_fixtures.py     (writes frames.json and legacy_expected.json next to it)

Each fixture is a list of frames {t, bs} at 30 fps. Deterministic (fixed seed), so the files only change when this
script changes. The JS tests replay the same frames and must reproduce the Python output exactly.
"""
import json
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "legacy" / "src"))
import gesture_detector  # noqa: E402

FPS = 30
NAMES = ["mouthLeft", "mouthRight", "jawOpen", "browInnerUp", "browOuterUpLeft", "browOuterUpRight",
         "eyeBlinkLeft", "eyeBlinkRight"]


def neutral(rng, noise=0.03):
    return {n: round(max(0.0, rng.gauss(0.05, noise)), 4) for n in NAMES}


def seq(rng, seconds, shape):
    frames = []
    for i in range(int(seconds * FPS)):
        t = round(i / FPS, 4)
        bs = neutral(rng)
        shape(t, bs, rng)
        frames.append({"t": t, "bs": {k: round(min(1.0, max(0.0, v)), 4) for k, v in bs.items()}})
    return frames


def between(a, b):
    return lambda t: a <= t < b


def make():
    rng = random.Random(20261123)
    fx = {}
    fx["neutral"] = seq(rng, 10, lambda t, bs, r: None)

    def mouth_right(t, bs, r):        # the user pulls the mouth so that "mouthLeft" rises (legacy: RIGHT)
        if between(1.0, 1.8)(t): bs["mouthLeft"] = 0.6
    fx["mouth_right"] = seq(rng, 3, mouth_right)

    def mouth_left(t, bs, r):
        if between(1.0, 1.8)(t): bs["mouthRight"] = 0.6
    fx["mouth_left"] = seq(rng, 3, mouth_left)

    def brows(t, bs, r):
        if between(1.0, 3.0)(t): bs["browInnerUp"] = 0.7
    fx["brows_held"] = seq(rng, 4, brows)

    def jaw(t, bs, r):
        if between(1.0, 3.0)(t): bs["jawOpen"] = 0.65
    fx["jaw_held"] = seq(rng, 4, jaw)

    def left_wink(t, bs, r):
        if between(1.0, 1.4)(t): bs["eyeBlinkLeft"] = 0.8
    fx["left_wink"] = seq(rng, 3, left_wink)

    def right_wink(t, bs, r):
        if between(1.0, 1.4)(t): bs["eyeBlinkRight"] = 0.8
    fx["right_wink"] = seq(rng, 3, right_wink)

    def both_hold(t, bs, r):
        if between(1.0, 1.9)(t): bs["eyeBlinkLeft"] = bs["eyeBlinkRight"] = 0.85
    fx["both_eyes_hold"] = seq(rng, 3, both_hold)

    def blinks(t, bs, r):            # 10 natural blinks: ~120 ms, one eye a frame earlier than the other
        k = t % 1.0
        if 0.30 <= k < 0.42: bs["eyeBlinkLeft"] = 0.9
        if 0.333 <= k < 0.42: bs["eyeBlinkRight"] = 0.9
    fx["normal_blinks"] = seq(rng, 10, blinks)

    def talking(t, bs, r):           # speech: jaw opens and closes ~4 times a second, small mouth movement
        if between(0.5, 5.5)(t):
            bs["jawOpen"] = 0.25 + 0.3 * max(0.0, math.sin(2 * math.pi * 4.2 * t))
            bs["mouthLeft"] = 0.1 + 0.05 * math.sin(2 * math.pi * 3.1 * t)
    fx["talking"] = seq(rng, 6, talking)

    def lost(t, bs, r):              # face lost for a second: all zeros
        if between(1.0, 2.0)(t):
            for k in bs: bs[k] = 0.0
    fx["face_lost"] = seq(rng, 3, lost)
    return fx


def run_legacy(frames):
    det = gesture_detector.GestureDetector()
    out = []
    clock = {"now": 0.0}
    gesture_detector.time.monotonic = lambda: clock["now"]
    det_print = getattr(__builtins__, "print")
    import builtins
    builtins.print = lambda *a, **k: None          # the original prints on double-click
    try:
        for f in frames:
            clock["now"] = 100.0 + f["t"]          # legacy starts with last_click = 0, so begin well after 0
            d, ev = det.update(f["bs"])
            out.append({"direction": d, "events": ev})
    finally:
        builtins.print = det_print
    return out


if __name__ == "__main__":
    fx = make()
    (HERE / "frames.json").write_text(json.dumps(fx, separators=(",", ":")), encoding="utf-8")
    exp = {k: run_legacy(v) for k, v in fx.items()}
    (HERE / "legacy_expected.json").write_text(json.dumps(exp, separators=(",", ":")), encoding="utf-8")
    print("fixtures:", ", ".join(f"{k} ({len(v)} frames)" for k, v in fx.items()))
