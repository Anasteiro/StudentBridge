"""Summary of a feeder trial run (trial.bat): speed, disk, how many takes got a source layer, and how the
finalized clips were made (3D lift or not, and why). Reads only.

    python tools/trial_report.py [project folder]      (default: the folder this file is in, one level up)
"""
import json
import statistics as st
import sys
from collections import Counter
from pathlib import Path


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
    data = root / "server" / "feeder_data"
    out = {"project": str(root)}
    state = json.loads((data / "state.json").read_text(encoding="utf-8")) if (data / "state.json").exists() else {"done": {}}
    done = list(state.get("done", {}).values())
    out["videos_processed"] = len(done)
    out["usable_takes"] = sum(1 for e in done if e.get("file"))
    out["with_source_layer"] = sum(1 for e in done if e.get("source_layer"))
    out["trackers"] = dict(Counter(e.get("tracker", "?") for e in done))
    times = sorted(e["at"] for e in done if e.get("at"))
    if len(times) >= 3:
        gaps = [b - a for a, b in zip(times, times[1:]) if b - a < 600]       # a pause over 10 min is not work
        out["seconds_per_video_median"] = round(st.median(gaps), 1)
        out["estimate_hours_for_9761"] = round(st.median(gaps) * 9761 / 3600, 1)
    frames = [e.get("frames", 0) for e in done if e.get("file")]
    if frames:
        out["frames_per_take_median"] = st.median(frames)
    takes = data / "takes"
    if takes.exists():
        src = list(takes.glob("*/*.src.json"))
        tk = [p for p in takes.glob("*/*.json") if not p.name.endswith(".src.json")]
        out["disk_mb"] = {"takes": round(sum(p.stat().st_size for p in tk) / 2**20, 1),
                          "source_layers": round(sum(p.stat().st_size for p in src) / 2**20, 1)}
        if src:
            out["estimate_source_gb_for_9761"] = round(sum(p.stat().st_size for p in src) / len(src) * 9761 / 2**30, 2)
    # finalized clips made by the feeder, and how their arms were made
    poses = root / "server" / "signs" / "poses"
    models, reasons, lens = Counter(), Counter(), []
    for p in poses.glob("*.json") if poses.exists() else []:
        try:
            c = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if c.get("created") != "feeder" or "arm_model" not in c:
            continue
        m = c["arm_model"]
        models[m.get("method")] += 1
        if m.get("reason"):
            reasons[m["reason"]] += 1
        if m.get("L_upper"):
            lens.append((m["L_upper"], m["L_fore"]))
    out["finalized_clips_by_arm_model"] = dict(models)
    out["not_lifted_because"] = dict(reasons)
    if lens:
        out["bone_lengths_median"] = {"upper": round(st.median(a for a, _ in lens), 3),
                                      "fore": round(st.median(b for _, b in lens), 3)}
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
