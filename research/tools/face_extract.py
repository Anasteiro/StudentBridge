"""Face track for every Spread the Sign sign: 52 ARKit-style blendshapes per frame (MediaPipe Face Landmarker),
aligned to the pose recording's own frames.

The pose files were cut from their videos by a tracker-dependent trim that was not recorded, so the alignment is
recovered from the data: the wrist height seen by MediaPipe Pose in the video is correlated with the pose clip's
wrist height at every possible offset; the best offset wins and its correlation is stored as the match quality.

    python face_extract.py <signs dir> <sts video root> <models dir> [--only id,id] [--workers 6]
    python face_extract.py <signs dir> <dicta-sign video dir> <models dir> --dictasign <SignAvatars pkl dir>
        Dicta-Sign signs need no alignment search: SignAvatars keeps, for every SMPL-X row, the video frame it was fitted
        to (total_valid_index), and the importer recorded which rows it kept (pose "trimmed"). corr is then 1.0.

Writes <signs dir>/faces/<id>.json: {"keys": [...], "fps", "offset", "corr", "seen", "frames": [[...], ...]}
(one row per POSE frame, values 0..1 rounded to 2 decimals, null where no face was found). Never touches poses/.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

KEEP = [  # ARKit names; eye-look (gaze) is left out: unreliable at this resolution
    "browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft", "browOuterUpRight",
    "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "eyeBlinkLeft", "eyeBlinkRight",
    "eyeSquintLeft", "eyeSquintRight", "eyeWideLeft", "eyeWideRight",
    "jawForward", "jawLeft", "jawOpen", "jawRight",
    "mouthClose", "mouthDimpleLeft", "mouthDimpleRight", "mouthFrownLeft", "mouthFrownRight", "mouthFunnel",
    "mouthLeft", "mouthLowerDownLeft", "mouthLowerDownRight", "mouthPressLeft", "mouthPressRight", "mouthPucker",
    "mouthRight", "mouthRollLower", "mouthRollUpper", "mouthShrugLower", "mouthShrugUpper",
    "mouthSmileLeft", "mouthSmileRight", "mouthStretchLeft", "mouthStretchRight",
    "mouthUpperUpLeft", "mouthUpperUpRight", "noseSneerLeft", "noseSneerRight", "tongueOut",
]
UPSCALE = 2  # 320x240 faces are ~50 px; the face detector finds them reliably only when enlarged

_face = _pose = None
_clock = 0  # ms; VIDEO mode needs ever-increasing timestamps across every video this worker reads


def _init(models):
    global _face, _pose
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    _face = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(Path(models) / "face_landmarker.task")),
        running_mode=vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True,
        min_face_detection_confidence=0.3, min_face_presence_confidence=0.3, min_tracking_confidence=0.3))
    _pose = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(Path(models) / "pose_landmarker_lite.task")),
        running_mode=vision.RunningMode.VIDEO, num_poses=1))


def video_tracks(path, pose=True):
    """Per video frame: (blendshape dict or None, wrist height or None). Height = -(min wrist image y), shoulder-relative."""
    import cv2
    import mediapipe as mp
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    faces, heights, i = [], [], 0
    while True:
        ok, img = cap.read()
        if not ok:
            break
        img = cv2.resize(img, None, fx=UPSCALE, fy=UPSCALE, interpolation=cv2.INTER_CUBIC)
        rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        im = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        global _clock
        _clock += max(1, int(1000 / fps))
        ts = _clock
        fr = _face.detect_for_video(im, ts)
        if fr.face_blendshapes:
            faces.append({c.category_name: c.score for c in fr.face_blendshapes[0]})
        else:
            faces.append(None)
        pr = _pose.detect_for_video(im, ts) if pose else None
        h = None
        if pr and pr.pose_landmarks:
            lm = pr.pose_landmarks[0]
            sh = (lm[11].y + lm[12].y) / 2
            scale = abs(lm[11].x - lm[12].x) or 0.2
            h = max(sh - lm[15].y, sh - lm[16].y) / scale   # wrist above shoulder line, in shoulder widths
        heights.append(h)
        i += 1
    cap.release()
    return faces, heights, fps


def clip_heights(frames):
    out = []
    for f in frames:
        ys = [a["t"][1] for a in (f.get("a") or {}).values() if a and isinstance(a.get("t"), list)]
        out.append(max(ys) if ys else None)
    return out


def _corr(a, b):
    pairs = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    if len(pairs) < 6:
        return -2.0
    xs, ys = zip(*pairs)
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    sx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    sy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if sx < 1e-9 or sy < 1e-9:
        return -2.0
    return sum((x - mx) * (y - my) for x, y in pairs) / (sx * sy)


def best_offset(video_h, clip_h):
    best = (-2.0, 0)
    for off in range(0, max(1, len(video_h) - len(clip_h) + 1)):
        c = _corr(video_h[off:off + len(clip_h)], clip_h)
        if c > best[0]:
            best = (c, off)
    return best


def smooth(rows, k=1):
    """Centre moving average over +-k frames per channel (MediaPipe blendshapes flicker frame to frame)."""
    out = []
    for i in range(len(rows)):
        win = [r for r in rows[max(0, i - k): i + k + 1] if r is not None]
        out.append(None if rows[i] is None or not win else [sum(c) / len(win) for c in zip(*win)])
    return out


def _pkl_rows(pkl_dir, key):
    """total_valid_index of a SignAvatars .pkl, read with the importer's safe unpickler."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "signbridge" / "server"))
    import smplx_import
    d = smplx_import.read_pkl(Path(pkl_dir) / f"{key}.pkl")
    return [int(x) for x in d["total_valid_index"]]


def one_dicta(args):
    pose_path, video_dir, out_dir, pkl_dir = args
    d = json.loads(Path(pose_path).read_text(encoding="utf-8"))
    sid = d.get("id") or Path(pose_path).stem
    key = str(d["source"]).split(":", 1)[1]
    video = Path(video_dir) / f"{key}.mp4"
    faces, _, fps = video_tracks(video, pose=False)
    valid = _pkl_rows(pkl_dir, key)
    a = int((d.get("trimmed") or [0])[0])
    rows = []
    for j in range(len(d["frames"])):
        r = a + j
        vi = valid[r] if r < len(valid) else None
        f = faces[vi] if vi is not None and 0 <= vi < len(faces) else None
        rows.append([f.get(k, 0.0) for k in KEEP] if f else None)
    rows = smooth(rows)
    seen = sum(1 for r in rows if r is not None) / max(1, len(rows))
    out = {"id": sid, "keys": KEEP, "fps": d.get("fps") or 25, "source": "mediapipe-face-landmarker",
           "video": d.get("video"), "offset": a, "corr": 1.0, "align": "signavatars total_valid_index", "seen": round(seen, 3),
           "frames": [None if r is None else [round(v, 2) for v in r] for r in rows]}
    (Path(out_dir) / f"{sid}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return sid, 1.0, seen, a


def one(args):
    pose_path, video_root, out_dir = args
    d = json.loads(Path(pose_path).read_text(encoding="utf-8"))
    sid = d.get("id") or Path(pose_path).stem
    video = Path(video_root) / d["original_file"]
    faces, vh, fps = video_tracks(video)
    ch = clip_heights(d["frames"])
    corr, off = best_offset(vh, ch)
    rows = []
    for j in range(len(d["frames"])):
        f = faces[off + j] if 0 <= off + j < len(faces) else None
        rows.append([f.get(k, 0.0) for k in KEEP] if f else None)
    rows = smooth(rows)
    seen = sum(1 for r in rows if r is not None) / max(1, len(rows))
    out = {"id": sid, "keys": KEEP, "fps": d.get("fps") or 25, "source": "mediapipe-face-landmarker",
           "video": d["original_file"], "offset": off, "corr": round(corr, 3), "seen": round(seen, 3),
           "frames": [None if r is None else [round(v, 2) for v in r] for r in rows]}
    (Path(out_dir) / f"{sid}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return sid, corr, seen, off


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("signs"); ap.add_argument("videos"); ap.add_argument("models")
    ap.add_argument("--only", default=""); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--redo", action="store_true")
    ap.add_argument("--dictasign", default="", help="SignAvatars .pkl folder: do the Dicta-Sign signs instead")
    a = ap.parse_args()
    signs = Path(a.signs)
    out_dir = signs / "faces"
    out_dir.mkdir(exist_ok=True)
    only = {s for s in a.only.split(",") if s}
    jobs = []
    for p in sorted((signs / "poses").glob("*.json")):
        if only and p.stem not in only:
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        src = str(d.get("source", ""))
        if a.dictasign:
            if not src.startswith("dictasign:") or not (Path(a.videos) / f"{src.split(':', 1)[1]}.mp4").exists():
                continue
        elif not src.startswith("Spread the Sign") or not d.get("original_file"):
            continue
        if not a.redo and (out_dir / f"{p.stem}.json").exists():
            continue
        jobs.append((str(p), a.videos, str(out_dir), a.dictasign) if a.dictasign else (str(p), a.videos, str(out_dir)))
    print(f"{len(jobs)} signs to do", flush=True)
    done = 0
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.models,)) as ex:
        for sid, corr, seen, off in ex.map(one_dicta if a.dictasign else one, jobs, chunksize=4):
            done += 1
            if done % 50 == 0 or done == len(jobs) or only:
                print(f"{done}/{len(jobs)}  {sid}: corr {corr:.2f} face seen {seen:.0%} offset {off}", flush=True)


if __name__ == "__main__":
    sys.exit(main())
