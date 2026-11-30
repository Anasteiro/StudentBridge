"""Position-based retargeting (retarget.py): the skeleton is posed and the hands' places are read off it."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np

import retarget as rt
import smplx_import as si

BODY = 3


def clip(n=20, **joints):
    """n frames; joints: smplx joint number -> axis-angle (3,) or (n, 3)."""
    s = np.zeros((n, 182))
    for j, v in joints.items():
        j = int(str(j).lstrip("j"))
        s[:, BODY + (j - 1) * 3: BODY + j * 3] = v
    return s


def test_t_pose_puts_the_wrists_straight_out():
    fr, idle = rt.frames(clip())
    assert idle == ["Left"]                                   # nothing moves: one arm is kept, the other rests
    t = fr[0]["a"]["Right"]["t"]
    assert abs(t[0] + rt.ARM_LENGTH) < 1e-3 and abs(t[1]) < 1e-3 and abs(t[2]) < 1e-3   # signer's right = -X


def test_raising_the_arm_forward_moves_the_wrist_forward_and_is_measured_from_the_chest():
    fwd = clip(j17=[0, np.pi / 2, 0])                         # right shoulder turned about Y: arm points out of the chest
    t = rt.frames(fwd)[0][0]["a"]["Right"]["t"]
    assert t[2] > 1.2 and abs(t[0]) < 0.05
    leaning = clip(j17=[0, np.pi / 2, 0], j9=[0.4, 0, 0])     # same arm, signer leaning forward in the chair
    t2 = rt.frames(leaning)[0][0]["a"]["Right"]["t"]
    assert np.allclose(t, t2, atol=1e-3)                      # relative to the chest: the lean changes nothing


def test_flat_hand_points_and_a_curling_finger():
    Rw = np.eye(3)[None]
    flat = rt.hand_points(Rw, np.zeros((1, 15, 3)), "Right")[0]
    assert flat[8][0] < flat[5][0] < 0 and abs(flat[8][1] - flat[5][1]) < 1e-9     # index straight along -X
    assert flat[4][2] > flat[2][2] > 0                                           # thumb out towards +Z
    pose = np.zeros((1, 15, 3))
    pose[0, 0:3, 2] = 1.2                                     # right index: all three joints curl (+Z turns -X towards -Y)
    cur = rt.hand_points(Rw, pose, "Right")[0]
    assert cur[8][1] < -0.02 and cur[8][0] > flat[8][0]       # tip moved to the palm side and back towards the wrist
    assert np.allclose(cur[9:13], flat[9:13])                 # the middle finger did not move
    left = rt.hand_points(Rw, pose * np.array([1, -1, -1]), "Left")[0]
    assert np.allclose(left * np.array([-1, 1, 1]), cur, atol=1e-9)               # the left hand is the mirror image


def test_an_arm_that_stays_in_the_lap_is_idle():
    n = 30
    down = np.tile([0, 0, 1.3], (n, 1))                       # right arm hanging
    up = down.copy()
    up[8:22] = [0, 0, -0.2]                                   # ...raised in the middle of the clip
    s = clip(n, j16=[0, 0, -1.3], j17=up)                     # left arm hangs the whole time
    fr, idle = rt.frames(s, 6, 24)
    assert idle == ["Left"] and "Left" not in fr[5]["a"] and "Right" in fr[5]["h"]
    assert len(fr[5]["h"]["Right"]) == 63
    both = clip(n, j16=-up, j17=up)
    assert rt.frames(both, 6, 24)[1] == []


def test_frames_are_in_the_trackers_format_and_smooth():
    n = 40
    ang = np.zeros((n, 3))
    ang[:, 2] = np.linspace(1.3, -0.3, n) + 0.05 * np.sin(np.arange(n) * 2.5)     # a rising arm with tracking jitter
    fr, _ = rt.frames(clip(n, j17=ang))
    f = fr[10]
    assert set(f) <= {"a", "h", "q", "b", "e"} and set(f["a"]["Right"]) >= {"t", "e", "l"}
    y = np.array([x["a"]["Right"]["t"][1] for x in fr])
    raw = rt.body_fk(clip(n, j17=ang))[1]
    y_raw = (raw[21] - raw[17])[:, 1] / rt.SHOULDER_WIDTH
    assert np.abs(np.diff(y, 2)).mean() < 0.6 * np.abs(np.diff(y_raw, 2)).mean()  # visibly less jitter than the input


def test_old_imports_are_found_and_new_ones_are_not(tmp_path, monkeypatch):
    monkeypatch.setattr(si, "POSES", tmp_path)
    old = {"fps": 25, "frames": [{"q": {}}] * 400, "gloss": "ΖΩ", "source": "dictasign:gsl_500", "created": "smplx_import"}
    new = dict(old, importer=si.IMPORT_VERSION)
    mine = {"fps": 25, "frames": [], "source": "dataset:x"}
    for name, d in (("a", old), ("b", new), ("c", mine)):
        (tmp_path / f"{name}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    assert si.stale_clips() == 1
    monkeypatch.setattr(si, "CONFIG", tmp_path / "none.json")
    monkeypatch.setattr(si, "USUAL_FOLDERS", [str(tmp_path / "missing")])
    monkeypatch.setattr(si, "BASE", tmp_path)         # no installed lexicon (the team's data has one)
    said = []
    assert si.refresh_if_stale(said.append) is False and "smplx_import.bat" in said[0]   # no folder known: says what to run
