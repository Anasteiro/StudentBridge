"""Reading SignAvatars SMPL-X motion and turning it into character rotations."""
import pickle
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import smplx_import as si  # noqa: E402


# ---------- the layout we decoded ----------
def test_layout_covers_exactly_the_182_numbers():
    spans = sorted(si.SMPLX.values())
    assert spans[0][0] == 0
    assert spans[-1][1] == si.WIDTH == 182
    for (a, b), (c, _d) in zip(spans, spans[1:]):
        assert b == c, "the blocks must be contiguous, with no gap and no overlap"
    assert sum(b - a for a, b in spans) == 182


def test_bone_maps_are_complete_and_unique():
    assert len(si.BODY_BONES) == 13
    assert len(set(si.BODY_BONES.values())) == 13
    assert len(si.HAND_BONES) == 15, "MANO has 15 joints per hand"
    assert sorted(si.HAND_BONES) == list(range(15))
    assert len(set(si.HAND_BONES.values())) == 15


# ---------- rotations ----------
def test_zero_rotation_is_the_identity_quaternion():
    q = si.axis_angle_to_quat([[0, 0, 0]])[0]
    assert np.allclose(q, [0, 0, 0, 1])


def test_quarter_turn_about_y():
    q = si.axis_angle_to_quat([[0, np.pi / 2, 0]])[0]
    assert np.allclose(q, [0, np.sin(np.pi / 4), 0, np.cos(np.pi / 4)], atol=1e-12)


def test_every_quaternion_is_a_unit_quaternion():
    rng = np.random.default_rng(7)
    v = rng.normal(size=(500, 3)) * 2.0
    q = si.axis_angle_to_quat(v)
    assert np.allclose(np.linalg.norm(q, axis=1), 1.0, atol=1e-12)


def test_a_half_turn_keeps_its_axis():
    q = si.axis_angle_to_quat([[np.pi, 0, 0]])[0]
    assert abs(q[3]) < 1e-9 and abs(abs(q[0]) - 1) < 1e-9


# ---------- frames ----------
def _fake(n=10, scale=0.3, seed=3):
    rng = np.random.default_rng(seed)
    return rng.normal(size=(n, si.WIDTH)) * scale


def test_a_frame_has_every_bone_and_only_unit_quaternions():
    frames = si.frames_from_smplx(_fake(4))
    assert len(frames) == 4
    q = frames[0]["q"]
    assert len(q) == len(si.BODY_BONES) + 2 * len(si.HAND_BONES)
    for bone, v in q.items():
        assert len(v) == 4, bone
        assert abs(np.linalg.norm(v) - 1) < 1e-4, bone
    for side in ("left", "right"):
        assert f"{side}IndexProximal" in q and f"{side}ThumbMetacarpal" in q
    assert "leftUpperArm" in q and "rightHand" in q and "neck" in q


def test_frames_are_independent_of_each_other():
    a = _fake(3)
    f = si.frames_from_smplx(a)
    assert f[0]["q"]["leftHand"] != f[1]["q"]["leftHand"]


def test_a_still_clip_does_not_crash_the_trim():
    still = np.zeros((20, si.WIDTH))
    assert si.trim(still) == (0, 20)
    assert len(si.frames_from_smplx(still)) == 20


def test_trim_keeps_the_part_where_the_hands_move():
    a = np.zeros((60, si.WIDTH))
    lo, hi = si.SMPLX["left_hand"]
    a[25:40, lo:hi] = np.linspace(0, 1, 15)[:, None]   # movement only in the middle
    start, end = si.trim(a)
    assert start <= 25 and end >= 40, f"the signing itself was cut: {(start, end)}"
    assert start > 10 and end < 55, "the still ends should really be cut"


def test_one_glitchy_frame_does_not_make_the_whole_sign_look_still():
    """A single huge jump used to raise the yardstick so high that real signing fell below
    it and the clip was trimmed down to the glitch."""
    a = np.zeros((60, si.WIDTH))
    lo, hi = si.SMPLX["left_hand"]
    a[20:45, lo:hi] = np.linspace(0, 0.4, 25)[:, None]
    a[50, lo:hi] = 40.0                                # one wild frame near the end
    start, end = si.trim(a)
    assert start <= 30 and end >= 44, f"the glitch swallowed the sign: {(start, end)}"


# ---------- names ----------
def test_words_from_a_gloss():
    assert si.words_for("ΑΓΟΡΙ") == ["αγορι"]
    assert si.words_for("ΠΑΩ_ΣΠΙΤΙ") == ["παω σπιτι"]
    assert si.words_for("ΓΙΑΤΡΟΣ(2)") == ["γιατρος"]
    assert si.words_for("") == []


# ---------- safety: the file must not be able to run anything ----------
class _Evil:
    def __reduce__(self):
        return (eval, ("1 + 1",))     # stands in for anything worse


def test_the_loader_refuses_a_file_that_tries_to_run_code(tmp_path):
    p = tmp_path / "evil.pkl"
    p.write_bytes(pickle.dumps({"smplx": _Evil()}))
    with pytest.raises(pickle.UnpicklingError):
        si.read_pkl(p)


def test_the_loader_reads_a_plain_numpy_file(tmp_path):
    p = tmp_path / "ok.pkl"
    arr = np.arange(12, dtype=np.float32).reshape(2, 6)
    p.write_bytes(pickle.dumps({"smplx": arr, "height": 240}))
    got = si.read_pkl(p)
    assert np.array_equal(got["smplx"], arr)
    assert got["height"] == 240


def test_a_wrong_width_is_reported_not_guessed(tmp_path):
    p = tmp_path / "short.pkl"
    p.write_bytes(pickle.dumps({"smplx": np.zeros((5, 99), dtype=np.float32)}))
    with pytest.raises(ValueError, match="182"):
        si.convert(p, {"gloss": "X"}, 25)


# ---------- an update must not wipe the user's own vocabulary ----------
def test_a_missing_library_is_rebuilt_from_the_pristine_copy(tmp_path, monkeypatch):
    """signs/library.json grows as signs are added, so it is not shipped. A fresh checkout has
    only library.core.json, and the live file has to appear from it."""
    import json as _json
    import matcher

    core = tmp_path / "library.core.json"
    core.write_text(_json.dumps({"signs": [{"id": "x", "gloss": "X", "words": ["x"]}]}), encoding="utf-8")
    monkeypatch.setattr(matcher, "CORE_LIBRARY_FILE", core)
    live = tmp_path / "library.json"
    assert not live.exists()
    lib = matcher.SignLibrary(live)
    assert live.exists(), "the live library should have been created"
    assert "x" in lib.entries


def test_an_existing_library_is_left_alone(tmp_path, monkeypatch):
    import json as _json
    import matcher

    core = tmp_path / "library.core.json"
    core.write_text(_json.dumps({"signs": [{"id": "core", "gloss": "C", "words": ["c"]}]}), encoding="utf-8")
    monkeypatch.setattr(matcher, "CORE_LIBRARY_FILE", core)
    live = tmp_path / "library.json"
    live.write_text(_json.dumps({"signs": [{"id": "mine", "gloss": "M", "words": ["m"]}]}), encoding="utf-8")
    lib = matcher.SignLibrary(live)
    assert "mine" in lib.entries and "core" not in lib.entries, "the user's own words must survive"


# ---------- re-running the importer must not leave a second copy behind ----------
def test_the_importer_may_replace_its_own_work_but_nothing_else(tmp_path):
    import json as _json

    empty = tmp_path / "nothing.json"
    assert si.ours_to_write(empty) is True, "a gap can always be filled"

    mine = tmp_path / "mine.json"
    mine.write_text(_json.dumps({"source": "dictasign:gsl_7"}), encoding="utf-8")
    assert si.ours_to_write(mine) is True, "a re-run replaces this importer's own output"

    feeder = tmp_path / "feeder.json"
    feeder.write_text(_json.dumps({"source": "dataset:gsl-iso/ΓΙΑΤΡΟΣ"}), encoding="utf-8")
    assert si.ours_to_write(feeder) is False, "a sign built by the feeder is not ours to replace"

    handmade = tmp_path / "hand.json"
    handmade.write_text(_json.dumps({"id": "hello", "frames": []}), encoding="utf-8")
    assert si.ours_to_write(handmade) is False, "a recorded sign is never overwritten"

    broken = tmp_path / "broken.json"
    broken.write_text("{ not json", encoding="utf-8")
    assert si.ours_to_write(broken) is False, "when in doubt, leave it alone"


def test_hand_mean_is_added_back():
    """SMPL-X files store fingers relative to MANO's average relaxed hand (flat_hand_mean=False,
    as in SignAvatars' own viewer). A frame of zeros is therefore a loosely curled hand, not a
    flat one - and the left hand is the mirror image of the right."""
    import numpy as np
    import smplx_import as si
    zero = np.zeros((1, 182))
    with_mean = si.frames_from_smplx(zero)[0]["q"]
    flat = si.frames_from_smplx(zero, add_hand_mean=False)[0]["q"]
    assert flat["rightIndexProximal"] == [0.0, 0.0, 0.0, 1.0]
    r, l = with_mean["rightIndexIntermediate"], with_mean["leftIndexIntermediate"]
    assert r[3] < 0.95                                   # really bent (about 44 degrees)
    assert r[2] > 0 and l[2] < 0                         # the two hands curl opposite ways round Z
    assert abs(r[0] - l[0]) < 1e-6 and abs(r[1] + l[1]) < 1e-6 and abs(r[2] + l[2]) < 1e-6
    assert si.HANDS_MEAN_LEFT.shape == (15, 3)


def test_trim_cuts_the_hands_in_lap_ending():
    """A sign that ends with the arms dropping back to the lap is cut where the hands leave
    the signing space, so the avatar returns to its own rest instead of folding its hands."""
    import numpy as np
    import smplx_import as si
    n = 60
    s = np.zeros((n, 182))
    # right shoulder (SMPL-X joint 17 -> body row 16): arm down at the side, raised for frames 15-34
    down = np.array([0.0, 0.0, 1.3])     # right arm: +Z turns it down along the side
    up = np.array([0.0, 0.0, -0.2])
    for t in range(n):
        w = 1.0 if 15 <= t < 35 else 0.0
        s[t, 3 + 16 * 3: 3 + 17 * 3] = down * (1 - w) + up * w
    hy = si.wrist_heights(s)
    assert hy[20, 1] > hy[0, 1] + 0.2           # raised arm: wrist well above the resting one
    a, b = si.signing_span(s)
    assert 12 <= a <= 15 and 35 <= b <= 38
    a2, b2 = si.trim(s)
    assert b2 <= 38


def _arm_clip(heights):
    """A clip whose right arm is raised by the given amounts (0 = hanging down, 1 = up at shoulder height)."""
    import numpy as np
    s = np.zeros((len(heights), 182))
    for t, w in enumerate(heights):
        s[t, 3 + 15 * 3 + 2] = -1.3                         # left arm hangs down the whole time (zero = T-pose)
        s[t, 3 + 16 * 3 + 2] = 1.3 * (1 - w) - 0.2 * w     # right shoulder, turn about Z
    return s


def test_phases_drop_the_way_up_and_the_way_down():
    import numpy as np
    import smplx_import as si
    up = list(np.linspace(0, 1, 10))
    clip = _arm_clip([0] * 10 + up + [1] * 15 + up[::-1] + [0] * 10)
    first, last = si.phases(clip)
    assert 11 <= first <= 16                 # starts part of the way up, not in the lap
    assert 33 <= last <= 38                  # ends where the way down begins (the hold ends at frame 35)
    a, b = si.trim(clip)
    hy = si.wrist_heights(clip).max(axis=1)
    assert hy[b - 1] > hy[:3].mean() + 0.8 * (hy.max() - hy[:3].mean())   # last frame: hand still up


def test_a_downward_stroke_that_holds_is_kept():
    """high -> moves down to mid height and HOLDS there (part of the sign) -> back to rest.
    Only the final uninterrupted descent is retraction; the stroke down to the hold must survive."""
    import numpy as np
    import smplx_import as si
    up = list(np.linspace(0, 1, 8))
    clip = _arm_clip([0] * 8 + up + [1] * 8 + list(np.linspace(1, 0.5, 6)) + [0.5] * 10 + list(np.linspace(0.5, 0, 6)) + [0] * 8)
    first, last = si.phases(clip)
    assert last >= 36                        # the hold at mid height (frames 30-39) is inside


def test_clips_without_rest_at_the_ends_are_left_alone():
    import numpy as np
    import smplx_import as si
    assert si.phases(_arm_clip([1] * 30)) is None
    assert si.phases(_arm_clip([0.5] * 5)) is None
