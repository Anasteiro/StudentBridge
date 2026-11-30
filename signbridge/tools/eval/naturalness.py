"""SA9: Natural signing metrics (timing, holds, transitions, face/NMM, rest pose) vs reference videos.

Measures what CAN be measured automatically against tracked source videos and sign recordings:
  - Sign duration (clip raw ms, SignPlayer effective played ms, ratio vs source video active/total duration)
  - Hold duration (low-velocity articulation holds at signing height, clip vs source)
  - Idle lead/tail fraction (dead air before/after the active stroke)
  - Wrist kinematics (peak speed, jerkiness / velocity reversals)
  - Inter-sign transitions (wrist jump distance in shoulder-widths across real Greek sentences)
  - Face / mouthing presence & head-motion range (degrees)

Honesty rule (principle 3, docs/PRINCIPLES.md):
  These are objective kinematic/timing metrics against reference videos — NOT a claim that signing
  "looks natural" to Deaf viewers. Final naturalness judgment belongs to a Deaf ΕΝΓ signer (SA6).

Usage (from signbridge/):
  python tools/eval/naturalness.py [--poses server/signs/poses] [--sts-track eval_runs/sts_full_track]
                                   [--sts-overlay server/signs/poses_sts_batch1] [--out report.json]
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import math
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "server"
for p in (str(SERVER), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

# Mirrors web/signplayer.js sbSignTiming() constants exactly
SB_MIN_SIGN_MS = 800.0
SB_SHORT_HOLD_MS = 150.0
SB_MIN_SPEED = 0.5
SB_SIGN_MS = 1200.0

# Hold detection: active hand wrist speed below this threshold (shoulder-widths / sec)
HOLD_SPEED_SW_S = 0.45
# Rest-height threshold: shoulder-relative wrist Y in shoulder-widths (matches avatar.js & fidelity.py: y < -1.3 = hanging rest)
REST_Y_SW = -1.30


def sb_played_ms(clip_ms: float, speed: float = 1.0, catchup_level: int = 0) -> tuple[float, float, float]:
    """Mirror of web/signplayer.js sbSignTiming(): returns (played_ms, eff_speed, extra_hold_ms)."""
    if clip_ms <= 0:
        return 0.0, speed, 0.0
    if catchup_level >= 2 or (clip_ms / speed) >= SB_MIN_SIGN_MS:
        return clip_ms / speed, speed, 0.0
    eff_speed = max(SB_MIN_SPEED, clip_ms / SB_MIN_SIGN_MS)
    return clip_ms / eff_speed + SB_SHORT_HOLD_MS, eff_speed, SB_SHORT_HOLD_MS


def source_group(clip: dict, path_name: str = "") -> str:
    """Bucket a clip by its provenance source."""
    if path_name.startswith("letter-") or str(clip.get("id", "")).startswith("letter-"):
        return "letter"
    src = str(clip.get("source") or "").lower()
    if src.startswith("dictasign"):
        return "dictasign"
    if src.startswith("dataset:"):
        return "dataset"
    if "spreadthesign" in src or "spread the sign" in src or src.startswith("sts"):
        return "sts"
    return "other"


def _dist3(a: list[float], b: list[float]) -> float:
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _wrist_tracks_from_clip(clip: dict) -> tuple[dict[str, list[list[float] | None]], float]:
    """Extract per-side shoulder-relative wrist positions (in shoulder-width units) and fps from a stored pose clip."""
    fps = float(clip.get("fps") or 25.0)
    frames = clip.get("frames") or []
    idle = set(clip.get("idle") or [])
    tracks: dict[str, list[list[float] | None]] = {"Right": [], "Left": []}
    for fr in frames:
        a = fr.get("a") or {}
        for side in ("Right", "Left"):
            if side in idle:
                tracks[side].append(None)
                continue
            arm = a.get(side)
            pt = (arm.get("t") or arm.get("w")) if isinstance(arm, dict) else None
            if isinstance(pt, (list, tuple)) and len(pt) >= 3:
                tracks[side].append([float(pt[0]), float(pt[1]), float(pt[2])])
            else:
                tracks[side].append(None)
    return tracks, fps


def _wrist_tracks_from_raw(raw_frames: list[dict], fps: float = 25.0, width: float = 1.0, height: float = 1.0) -> tuple[dict[str, list[list[float] | None]], float]:
    """Extract shoulder-relative wrist positions (in shoulder-width units) from raw tracked video frames."""
    tracks: dict[str, list[list[float] | None]] = {"Right": [], "Left": []}
    W, H = float(width or 1.0), float(height or 1.0)
    for fr in raw_frames:
        pose = fr.get("pose") or fr.get("p")
        if not pose or len(pose) < 17:
            tracks["Right"].append(None)
            tracks["Left"].append(None)
            continue
        ls, rs = pose[11], pose[12]
        if not ls or not rs:
            tracks["Right"].append(None)
            tracks["Left"].append(None)
            continue
        sw = math.hypot((ls[0] - rs[0]) * W, (ls[1] - rs[1]) * H)
        if sw < 1e-4:
            tracks["Right"].append(None)
            tracks["Left"].append(None)
            continue
        for side, s_idx, w_idx in (("Right", 12, 16), ("Left", 11, 15)):
            sp = pose[s_idx]
            wp = pose[w_idx] if w_idx < len(pose) else None
            if sp and wp and len(wp) >= 2:
                # Match clip coordinate convention: +y up, shoulder-relative in shoulder-width units
                tracks[side].append([
                    ((float(wp[0]) - float(sp[0])) * W) / sw,
                    -((float(wp[1]) - float(sp[1])) * H) / sw,
                    (((float(wp[2]) if len(wp) > 2 else 0.0) - (float(sp[2]) if len(sp) > 2 else 0.0)) * W) / sw,
                ])
            else:
                tracks[side].append(None)
    return tracks, fps


def analyze_tracks(tracks: dict[str, list[list[float] | None]], fps: float) -> dict:
    """Compute timing, hold, idle lead/tail, speed, and smoothness metrics from wrist tracks."""
    n = max((len(v) for v in tracks.values()), default=0)
    if n == 0 or fps <= 0:
        return {
            "frames": 0, "duration_ms": 0.0, "active_ms": 0.0,
            "hold_ms": 0.0, "hold_ratio": 0.0, "longest_hold_ms": 0.0,
            "idle_lead_ms": 0.0, "idle_tail_ms": 0.0, "idle_frac": 0.0,
            "speed_median_sw_s": None, "speed_p95_sw_s": None, "jerk_p95_sw_s3": None,
            "start_wrist": None, "end_wrist": None,
        }

    dt = 1.0 / fps
    frame_speeds: list[float | None] = [None] * n
    frame_active: list[bool] = [False] * n
    all_speeds: list[float] = []
    all_jerks: list[float] = []

    for side in ("Right", "Left"):
        pts = tracks[side]
        # Per-frame speed for this side
        s_vel: list[float | None] = [None] * n
        s_acc: list[float | None] = [None] * n
        for i in range(1, n):
            if pts[i] is not None and pts[i - 1] is not None:
                v = _dist3(pts[i], pts[i - 1]) / dt
                s_vel[i] = v
                all_speeds.append(v)
                if frame_speeds[i] is None or v > frame_speeds[i]:
                    frame_speeds[i] = v
        for i in range(2, n):
            if s_vel[i] is not None and s_vel[i - 1] is not None:
                s_acc[i] = (s_vel[i] - s_vel[i - 1]) / dt
        for i in range(3, n):
            if s_acc[i] is not None and s_acc[i - 1] is not None:
                all_jerks.append(abs(s_acc[i] - s_acc[i - 1]) / dt)
        for i in range(n):
            if pts[i] is not None and pts[i][1] > REST_Y_SW:
                frame_active[i] = True

    # Also treat frames with clear wrist movement as active even if low
    for i in range(n):
        if frame_speeds[i] is not None and frame_speeds[i] >= HOLD_SPEED_SW_S:
            frame_active[i] = True

    # Idle lead and tail
    first_act = next((i for i, a in enumerate(frame_active) if a), None)
    last_act = next((i for i in range(n - 1, -1, -1) if frame_active[i]), None)
    if first_act is None:
        lead_f, tail_f, active_f = n, 0, 0
    else:
        lead_f = first_act
        tail_f = n - 1 - last_act
        active_f = last_act - first_act + 1

    # Holds inside active span: frames where active hand is raised & speed < HOLD_SPEED_SW_S
    hold_f = 0
    longest_hold_f = 0
    cur_hold = 0
    if first_act is not None:
        for i in range(first_act, last_act + 1):
            sp = frame_speeds[i]
            is_hold = (sp is not None and sp < HOLD_SPEED_SW_S)
            if is_hold:
                hold_f += 1
                cur_hold += 1
                if cur_hold > longest_hold_f:
                    longest_hold_f = cur_hold
            else:
                cur_hold = 0

    def _endpoint_wrist(from_start: bool) -> dict[str, list[float]]:
        out = {}
        idxs = range(n) if from_start else range(n - 1, -1, -1)
        for side in ("Right", "Left"):
            for i in idxs:
                if tracks[side][i] is not None:
                    out[side] = tracks[side][i]
                    break
        return out

    def _pct(vals: list[float], p: float) -> float | None:
        if not vals:
            return None
        sv = sorted(vals)
        k = min(len(sv) - 1, max(0, int(round(p * (len(sv) - 1)))))
        return round(sv[k], 3)

    dur_ms = 1000.0 * n / fps
    active_ms = 1000.0 * active_f / fps
    hold_ms = 1000.0 * hold_f / fps
    return {
        "frames": n,
        "duration_ms": round(dur_ms, 1),
        "active_ms": round(active_ms, 1),
        "hold_ms": round(hold_ms, 1),
        "hold_ratio": round(hold_f / max(active_f, 1), 3),
        "longest_hold_ms": round(1000.0 * longest_hold_f / fps, 1),
        "idle_lead_ms": round(1000.0 * lead_f / fps, 1),
        "idle_tail_ms": round(1000.0 * tail_f / fps, 1),
        "idle_frac": round((lead_f + tail_f) / max(n, 1), 3),
        "speed_median_sw_s": round(statistics.median(all_speeds), 3) if all_speeds else None,
        "speed_p95_sw_s": _pct(all_speeds, 0.95),
        "jerk_p95_sw_s3": _pct(all_jerks, 0.95),
        "start_wrist": _endpoint_wrist(True),
        "end_wrist": _endpoint_wrist(False),
    }


def analyze_face(clip: dict) -> dict:
    """Measure face/head/mouthing channel presence and range in a pose clip."""
    frames = clip.get("frames") or []
    face_frames = 0
    mouth_vals: list[float] = []
    head_yaws: list[float] = []
    head_pitches: list[float] = []
    for fr in frames:
        f = fr.get("e") or fr.get("f")
        if isinstance(f, dict) and f:
            if any(isinstance(v, (int, float)) and abs(float(v)) > 1e-4 for v in f.values()):
                face_frames += 1
            for mk in ("mouth", "jawOpen", "aa", "oh", "ee", "ih", "ou"):
                if mk in f and isinstance(f[mk], (int, float)):
                    mouth_vals.append(float(f[mk]))
        b = fr.get("b") or {}
        hd = b.get("head") or b.get("neck")
        if isinstance(hd, (list, tuple)) and len(hd) >= 2:
            head_pitches.append(math.degrees(float(hd[0])))
            head_yaws.append(math.degrees(float(hd[1])))
        else:
            q = (fr.get("q") or {}).get("neck")
            if isinstance(q, (list, tuple)) and len(q) == 4:
                # Approximate yaw/pitch from unit quaternion [x, y, z, w]
                qx, qy, qz, qw = [float(x) for x in q]
                sinp = max(-1.0, min(1.0, 2.0 * (qw * qx + qy * qz)))
                head_pitches.append(math.degrees(math.asin(sinp)))
                head_yaws.append(math.degrees(math.atan2(2.0 * (qw * qy - qz * qx), 1.0 - 2.0 * (qx * qx + qy * qy))))
    return {
        "has_face": face_frames > 0,
        "face_frame_frac": round(face_frames / max(len(frames), 1), 3),
        "mouth_range": round(max(mouth_vals) - min(mouth_vals), 3) if len(mouth_vals) >= 2 else 0.0,
        "head_yaw_range_deg": round(max(head_yaws) - min(head_yaws), 2) if len(head_yaws) >= 2 else 0.0,
        "head_pitch_range_deg": round(max(head_pitches) - min(head_pitches), 2) if len(head_pitches) >= 2 else 0.0,
    }


def analyze_clip(clip: dict, path_name: str = "", raw_frames: list[dict] | None = None,
                 raw_width: float = 1.0, raw_height: float = 1.0) -> dict:
    """Full SA9 naturalness profile for one pose clip (optionally compared to its raw tracked video)."""
    tracks, fps = _wrist_tracks_from_clip(clip)
    kin = analyze_tracks(tracks, fps)
    played_ms, eff_speed, extra_hold = sb_played_ms(kin["duration_ms"])
    face = analyze_face(clip)
    out = {
        "id": clip.get("id") or Path(path_name).stem,
        "gloss": clip.get("gloss") or "",
        "source_group": source_group(clip, path_name),
        "fps": fps,
        "clip_ms": kin["duration_ms"],
        "played_ms": round(played_ms, 1),
        "stretched_by_player": eff_speed < 0.999,
        "extra_hold_ms": extra_hold,
        **kin,
        **face,
    }
    if raw_frames:
        r_tracks, r_fps = _wrist_tracks_from_raw(raw_frames, fps=fps, width=raw_width, height=raw_height)
        r_kin = analyze_tracks(r_tracks, r_fps)
        out["src_duration_ms"] = r_kin["duration_ms"]
        out["src_active_ms"] = r_kin["active_ms"]
        out["src_hold_ms"] = r_kin["hold_ms"]
        out["src_speed_p95_sw_s"] = r_kin["speed_p95_sw_s"]
        out["dur_ratio_clip_to_src_active"] = (
            round(kin["duration_ms"] / r_kin["active_ms"], 3) if r_kin["active_ms"] > 100 else None
        )
        out["dur_ratio_played_to_src_active"] = (
            round(played_ms / r_kin["active_ms"], 3) if r_kin["active_ms"] > 100 else None
        )
        out["hold_diff_ms"] = round(kin["hold_ms"] - r_kin["hold_ms"], 1)
    return out


def _transition_stats(jumps: list[float], mode: str) -> dict:
    """Compute peak inter-sign wrist speeds (sw/s) under old (0.52s linear cap) vs SA9 speed-bounded transitionDuration."""
    speeds = []
    large_speeds = []
    for d in jumps:
        if mode == "before":
            dur = min(0.52, max(0.12, 0.12 + 0.28 * d))
        else:
            dur = min(0.68, max(0.12, 0.12 + 0.28 * d, (1.875 * d) / 3.2))
        v_peak = (1.875 * d) / dur
        speeds.append(v_peak)
        if d > 1.2:
            large_speeds.append(v_peak)
    sv = sorted(speeds)
    p95 = sv[min(len(sv) - 1, int(round(0.95 * (len(sv) - 1))))]
    return {
        "peak_speed_median_sw_s": round(statistics.median(speeds), 3),
        "peak_speed_p95_sw_s": round(p95, 3),
        "peak_speed_max_sw_s": round(max(speeds), 3),
        "fast_whip_gt4_pct": round(100.0 * sum(1 for v in speeds if v > 4.0) / len(speeds), 1),
        "large_jump_peak_speed_median_sw_s": round(statistics.median(large_speeds), 3) if large_speeds else None,
    }


def analyze_sentence_transitions(lib, clip_cache: dict[str, dict], sentences: list[str]) -> dict:
    """Measure inter-sign wrist jump distances (shoulder-widths) and transition speeds across consecutive signs."""
    jumps: list[float] = []
    pairs_checked = 0
    for text in sentences:
        toks = [t for t in lib.match(text) if t.get("type") == "sign" and t.get("pose")]
        prev = None
        for t in toks:
            sid = t.get("id")
            cur = clip_cache.get(sid)
            if prev is not None and cur is not None:
                ew = prev.get("end_wrist") or {}
                sw = cur.get("start_wrist") or {}
                side_d = [_dist3(ew[s], sw[s]) for s in ("Right", "Left") if s in ew and s in sw]
                if side_d:
                    jumps.append(max(side_d))
                    pairs_checked += 1
            prev = cur
    if not jumps:
        return {"pairs": 0, "jump_median_sw": None, "jump_p95_sw": None, "large_jump_pct": None}
    sv = sorted(jumps)
    p95 = sv[min(len(sv) - 1, int(round(0.95 * (len(sv) - 1))))]
    return {
        "pairs": pairs_checked,
        "jump_median_sw": round(statistics.median(jumps), 3),
        "jump_p95_sw": round(p95, 3),
        "large_jump_pct": round(100.0 * sum(1 for j in jumps if j > 1.2) / len(jumps), 1),
        "kinematics_before": _transition_stats(jumps, "before"),
        "kinematics_after": _transition_stats(jumps, "after"),
    }


def summarise_rows(rows: list[dict]) -> dict:
    def _med(vals):
        v = [x for x in vals if x is not None]
        return round(statistics.median(v), 3) if v else None

    def _agg(sub: list[dict]) -> dict:
        n = len(sub)
        if n == 0:
            return {"count": 0}
        ratios = [r.get("dur_ratio_played_to_src_active") for r in sub if r.get("dur_ratio_played_to_src_active") is not None]
        return {
            "count": n,
            "clip_ms_median": _med([r["clip_ms"] for r in sub]),
            "played_ms_median": _med([r["played_ms"] for r in sub]),
            "stretched_pct": round(100.0 * sum(1 for r in sub if r["stretched_by_player"]) / n, 1),
            "in_450_2000ms_pct": round(100.0 * sum(1 for r in sub if 450.0 <= r["clip_ms"] <= 2000.0) / n, 1),
            "too_short_lt400ms_pct": round(100.0 * sum(1 for r in sub if r["clip_ms"] < 400.0) / n, 1),
            "too_long_gt3000ms_pct": round(100.0 * sum(1 for r in sub if r["clip_ms"] > 3000.0) / n, 1),
            "hold_ms_median": _med([r["hold_ms"] for r in sub]),
            "hold_ratio_median": _med([r["hold_ratio"] for r in sub]),
            "zero_hold_pct": round(100.0 * sum(1 for r in sub if r["hold_ms"] < 80.0) / n, 1),
            "idle_frac_median": _med([r["idle_frac"] for r in sub]),
            "heavy_idle_gt40pct": round(100.0 * sum(1 for r in sub if r["idle_frac"] > 0.40) / n, 1),
            "speed_p95_median_sw_s": _med([r["speed_p95_sw_s"] for r in sub]),
            "has_face_pct": round(100.0 * sum(1 for r in sub if r["has_face"]) / n, 1),
            "head_yaw_range_median_deg": _med([r["head_yaw_range_deg"] for r in sub]),
            "vs_src_count": len(ratios),
            "src_active_ms_median": _med([r.get("src_active_ms") for r in sub]),
            "dur_ratio_played_to_src_active_median": _med(ratios),
            "dur_ratio_within_25pct": round(100.0 * sum(1 for x in ratios if 0.75 <= x <= 1.25) / len(ratios), 1) if ratios else None,
            "hold_diff_ms_median": _med([r.get("hold_diff_ms") for r in sub]),
        }

    by_src = {}
    for g in sorted({r["source_group"] for r in rows}):
        by_src[g] = _agg([r for r in rows if r["source_group"] == g])
    return {"overall": _agg(rows), "by_source": by_src}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SA9 natural signing metrics vs reference videos.")
    ap.add_argument("--poses", default=str(SERVER / "signs" / "poses"), help="Primary poses directory")
    ap.add_argument("--extra-poses", nargs="*", default=[], help="Optional overlay pose directories (e.g. STS batches)")
    ap.add_argument("--raw-dirs", nargs="*", default=[], help="Optional eval_runs/*/raw directories with source tracks")
    ap.add_argument("--library", default=str(SERVER / "signs" / "library.json"))
    ap.add_argument("--grammar-set", default=str(HERE / "grammar_set.json"))
    ap.add_argument("--out", default="", help="Optional JSON report path")
    a = ap.parse_args(argv)

    # Index available source raw tracks by stem
    raw_map: dict[str, Path] = {}
    for rd in a.raw_dirs:
        rp = Path(rd)
        if rp.is_dir():
            for f in rp.glob("*.json"):
                raw_map.setdefault(f.stem, f)

    rows: list[dict] = []
    clip_cache: dict[str, dict] = {}
    pose_dirs = [Path(a.poses)] + [Path(ep) for ep in a.extra_poses]
    seen_ids: set[str] = set()
    for pd in pose_dirs:
        if not pd.is_dir():
            continue
        for pf in sorted(pd.glob("*.json")):
            if pf.stem in seen_ids:
                continue
            try:
                clip = json.loads(pf.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if not isinstance(clip, dict) or not clip.get("frames"):
                continue
            raw_frames = None
            raw_w, raw_h = 1.0, 1.0
            rp = raw_map.get(pf.stem)
            if rp is not None:
                try:
                    rd = json.loads(rp.read_text(encoding="utf-8"))
                    if rd.get("ok") and (rd.get("raws") or rd.get("frames")):
                        raw_frames = rd.get("raws") or rd.get("frames")
                        raw_w = float(rd.get("width") or 1.0)
                        raw_h = float(rd.get("height") or 1.0)
                except (OSError, ValueError):
                    pass
            row = analyze_clip(clip, pf.name, raw_frames=raw_frames, raw_width=raw_w, raw_height=raw_h)
            rows.append(row)
            seen_ids.add(pf.stem)
            clip_cache[row["id"]] = row

    summary = summarise_rows(rows)

    transitions = None
    lib_p = Path(a.library)
    gset_p = Path(a.grammar_set)
    if lib_p.exists() and gset_p.exists():
        import os
        os.environ["LLM"] = "off"
        import matcher
        lib = matcher.SignLibrary(lib_p)
        sents = [s["text"] for s in json.loads(gset_p.read_text(encoding="utf-8")).get("sentences", [])]
        transitions = analyze_sentence_transitions(lib, clip_cache, sents)

    report = {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "note": "SA9 objective timing/hold/transition/face metrics. Final naturalness judgment requires a Deaf ΕΝΓ signer (SA6).",
        **summary,
        "transitions_sa8_sentences": transitions,
        "rows": [{k: v for k, v in r.items() if k not in ("start_wrist", "end_wrist")} for r in rows],
    }

    ov = summary["overall"]
    print(
        f"SA9 Naturalness (n={ov['count']}): clip_med={ov['clip_ms_median']}ms, played_med={ov['played_ms_median']}ms "
        f"(stretched={ov['stretched_pct']}%), hold_med={ov['hold_ms_median']}ms (zero_hold={ov['zero_hold_pct']}%), "
        f"idle_med={ov['idle_frac_median']}, face={ov['has_face_pct']}%"
    )
    for src, st in summary["by_source"].items():
        extra = ""
        if st.get("vs_src_count"):
            extra = (
                f" | vs_src(n={st['vs_src_count']}): src_act={st['src_active_ms_median']}ms, "
                f"ratio={st['dur_ratio_played_to_src_active_median']} (±25%={st['dur_ratio_within_25pct']}%), "
                f"hold_diff={st['hold_diff_ms_median']}ms"
            )
        print(
            f"  {src:10s} n={st['count']:4d}  clip={st['clip_ms_median']:6.1f}ms  played={st['played_ms_median']:6.1f}ms  "
            f"hold={st['hold_ms_median']:5.1f}ms (0h={st['zero_hold_pct']:4.1f}%)  idle={st['idle_frac_median']:.3f}  "
            f"face={st['has_face_pct']:5.1f}%{extra}"
        )
    if transitions:
        print(
            f"  Transitions (SA8 sentences, {transitions['pairs']} pairs): "
            f"jump_med={transitions['jump_median_sw']} sw, p95={transitions['jump_p95_sw']} sw, >1.2sw={transitions['large_jump_pct']}%"
        )
        kb, ka = transitions.get("kinematics_before"), transitions.get("kinematics_after")
        if kb and ka:
            print(
                f"    peak speed before -> after: med {kb['peak_speed_median_sw_s']}->{ka['peak_speed_median_sw_s']} sw/s, "
                f"p95 {kb['peak_speed_p95_sw_s']}->{ka['peak_speed_p95_sw_s']} sw/s, "
                f"max {kb['peak_speed_max_sw_s']}->{ka['peak_speed_max_sw_s']} sw/s, "
                f"whips(>4 sw/s) {kb['fast_whip_gt4_pct']}%->{ka['fast_whip_gt4_pct']}%, "
                f"large-jump(>1.2sw) med {kb['large_jump_peak_speed_median_sw_s']}->{ka['large_jump_peak_speed_median_sw_s']} sw/s"
            )

    if a.out:
        op = Path(a.out)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
