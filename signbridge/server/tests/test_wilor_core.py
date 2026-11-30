import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import wilor_core as wc


def test_hint_overrides_the_detectors_side():
    dets = [{"box": [100, 100, 200, 200], "right": 1, "conf": 0.9}, {"box": [300, 100, 400, 200], "right": 1, "conf": 0.8}]
    hints = [{"box": [120, 120, 180, 190], "right": 0, "score": 0.8}, {"box": [320, 110, 390, 190], "right": 1, "score": 0.8}]
    out = wc.apply_hints(dets, hints, 640, 480)
    assert [(d["right"], d["hinted"]) for d in out] == [(0, True), (1, True)]


def test_crossed_hands_each_hint_used_once():
    # two heavily overlapping detections (hands crossing): each still gets its own hint
    dets = [{"box": [100, 100, 220, 220], "right": 1, "conf": 0.9}, {"box": [160, 100, 280, 220], "right": 1, "conf": 0.85}]
    hints = [{"box": [110, 110, 200, 210], "right": 1, "score": 0.9}, {"box": [190, 110, 270, 210], "right": 0, "score": 0.9}]
    out = wc.apply_hints(dets, hints, 640, 480)
    assert sorted(d["right"] for d in out) == [0, 1]


def test_missed_hand_is_added_from_a_confident_hint_only():
    hints = [{"box": [100, 100, 160, 160], "right": 0, "score": 0.9}, {"box": [300, 100, 360, 160], "right": 1, "score": 0.4}]
    out = wc.apply_hints([], hints, 640, 480)
    assert len(out) == 1 and out[0]["right"] == 0
    assert out[0]["box"][0] < 100 and out[0]["box"][2] > 160          # padded


def test_no_hints_keeps_detector_and_caps_at_two():
    dets = [{"box": [i * 100, 0, i * 100 + 80, 80], "right": i % 2, "conf": 0.5 + i / 10} for i in range(4)]
    out = wc.apply_hints(dets, [], 640, 480)
    assert len(out) == 2 and out[0]["conf"] > out[1]["conf"] and not out[0]["hinted"]


def test_landmarks_keep_the_3d_shape_and_follow_mediapipe_convention():
    kp = np.zeros((21, 3))
    kp[9] = [0.0, -0.09, 0.0]            # middle knuckle 9 cm above the wrist (y is down)
    kp[8] = [0.02, -0.15, -0.05]         # index tip 5 cm nearer to the camera
    focal, W, H = 1000.0, 800, 600
    lm = wc.landmarks(kp, [0.1, 0.0, 2.0], focal, W, H)   # wrist 10 cm right of the optical axis, 2 m away
    s = focal / 2.0
    assert abs(lm[0][0] - (W / 2 + 0.1 * s) / W) < 1e-4 and abs(lm[0][1] - 0.5) < 1e-4 and lm[0][2] == 0
    assert abs((lm[9][1] - lm[0][1]) * H - (-0.09 * s)) < 0.01      # same pixels-per-metre on every axis
    assert abs(lm[8][2] * W - (-0.05 * s)) < 0.01 and lm[8][2] < 0  # nearer = negative z, on x's scale
    assert wc.hand_ok(lm)


def test_bad_numbers_are_refused():
    kp = np.zeros((21, 3))
    assert wc.landmarks(kp, [0, 0, -1.0], 1000, 800, 600) is None    # behind the camera
    kp[3, 1] = float("nan")
    assert wc.landmarks(kp, [0, 0, 2.0], 1000, 800, 600) is None
    assert not wc.hand_ok(None)
    assert not wc.hand_ok([[0.5, 0.5, 0]] * 21)                      # a dot
