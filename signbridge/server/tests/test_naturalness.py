"""Tests for SA9 naturalness metrics (tools/eval/naturalness.py) — fully data-independent."""
import sys
from pathlib import Path

TOOLS_EVAL = Path(__file__).resolve().parents[2] / "tools" / "eval"
if str(TOOLS_EVAL) not in sys.path:
    sys.path.insert(0, str(TOOLS_EVAL))

import naturalness as N  # noqa: E402


def _make_clip(n_frames=30, fps=25, hold_frames=10, idle_lead=0, idle_tail=0, with_face=True, source="dataset:test"):
    frames = []
    for i in range(n_frames):
        if i < idle_lead or i >= n_frames - idle_tail:
            w = [0.2, -1.6, 0.1]
        elif i < idle_lead + hold_frames:
            w = [0.1, -0.3, 0.4]  # stationary hold at chest height
        else:
            t = (i - idle_lead - hold_frames) / max(1, n_frames - idle_lead - idle_tail - hold_frames)
            w = [0.1 + 0.5 * t, -0.3 + 0.2 * t, 0.4]
        fr = {"a": {"Right": {"t": w}}, "b": {"head": [0.05 * (i % 4), 0.1 * (i % 3), 0.0]}}
        if with_face:
            fr["e"] = {"aa": 0.1 + 0.2 * (i % 2)}
        frames.append(fr)
    return {"id": "synth-1", "gloss": "TEST", "fps": fps, "source": source, "frames": frames}


def test_sb_played_ms_stretches_short_clips_only_below_800ms():
    p_short, sp, hold = N.sb_played_ms(400.0)
    assert sp == 0.5 and hold == 150.0 and p_short == 950.0
    p_norm, sp2, hold2 = N.sb_played_ms(1200.0)
    assert sp2 == 1.0 and hold2 == 0.0 and p_norm == 1200.0
    # At catchup level 2, no slowing or extra hold
    p_fast, sp3, hold3 = N.sb_played_ms(400.0, speed=1.6, catchup_level=2)
    assert hold3 == 0.0 and p_fast == 250.0


def test_analyze_clip_detects_holds_idle_tails_and_face():
    clean = N.analyze_clip(_make_clip(n_frames=30, fps=25, hold_frames=10, idle_lead=0, idle_tail=0, with_face=True))
    assert clean["clip_ms"] == 1200.0
    assert not clean["stretched_by_player"]
    assert clean["hold_ms"] >= 320.0
    assert clean["idle_frac"] == 0.0
    assert clean["has_face"] is True and clean["mouth_range"] > 0

    padded = N.analyze_clip(_make_clip(n_frames=40, fps=25, hold_frames=5, idle_lead=10, idle_tail=10, with_face=False))
    assert padded["idle_frac"] >= 0.45
    assert padded["has_face"] is False


def test_source_video_comparison_ratio():
    clip = _make_clip(n_frames=25, fps=25, hold_frames=8)
    # Build matching raw frames with shoulders (11,12) and right wrist (16)
    raw_frames = []
    for i in range(35):
        pose = [[0.0, 0.0, 0.0]] * 17
        pose[11] = [0.6, 0.4, 0.0]
        pose[12] = [0.4, 0.4, 0.0]
        pose[15] = [0.45, 0.80, 0.0]  # left wrist at rest (-(0.80-0.4)/0.2 = -2.0 < -1.3)
        if i < 5 or i >= 30:
            pose[16] = [0.55, 0.80, 0.0]  # below rest threshold
        else:
            pose[16] = [0.52, 0.42, 0.0]  # active signing height
        raw_frames.append({"p": pose})
    res = N.analyze_clip(clip, raw_frames=raw_frames)
    assert res["src_duration_ms"] == 1400.0
    assert 960.0 <= res["src_active_ms"] <= 1080.0
    assert 0.90 <= res["dur_ratio_clip_to_src_active"] <= 1.05
    assert 0.90 <= res["dur_ratio_played_to_src_active"] <= 1.05


def test_summarise_rows_groups_by_source():
    r1 = N.analyze_clip(_make_clip(source="dataset:gsl"))
    r2 = N.analyze_clip(_make_clip(source="dictasign:v1", with_face=False))
    r3 = N.analyze_clip(_make_clip(source="Spread the Sign (team-internal)"))
    s = N.summarise_rows([r1, r2, r3])
    assert s["overall"]["count"] == 3
    assert set(s["by_source"].keys()) == {"dataset", "dictasign", "sts"}
