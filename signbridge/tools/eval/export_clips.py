"""Turn a tracking run into a small sign library for the avatar stage (run.py rig): each tracked video becomes
poses/<name>.json, smoothed exactly as the server stores it (datasets.refine_frames). Reads the run, writes only
into eval_runs/lib_<run>/.

    python tools/eval/export_clips.py <run>        ->  eval_runs/lib_<run>/poses/*.json
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
import datasets  # noqa: E402

RUNS = ROOT / "eval_runs"


def main():
    run = sys.argv[1]
    src = RUNS / run / "raw"
    out = RUNS / f"lib_{run}" / "poses"
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for f in sorted(src.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        frames = d.get("frames") or []
        if not d.get("ok") or len(frames) < 8:
            continue
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", f.stem)[:80]
        clip = {"id": name, "fps": 25, "source": f"dataset:{run}", "frames": datasets.refine_frames(frames)}
        (out / f"{name}.json").write_text(json.dumps(clip, separators=(",", ":")), encoding="utf-8")
        n += 1
    print(f"{n} clips -> {out.parent}")
    print(",".join(sorted(p.stem for p in out.glob("*.json"))), file=open(out.parent / "ids.txt", "w", encoding="utf-8"))


if __name__ == "__main__":
    main()
