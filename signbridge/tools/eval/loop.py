"""Closed loop, step 2: track the avatar pictures of a `render` run with the tracking replica, compare with truth.

    python tools/eval/run.py render --library server/signs --sample 30 --run loop_render
    python tools/eval/loop.py loop_render --model-dir <folder with the .task files>     (Python MediaPipe replica)
  or, to use the browser tracking with any tracker (RTMW-x, WiLoR):
    python tools/eval/loop.py videos loop_render                      -> eval_runs/subset_loop_render_videos.json
    python tools/eval/run.py track --subset eval_runs/subset_loop_render_videos.json --run loop_trk [--rtmw --wilor]
    python tools/eval/loop.py combine loop_render loop_trk             -> eval_runs/loop_trk_loop/metrics

The truth is the rendered avatar's own joints in each picture, so this measures, with a known answer, what the
tracking + conversion steps do to a motion: hand found or lost, left/right kept or swapped, wrist position,
palm direction and finger directions. The pictures are of a cartoon character, not a person: detection rates
here say nothing about real video, but the GEOMETRY errors (depth, mirroring, scaling, hand assignment) are the
same code path real videos go through.
"""
import base64
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "server"))


def videos(render_run: str):
    """Write each rendered clip as a video + a subset file, so the NORMAL tracking job (browser, any tracker) can
    track it exactly as it tracks real videos."""
    import run as R
    import variants as V
    from serve import safe_name
    src = R.RUNS / render_run
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    out = R.RUNS / "variants" / f"{render_run}_videos"
    out.mkdir(parents=True, exist_ok=True)
    vids = []
    for it in job["items"]:
        p = src / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if not rec.get("ok") or not rec.get("shots"):
            continue
        dst = out / (safe_name(it["id"])[:-5] + ".mp4")
        if not dst.exists():
            imgs = [cv2.imdecode(np.frombuffer(base64.b64decode(s.split(",", 1)[1]), np.uint8), cv2.IMREAD_COLOR) for s in rec["shots"]]
            V.encode(imgs, dst, 25, "12")
        vids.append({"id": it["id"], "path": str(dst.resolve()), "kind": "video", "split": "dev", "label": it["id"]})
    sub = R.RUNS / f"subset_{render_run}_videos.json"
    sub.write_text(json.dumps({"version": f"{render_run}-videos", "videos": vids}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(vids)} rendered clips as videos -> {sub}")


def combine(render_run: str, track_run: str):
    """Loop records from a render run (truth) and a normal tracking run of its videos (reconstruction)."""
    import run as R
    import metrics
    from serve import safe_name, atomic_write
    src, trk = R.RUNS / render_run, R.RUNS / track_run
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    tj = json.loads((trk / "job.json").read_text(encoding="utf-8"))
    dst = R.RUNS / f"{track_run}_loop"
    R.write_job(dst, "loop", dict(job["config"], tracked_by=track_run, tracker_config=tj["config"]), job["items"])
    for it in job["items"]:
        a, b = src / "raw" / safe_name(it["id"]), trk / "raw" / safe_name(it["id"])
        if not a.exists() or not b.exists():
            continue
        ra, rb = json.loads(a.read_text(encoding="utf-8")), json.loads(b.read_text(encoding="utf-8"))
        if not ra.get("ok") or not rb.get("ok"):
            continue
        n = min(len(ra["truth"]), len(rb["frames"]))
        rec = {"ok": True, "frames": rb["frames"][:n], "truth": ra["truth"][:n], "geometry": ra["geometry"],
               "flags": rb["flags"][:n], "raws": rb.get("raws", [])[:n], "size": ra["size"], "camera": ra["camera"],
               "tracker": rb.get("tracker"), "width": rb.get("width"), "height": rb.get("height")}
        atomic_write(dst / "raw" / safe_name(it["id"]), json.dumps(rec, separators=(",", ":")).encode())
    metrics.summarise(dst)


def main():
    import argparse
    if len(sys.argv) > 2 and sys.argv[1] == "videos":
        return videos(sys.argv[2])
    if len(sys.argv) > 3 and sys.argv[1] == "combine":
        return combine(sys.argv[2], sys.argv[3])
    import run as R
    import track_py as T
    import metrics
    from serve import safe_name, atomic_write
    ap = argparse.ArgumentParser()
    ap.add_argument("render_run")
    ap.add_argument("--model-dir", required=True)
    a = ap.parse_args()
    src = R.RUNS / a.render_run
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    dst = R.RUNS / (a.render_run + "_tracked")
    R.write_job(dst, "loop", dict(job["config"], engine="python-replica", rendered_by=a.render_run), job["items"])
    rig = T.Rig()
    try:
        for it in job["items"]:
            out = dst / "raw" / safe_name(it["id"])
            p = src / "raw" / safe_name(it["id"])
            if out.exists() or not p.exists():
                continue
            rec = json.loads(p.read_text(encoding="utf-8"))
            if not rec.get("ok"):
                atomic_write(out, json.dumps(rec).encode())
                continue
            tracker = T.Tracker(Path(a.model_dir))
            frames, flags, raws = [], [], []
            ts = 0
            for shot in rec["shots"]:
                buf = np.frombuffer(base64.b64decode(shot.split(",", 1)[1]), np.uint8)
                rgb = cv2.cvtColor(cv2.imdecode(buf, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB)[:, ::-1]   # mirrored, as the feeder
                H, W = rgb.shape[:2]
                ts += 40
                p_ = tracker.pose.detect_for_video(tracker.img(rgb), ts)
                hands, _ = tracker.hands(rgb, ts)
                pose = [[q.x, q.y, q.z, q.visibility] for q in p_.pose_landmarks[0]] if p_.pose_landmarks else None
                world = [[q.x, q.y, q.z] for q in p_.pose_world_landmarks[0]] if p_.pose_world_landmarks else None
                o = rig.solve({"pose": pose, "poseWorld": world, "hands": [[list(x) for x in h] for h in hands],
                               "width": W, "height": H, "mirrored": True})
                frames.append(o["frame"])
                flags.append(bool(o["right"] or o["left"]))
                rnd = lambda arr: [[round(float(v), 4) for v in row] for row in arr] if arr else None  # noqa: E731
                raws.append({"pose": rnd(pose), "poseWorld": rnd(world), "hands": [{"lm": rnd(h)} for h in hands],
                             "right": rnd(o["right"]), "left": rnd(o["left"])})
            res = {"ok": True, "frames": frames, "flags": flags, "raws": raws, "truth": rec["truth"], "width": W, "height": H,
                   "geometry": rec["geometry"], "size": rec["size"], "camera": rec["camera"]}
            atomic_write(out, json.dumps(res, separators=(",", ":")).encode())
            print(f"  {it['id']}: {len(frames)} pictures", flush=True)
    finally:
        rig.close()
    metrics.summarise(dst)


if __name__ == "__main__":
    main()
