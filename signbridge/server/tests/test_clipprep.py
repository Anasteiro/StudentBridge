"""clipprep: hand gaps filled, preparation and retraction cut, files on disk untouched."""
import json

import pytest

import clipprep as C


def frame(y_right=None, y_left=None, hand=True):
    f = {"a": {}, "h": {}}
    for side, y in (("Right", y_right), ("Left", y_left)):
        if y is None:
            continue
        f["a"][side] = {"t": [0.2 if side == "Right" else -0.2, y, 0.5], "e": [0.1, -0.5, 0.2], "l": 1.3}
        if hand:
            f["h"][side] = [round(y, 3)] * 63
    return f


def isolated_sign(rest=8, rise=5, stroke=20, fall=5, rest_end=10):
    """Hands hang (y=-1.1), rise to signing space (y=0.1), wiggle there, fall back and hang."""
    ys = [-1.1] * rest
    ys += [-1.1 + (1.2 * (i + 1) / (rise + 1)) for i in range(rise)]
    ys += [0.1 + 0.03 * ((-1) ** i) for i in range(stroke)]
    ys += [0.1 - (1.2 * (i + 1) / (fall + 1)) for i in range(fall)]
    ys += [-1.1] * rest_end
    return [frame(y) for y in ys], rest + rise, rest + rise + stroke - 1


def test_preparation_and_retraction_are_cut_and_the_stroke_kept():
    frames, s0, s1 = isolated_sign()
    i0, i1 = C.stroke_window(frames, 25)
    assert s0 - 3 <= i0 <= s0          # starts at the stroke (a frame or two of approach is allowed)
    assert s1 <= i1 <= s1 + 3          # ends at the stroke
    assert all(C._height(f) >= C.REST_Y for f in frames[i0:i1 + 1])


def test_already_trimmed_clip_is_left_whole():
    frames = [frame(0.1 + 0.02 * (i % 3)) for i in range(30)]
    assert C.stroke_window(frames, 25) == (0, 29)


def test_a_sign_made_low_is_not_cut():
    frames = [frame(-0.95 + 0.01 * (i % 2)) for i in range(30)]   # whole sign near the hips
    assert C.stroke_window(frames, 25) == (0, 29)


def test_never_cut_below_the_safety_floor():
    frames, _, _ = isolated_sign(stroke=3)
    i0, i1 = C.stroke_window(frames, 25)
    assert i1 - i0 + 1 >= round(C.MIN_STROKE_S * 25)


def test_interior_gap_is_interpolated_and_edges_held():
    frames = [frame(0.0), frame(None), frame(None), frame(None), frame(0.4), frame(None)]
    out, stats = C.fill_gaps(frames)
    ys = [f["a"]["Right"]["t"][1] for f in out]
    assert ys[:5] == pytest.approx([0.0, 0.1, 0.2, 0.3, 0.4])
    assert ys[5] == pytest.approx(0.4)                      # trailing gap: held
    assert out[2]["h"]["Right"][0] == pytest.approx(0.2)    # hand points too
    assert stats["interior"] == 2 and stats["edge"] == 2    # arm + hand, each one interior and one trailing gap
    assert frames[1] == {"a": {}, "h": {}}                  # input not mutated


def test_a_side_never_present_stays_absent():
    frames = [frame(0.1) for _ in range(5)]
    out, _ = C.fill_gaps(frames)
    assert all("Left" not in f["a"] for f in out)


def test_prepare_keeps_the_clip_untouched_and_reports_what_it_did(monkeypatch):
    frames, s0, _ = isolated_sign()
    clip = {"id": "x", "fps": 25, "frames": frames}
    snapshot = json.dumps(clip)
    out = C.prepare(clip)
    assert json.dumps(clip) == snapshot
    assert len(out["frames"]) < len(frames)
    assert out["prep"]["of"] == len(frames) and out["prep"]["from"] > 0
    monkeypatch.setenv("SB_CLIPPREP", "off")
    assert C.prepare(clip) is clip
    monkeypatch.setenv("SB_CLIPPREP", "on")
    monkeypatch.setenv("SB_STROKES", "off")
    assert len(C.prepare(clip)["frames"]) == len(frames)


def test_letters_are_never_touched():
    frames, _, _ = isolated_sign()
    clip = {"id": "letter-alpha", "fps": 25, "frames": frames}
    assert C.prepare(clip) is clip


def test_load_caches_until_the_file_changes(tmp_path):
    frames, _, _ = isolated_sign()
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"id": "s", "fps": 25, "frames": frames}), encoding="utf-8")
    a = C.load(p)
    assert C.load(p) is a
    p.write_text(json.dumps({"id": "s", "fps": 25, "frames": frames[:30]}), encoding="utf-8")
    assert C.load(p) is not a


def test_face_track_is_merged_frame_aligned_before_trimming():
    frames, s0, _ = isolated_sign()
    keys = ["jawOpen", "browInnerUp"]
    face = {"keys": keys, "corr": 0.9, "source": "test",
            "frames": [[round(i / 100, 2), 0.5] if i != 3 else None for i in range(len(frames))]}
    out = C.prepare({"id": "x", "fps": 25, "frames": frames}, face)
    assert out["face_keys"] == keys
    first = out["prep"]["from"]
    assert out["frames"][0]["f"] == [round(first / 100, 2), 0.5]      # still the same video frame after the cut
    assert "f" not in frames[0]                                       # input untouched


def test_face_track_with_poor_alignment_or_wrong_length_is_ignored():
    frames, _, _ = isolated_sign()
    good = {"keys": ["jawOpen"], "corr": 0.9, "frames": [[0.1]] * len(frames)}
    assert "face_keys" not in C.prepare({"id": "x", "fps": 25, "frames": frames}, dict(good, corr=0.2))
    assert "face_keys" not in C.prepare({"id": "x", "fps": 25, "frames": frames}, dict(good, frames=[[0.1]] * 3))


def test_load_reads_the_face_sidecar(tmp_path):
    frames, _, _ = isolated_sign()
    (tmp_path / "poses").mkdir(); (tmp_path / "faces").mkdir()
    p = tmp_path / "poses" / "s.json"
    p.write_text(json.dumps({"id": "s", "fps": 25, "frames": frames}), encoding="utf-8")
    assert "face_keys" not in C.load(p)
    (tmp_path / "faces" / "s.json").write_text(json.dumps({"keys": ["jawOpen"], "corr": 0.95,
                                                           "frames": [[0.3]] * len(frames)}), encoding="utf-8")
    assert C.load(p)["face_keys"] == ["jawOpen"]                      # the cache notices the new sidecar
