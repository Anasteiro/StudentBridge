"""Fast-speech stress test for the catch-up ladder (task 13).

Replays a Greek lecture transcript at escalating speaking speeds (140, 180, 220, 260 WPM) through
the exact catch-up policy (`tools/catchup.py` / `web/signplayer.js`) and records:
  - what ladder level handled each token (L0 relaxed / L1 hurry / L2 caption / trim-to-caption)
  - delay distribution (median / p90 / worst)
  - share signed / spelled / inline-captioned / trim-captioned / dropped content words (target: 0.0%)
  - per-segment visibility trace at fast speed (220 WPM)

Usage:
    python tools/fast_speech_eval.py
    python tools/fast_speech_eval.py --srt ../platform/samples/διάλεξη_7_γράφοι.vtt
"""
from __future__ import annotations

import argparse
import os
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(HERE))

import catchup as cu  # noqa: E402
import matcher  # noqa: E402


def trace_fast_speech(segments: list) -> dict:
    """Run NewRule with per-step and per-segment ladder instrumentation."""
    rule = cu.NewRule()
    out = []
    queue = []
    clock = 0.0
    i = 0
    level_counts = {0: 0, 1: 0, 2: 0, "trim_caption": 0}
    seg_trace = {}

    for idx, (arr, said, toks) in enumerate(segments):
        seg_trace[idx] = {
            "seg": idx,
            "arrival_s": round(arr / 1000.0, 1),
            "words_in": sum(len(t["word"].split()) for t in toks),
            "levels": set(),
            "signed": 0,
            "spelled": 0,
            "caption": 0,
            "condensed": 0,
            "trim_caption": 0,
            "dropped": 0,
            "max_lag_s": 0.0,
        }

    while i < len(segments) or queue:
        if not queue:
            clock = max(clock, segments[i][0])
        while i < len(segments) and segments[i][0] <= clock:
            arrival, said, toks = segments[i]
            toks = [dict(t, seg=i, said=said) for t in toks]
            queue, gone = rule.push(queue, toks)
            for t in gone:
                w = len(t["word"].split())
                out.append(("catchup_caption", t, clock - t["said"]))
                level_counts["trim_caption"] += w
                tr = seg_trace[t["seg"]]
                tr["trim_caption"] += w
                tr["levels"].add("trim→cap")
            i += 1
        if not queue:
            continue
        cur_lag = cu.lag(queue)
        step = cu.step_for(cur_lag)
        lvl = step["level"]
        item, ms, how = rule.next(queue)
        if isinstance(item, list):
            queue = queue[len(item):]
            for t in item:
                w = len(t["word"].split())
                kind = "condensed" if t.get("condensed") else how or "caption"
                out.append((kind, t, clock - t["said"]))
                level_counts[lvl] += w
                tr = seg_trace[t["seg"]]
                tr["condensed" if kind == "condensed" else "caption"] += w
                tr["levels"].add(f"L{lvl}")
                tr["max_lag_s"] = max(tr["max_lag_s"], round(cur_lag / 1000.0, 1))
            clock += ms
            continue
        t = item
        queue = queue[1:]
        kind = ("condensed" if t.get("condensed") else how) or (
            "caption" if t.get("type") == "caption" else "spelled" if cu.spelled(t) else "signed")
        w = len(t["word"].split())
        out.append((kind, t, clock - t["said"]))
        level_counts[lvl] += w
        tr = seg_trace[t["seg"]]
        tr[kind] += w
        tr["levels"].add(f"L{lvl}")
        tr["max_lag_s"] = max(tr["max_lag_s"], round(cur_lag / 1000.0, 1))
        clock += ms

    words = lambda *ks: sum(len(t["word"].split()) for kind, t, _ in out if kind in ks)
    total = sum(len(t["word"].split()) for _, t, _ in out) or 1
    delays = sorted(d / 1000.0 for _, _, d in out if d is not None)
    p90 = delays[int(0.9 * (len(delays) - 1))] if delays else 0.0
    trace_rows = []
    for idx in sorted(seg_trace):
        tr = dict(seg_trace[idx])
        tr["levels"] = "+".join(sorted(tr["levels"])) or "—"
        visible = tr["signed"] + tr["spelled"] + tr["caption"] + tr["condensed"] + tr["trim_caption"]
        tr["visible_pct"] = round(100.0 * visible / max(1, tr["words_in"]), 1)
        trace_rows.append(tr)

    return {
        "total_words": total,
        "median_s": round(statistics.median(delays), 1) if delays else 0.0,
        "p90_s": round(p90, 1),
        "worst_s": round(delays[-1], 1) if delays else 0.0,
        "signed_pct": round(100.0 * words("signed") / total, 1),
        "spelled_pct": round(100.0 * words("spelled") / total, 1),
        "caption_pct": round(100.0 * words("caption") / total, 1),
        "trim_caption_pct": round(100.0 * words("catchup_caption") / total, 1),
        "condensed_pct": round(100.0 * words("condensed") / total, 1),
        # of the signs the server marked key (negation, question word, number, lecture term) that have a recording:
        # how many were actually signed
        "key_signed_pct": round(100.0 * sum(1 for k, t, _ in out if t.get("key") and k == "signed")
                                / max(1, sum(1 for _, t, _ in out if t.get("key") and cu.is_signed(t))), 1),
        "dropped_content_pct": round(100.0 * words("dropped") / total, 1),
        "levels_pct": {k: round(100.0 * v / total, 1) for k, v in level_counts.items()},
        "segments": trace_rows,
    }


def evaluate_rates(lib, text: str, rates=(140, 180, 220, 260), asr_delay=cu.ASR_DELAY_MS) -> list[dict]:
    results = []
    for wpm in rates:
        cues = cu.from_text(text, wpm=wpm)
        segs = cu.segments(lib, cues, asr_delay=asr_delay)
        res = trace_fast_speech(segs)
        res["wpm"] = wpm
        res["pieces"] = len(segs)
        res["speech_s"] = round(cues[-1][1] / 1000.0, 1) if cues else 0.0
        results.append(res)
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--srt", default=str(ROOT.parent / "platform" / "samples" / "διάλεξη_7_γράφοι.vtt"))
    a = ap.parse_args()
    cues = cu.from_srt(a.srt)
    text = " ".join(c[2] for c in cues)
    lib = matcher.SignLibrary()
    results = evaluate_rates(lib, text)
    print(f"Fast-speech ladder sweep on {os.path.basename(a.srt)} ({len(text.split())} words)\n")
    print("| WPM | Speech | Median | p90 | Worst | Signed | Key signed | Spelled | Inline cap | Condensed | Trim cap | Dropped content | L0 | L1 | L2 | Trim→cap |")
    print("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in results:
        lv = r["levels_pct"]
        print(f"| {r['wpm']} | {r['speech_s']} s | {r['median_s']} s | {r['p90_s']} s | {r['worst_s']} s | "
              f"{r['signed_pct']}% | {r['key_signed_pct']}% | {r['spelled_pct']}% | {r['caption_pct']}% | "
              f"{r['condensed_pct']}% | {r['trim_caption_pct']}% | "
              f"**{r['dropped_content_pct']}%** | {lv[0]}% | {lv[1]}% | {lv[2]}% | {lv['trim_caption']}% |")
    fast = next(r for r in results if r["wpm"] == 220)
    print("\nPer-segment trace at 220 WPM (first 15 segments):")
    print("| Seg | Arr | Words | Ladder steps | Max lag | Signed | Spelled | Inline cap | Trim cap | Visible |")
    print("|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|")
    for tr in fast["segments"][:15]:
        print(f"| {tr['seg']} | {tr['arrival_s']} s | {tr['words_in']} | {tr['levels']} | {tr['max_lag_s']} s | "
              f"{tr['signed']} | {tr['spelled']} | {tr['caption']} | {tr['trim_caption']} | {tr['visible_pct']}% |")


if __name__ == "__main__":
    main()
