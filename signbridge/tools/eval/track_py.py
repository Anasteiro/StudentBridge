"""A Python replica of the feeder's tracking, for machines where the browser path is too slow (no GPU).

It follows avatar-src/feeder.js + handtrack.js step by step with the SAME model files and settings:
  * frames taken at 1/25 s steps (the frame on screen at that time), mirrored before tracking;
  * MediaPipe Pose (heavy) in VIDEO mode; MediaPipe Hands in IMAGE mode (the feeder's batch mode), 2 hands,
    confidences 0.3;
  * a hand smaller than 38 % of the picture height gets a second look on a 384 px zoomed crop;
  * no hand found: look again where the last hand was (within 700 ms), else every 3rd frame in the centre;
  * the rig frame is made by the PRODUCTION solveRig/assignHands (bundled for Node: rig_node.mjs).
Not replicated: RTMPose-hand fusion, RTMW-x, WiLoR and the face (they need models this replica does not load);
runs that use them must go through the browser page (run.py track). How close the replica is to the browser
is MEASURED, not assumed: tools/eval/parity.py compares both on the same video.

    python tools/eval/track_py.py --subset eval_runs/subset_v1.json --run baseline_track_py --model-dir models/
"""
import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))

SMALL = 0.38
CROP_PX = 384


def r4(v):
    return round(float(v), 4)


class Rig:
    """The production rig solver in a Node child process (one JSON line in, one out)."""

    def __init__(self):
        self.p = subprocess.Popen(["node", str(HERE / "rig_node.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  text=True, encoding="utf-8", bufsize=1)

    def solve(self, q: dict) -> dict:
        self.p.stdin.write(json.dumps(q) + "\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def close(self):
        self.p.stdin.close()
        self.p.wait(timeout=10)


class Tracker:
    def __init__(self, model_dir: Path):
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        self.mp = mp
        V = vision.RunningMode
        hand = str(model_dir / "hand_landmarker.task")
        pose = model_dir / "pose_landmarker_heavy.task"
        if not pose.exists():
            pose = model_dir / "pose_landmarker.task"

        def hl(n):
            return vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
                base_options=mpp.BaseOptions(model_asset_path=hand), running_mode=V.IMAGE, num_hands=n,
                min_hand_detection_confidence=0.3, min_hand_presence_confidence=0.3, min_tracking_confidence=0.3))
        self.image = hl(2)
        self.cropper = hl(1)
        self.pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=str(pose)), running_mode=V.VIDEO, num_poses=1))
        self.last_box, self.last_at, self.n = None, -1e9, 0

    def img(self, rgb):
        return self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))

    @staticmethod
    def box_of(lm):
        xs, ys = [p[0] for p in lm], [p[1] for p in lm]
        return (min(xs), min(ys), max(xs), max(ys))

    def zoom(self, rgb, box):
        H, W = rgb.shape[:2]
        cx, cy = (box[0] + box[2]) / 2 * W, (box[1] + box[3]) / 2 * H
        side = max((box[2] - box[0]) * W, (box[3] - box[1]) * H) * 2.0
        side = min(max(side, 0.3 * min(W, H)), min(W, H))
        x0 = min(max(cx - side / 2, 0), W - side)
        y0 = min(max(cy - side / 2, 0), H - side)
        # drawImage(src, x0, y0, side, side, 0, 0, 384, 384): a resampled crop
        M = np.float32([[CROP_PX / side, 0, -x0 * CROP_PX / side], [0, CROP_PX / side, -y0 * CROP_PX / side]])
        crop = cv2.warpAffine(rgb, M, (CROP_PX, CROP_PX), flags=cv2.INTER_LINEAR)
        r = self.cropper.detect(self.img(crop))
        if not r.hand_landmarks:
            return None
        return [((x0 + p.x * side) / W, (y0 + p.y * side) / H, (p.z * side) / W) for p in r.hand_landmarks[0]]

    def hands(self, rgb, now_ms):
        H, W = rgb.shape[:2]
        res = self.image.detect(self.img(rgb))
        hands = [[(p.x, p.y, p.z) for p in lm] for lm in res.hand_landmarks]
        zoomed = False
        out = []
        for lm in hands:
            b = self.box_of(lm)
            size = max(b[3] - b[1], (b[2] - b[0]) * W / H)
            if size < SMALL:
                better = self.zoom(rgb, b)
                if better:
                    zoomed = True
                    out.append(better)
                    continue
            out.append(lm)
        hands = out
        if not hands:
            box = None
            if self.last_box and now_ms - self.last_at < 700:
                box = self.last_box
            else:
                self.n += 1
                if self.n % 3 == 0:
                    box = (0.25, 0.25, 0.75, 0.75)
            if box:
                lm = self.zoom(rgb, box)
                if lm:
                    hands = [lm]
                    zoomed = True
        if hands:
            self.last_box = self.box_of(hands[0])
            self.last_at = now_ms
        return hands, zoomed


def frames_at(path: Path, fps=25, max_sec=12):
    """The frame a browser shows at t = k/fps (the one whose time span contains t)."""
    cap = cv2.VideoCapture(str(path))
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 25
    frames = []
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
    cap.release()
    if not frames:
        return [], src_fps
    dur = len(frames) / src_fps
    out = []
    t = 0.0
    while t < min(dur, max_sec) - 1e-9:
        i = min(len(frames) - 1, int(math.floor(t * src_fps + 1e-6)))
        out.append((t, frames[i]))
        t += 1 / fps
    return out, src_fps


def track_video(path: Path, tracker: Tracker, rig: Rig, fps=25, max_sec=12, mirror=False) -> dict:
    t_start = time.time()
    seq, src_fps = frames_at(path, fps, max_sec)
    frames, flags, raws = [], [], []
    ts = 0
    for t, bgr in seq:
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        if not mirror:
            rgb = rgb[:, ::-1]
        H, W = rgb.shape[:2]
        t0 = time.perf_counter()
        ts += int(1000 / fps)
        p = tracker.pose.detect_for_video(tracker.img(rgb), ts)
        t1 = time.perf_counter()
        hands, _ = tracker.hands(rgb, ts)
        t2 = time.perf_counter()
        pose = [[p_.x, p_.y, p_.z, p_.visibility] for p_ in p.pose_landmarks[0]] if p.pose_landmarks else None
        world = [[p_.x, p_.y, p_.z] for p_ in p.pose_world_landmarks[0]] if p.pose_world_landmarks else None
        out = rig.solve({"pose": pose, "poseWorld": world, "hands": [[list(x) for x in h] for h in hands],
                         "width": W, "height": H, "mirrored": not mirror})
        t3 = time.perf_counter()
        rnd = lambda arr: [[r4(v) for v in row] for row in arr] if arr else None  # noqa: E731
        raws.append({"t": r4(t), "pose": rnd(pose), "poseWorld": rnd(world),
                     "hands": [{"lm": rnd(h), "wilor": False} for h in hands], "handSource": "mediapipe-py",
                     "rightIdx": out["rightIdx"], "leftIdx": out["leftIdx"], "right": rnd(out["right"]), "left": rnd(out["left"]),
                     "face": 0, "ms": {"pose": r4((t1 - t0) * 1e3), "hands": r4((t2 - t1) * 1e3), "rig": r4((t3 - t2) * 1e3),
                                      "total": r4((t3 - t0) * 1e3)}})
        frames.append(out["frame"])
        flags.append(bool(out["right"] or out["left"]))
    h, w = (seq[0][1].shape[:2] if seq else (0, 0))
    return {"ok": True, "frames": frames, "flags": flags, "raws": raws, "stats": {}, "tracker": "mediapipe-py-replica",
            "width": w, "height": h, "src_fps": src_fps, "wall_ms": round((time.time() - t_start) * 1000)}


def main():
    import run as R
    from serve import safe_name, atomic_write
    ap = argparse.ArgumentParser()
    ap.add_argument("--subset", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--split", default="")
    ap.add_argument("--model-dir", required=True, help="folder with hand_landmarker.task and pose_landmarker_heavy.task")
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    sub = json.loads(Path(a.subset).read_text(encoding="utf-8"))
    items = [{"id": v["id"], "path": R.prepare(v), "split": v.get("split", ""), **{k: v[k] for k in ("group", "label") if k in v}}
             for v in sub["videos"] if not a.split or v.get("split") == a.split]
    if a.limit:
        items = items[: a.limit]
    import os
    os.environ.setdefault("EVAL_MODEL_DIR", a.model_dir)
    run_dir = R.RUNS / a.run
    cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": False, "rtmw": False, "wilor": False,
           "subset": sub.get("version", ""), "engine": "python-replica"}
    R.write_job(run_dir, "track", cfg, items)
    tracker, rig = Tracker(Path(a.model_dir)), Rig()
    try:
        for i, it in enumerate(items, 1):
            out = run_dir / "raw" / safe_name(it["id"])
            if out.exists():
                continue
            tracker = Tracker(Path(a.model_dir))      # fresh state per video, as the feeder page's per-video reset
            try:
                rec = track_video(Path(it["path"]), tracker, rig)
            except Exception as e:
                rec = {"ok": False, "error": repr(e)}
            atomic_write(out, json.dumps(rec, separators=(",", ":")).encode("utf-8"))
            print(f"  {i}/{len(items)} {it['id']}: {len(rec.get('frames', []))} frames, {rec.get('wall_ms')} ms", flush=True)
    finally:
        rig.close()
    import metrics
    metrics.summarise(run_dir)


if __name__ == "__main__":
    main()
