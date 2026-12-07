"""Track C:\\signdata\\gsl_iso isolated GSL clips on CPU and save canonical features.

Produces:
  C:\\signdata\\gsl_iso_features.npz  (X16: (N, 16, 112) float32, seq_flat, seq_lens)
  C:\\signdata\\gsl_iso_meta.json     (per-clip metadata: path, gloss, signer, rep, active_r, active_l)

The 112-dim per-frame canonical feature vector matches signbridge/tools/eval/fidelity.py:
  [rw(3), rw_act(1), lw(3), lw_act(1),
   rh_palm_f(3), rh_palm_n(3), rh_dirs(45), rh_act(1),
   lh_palm_f(3), lh_palm_n(3), lh_dirs(45), lh_act(1)]
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

try:
    import cv2
except ImportError:  # allow downstream scripts (e.g. gsl_recogniser) without opencv
    cv2 = None
import numpy as np

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parent
EVAL_DIR = ROOT / "signbridge" / "tools" / "eval"
MODELS_DIR = RESEARCH / "models"

for _p in (str(EVAL_DIR),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fidelity as F  # noqa: E402

BONE_NAMES = [b for b, _, _ in F.ALL_BONES]  # 15 bones
FEAT_DIM = 112
BINS = 16
SMALL = 0.38
CROP_PX = 384

_WORKER_STATE = {}


def canonical_to_matrix(canon_frames: list[dict]) -> np.ndarray:
    """Convert fidelity.from_clip() canonical frames to (T, 112) float32 matrix."""
    if not canon_frames:
        return np.zeros((0, FEAT_DIM), dtype=np.float32)
    rows = np.zeros((len(canon_frames), FEAT_DIM), dtype=np.float32)
    for t, cf in enumerate(canon_frames):
        off = 0
        for side in ("Right", "Left"):
            w = cf["wrists"].get(side)
            if w is not None:
                rows[t, off : off + 3] = w
                rows[t, off + 3] = 1.0
            off += 4
        for side in ("Right", "Left"):
            hd = cf["hands"].get(side)
            if hd is not None:
                rows[t, off : off + 3] = hd["palm_f"]
                rows[t, off + 3 : off + 6] = hd["palm_n"]
                d = hd["dirs_local"]
                for bi, bname in enumerate(BONE_NAMES):
                    vec = d.get(bname)
                    if vec is not None:
                        b0 = off + 6 + bi * 3
                        rows[t, b0 : b0 + 3] = vec
                rows[t, off + 51] = 1.0
            off += 52
    return rows


def resample_sequence(mat: np.ndarray, bins: int = BINS) -> np.ndarray:
    """Trim idle boundary frames if present and linearly resample to (bins, 112)."""
    if len(mat) == 0:
        return np.zeros((bins, FEAT_DIM), dtype=np.float32)
    active = (mat[:, 3] > 0.5) | (mat[:, 7] > 0.5)
    if np.any(active):
        idx = np.flatnonzero(active)
        mat = mat[idx[0] : idx[-1] + 1]
    if len(mat) == 1:
        return np.repeat(mat, bins, axis=0)
    src_t = np.linspace(0.0, 1.0, len(mat))
    dst_t = np.linspace(0.0, 1.0, bins)
    out = np.empty((bins, FEAT_DIM), dtype=np.float32)
    for c in range(FEAT_DIM):
        out[:, c] = np.interp(dst_t, src_t, mat[:, c])
    return out


def clip_to_features(clip: dict) -> tuple[np.ndarray, np.ndarray, dict]:
    """Extract canonical matrix (T, 112), resampled (16, 112), and activity stats from a rig clip dict."""
    canon = F.from_clip(clip)
    mat = canonical_to_matrix(canon)
    x16 = resample_sequence(mat, BINS)
    r_cnt = int(np.sum(mat[:, 3] > 0.5)) if len(mat) else 0
    l_cnt = int(np.sum(mat[:, 7] > 0.5)) if len(mat) else 0
    return mat, x16, {"canon_frames": len(mat), "active_r": r_cnt, "active_l": l_cnt}


def _init_worker():
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision

    v_mode = vision.RunningMode.IMAGE
    hand_path = str(MODELS_DIR / "hand_landmarker.task")
    pose_path = str(MODELS_DIR / "pose_landmarker_lite.task")

    def make_hl(n: int):
        return vision.HandLandmarker.create_from_options(
            vision.HandLandmarkerOptions(
                base_options=mpp.BaseOptions(model_asset_path=hand_path),
                running_mode=v_mode,
                num_hands=n,
                min_hand_detection_confidence=0.3,
                min_hand_presence_confidence=0.3,
                min_tracking_confidence=0.3,
            )
        )

    pose = vision.PoseLandmarker.create_from_options(
        vision.PoseLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=pose_path),
            running_mode=v_mode,
            num_poses=1,
        )
    )
    rig_proc = subprocess.Popen(
        ["node", str(EVAL_DIR / "rig_node.mjs")],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        bufsize=1,
    )
    _WORKER_STATE["mp"] = mp
    _WORKER_STATE["hl2"] = make_hl(2)
    _WORKER_STATE["hl1"] = make_hl(1)
    _WORKER_STATE["pose"] = pose
    _WORKER_STATE["rig"] = rig_proc


def _zoom_hand(rgb: np.ndarray, box: tuple[float, float, float, float]):
    mp = _WORKER_STATE["mp"]
    hl1 = _WORKER_STATE["hl1"]
    H, W = rgb.shape[:2]
    cx, cy = (box[0] + box[2]) / 2 * W, (box[1] + box[3]) / 2 * H
    side = max((box[2] - box[0]) * W, (box[3] - box[1]) * H) * 2.0
    side = min(max(side, 0.3 * min(W, H)), min(W, H))
    x0 = min(max(cx - side / 2, 0), W - side)
    y0 = min(max(cy - side / 2, 0), H - side)
    M = np.float32([[CROP_PX / side, 0, -x0 * CROP_PX / side], [0, CROP_PX / side, -y0 * CROP_PX / side]])
    crop = cv2.warpAffine(rgb, M, (CROP_PX, CROP_PX), flags=cv2.INTER_LINEAR)
    img = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(crop))
    r = hl1.detect(img)
    if not r.hand_landmarks:
        return None
    return [[(x0 + p.x * side) / W, (y0 + p.y * side) / H, (p.z * side) / W] for p in r.hand_landmarks[0]]


def _track_clip_worker(item: dict) -> dict:
    mp = _WORKER_STATE["mp"]
    pose_lm = _WORKER_STATE["pose"]
    hl2 = _WORKER_STATE["hl2"]
    rig = _WORKER_STATE["rig"]

    clip_dir = item["dir"]
    imgs = sorted(glob.glob(os.path.join(clip_dir, "*.jpg")))
    if not imgs:
        return {"idx": item["idx"], "mat": np.zeros((0, FEAT_DIM), dtype=np.float32), "x16": np.zeros((BINS, FEAT_DIM), dtype=np.float32), "canon_frames": 0, "active_r": 0, "active_l": 0, "src_frames": 0}

    max_f = item["max_frames"]
    if len(imgs) > max_f:
        sel = np.linspace(0, len(imgs) - 1, max_f, dtype=int)
        imgs = [imgs[i] for i in sel]

    frames = []
    last_box = None
    miss_streak = 0
    for fi, p in enumerate(imgs):
        bgr = cv2.imread(p)
        if bgr is None:
            continue
        rgb = np.ascontiguousarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)[:, ::-1])
        H, W = rgb.shape[:2]
        mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

        pr = pose_lm.detect(mp_img)
        hr = hl2.detect(mp_img)

        hands = []
        for lm in hr.hand_landmarks:
            pts = [[p_.x, p_.y, p_.z] for p_ in lm]
            xs = [q[0] for q in pts]
            ys = [q[1] for q in pts]
            b = (min(xs), min(ys), max(xs), max(ys))
            size = max(b[3] - b[1], (b[2] - b[0]) * W / H)
            if size < SMALL:
                better = _zoom_hand(rgb, b)
                if better is not None:
                    pts = better
            hands.append(pts)

        if not hands:
            box = last_box if (last_box and miss_streak < 15) else ((0.25, 0.25, 0.75, 0.75) if fi % 3 == 0 else None)
            if box:
                better = _zoom_hand(rgb, box)
                if better:
                    hands = [better]
            miss_streak += 1
        else:
            xs = [q[0] for q in hands[0]]
            ys = [q[1] for q in hands[0]]
            last_box = (min(xs), min(ys), max(xs), max(ys))
            miss_streak = 0

        pose = [[x.x, x.y, x.z, x.visibility] for x in pr.pose_landmarks[0]] if pr.pose_landmarks else None
        world = [[x.x, x.y, x.z] for x in pr.pose_world_landmarks[0]] if pr.pose_world_landmarks else None

        rig.stdin.write(json.dumps({"pose": pose, "poseWorld": world, "hands": hands, "width": W, "height": H, "mirrored": True}) + "\n")
        rig.stdin.flush()
        out = json.loads(rig.stdout.readline())
        frames.append(out["frame"])

    mat, x16, stats = clip_to_features({"frames": frames})
    return {
        "idx": item["idx"],
        "mat": mat,
        "x16": x16,
        "src_frames": len(imgs),
        **stats,
    }


def load_manifest(root: Path, limit: int = 0) -> list[dict]:
    csv_path = root / "iso_selected.csv"
    items = []
    pat = re.compile(r"^([a-z0-9]+)_(signer\d+)_(rep\d+)_")
    with open(csv_path, encoding="utf-8") as f:
        for idx, row in enumerate(csv.reader(f, delimiter="|")):
            if not row or len(row) < 2:
                continue
            rel, gloss = row[0].strip(), row[1].strip()
            m = pat.match(rel)
            items.append({
                "idx": idx,
                "rel": rel,
                "dir": str(root / rel),
                "gloss": gloss,
                "domain": m.group(1) if m else "",
                "signer": m.group(2) if m else "",
                "rep": m.group(3) if m else "",
            })
            if limit and len(items) >= limit:
                break
    return items


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=r"C:\signdata\gsl_iso")
    ap.add_argument("--out-npz", default=r"C:\signdata\gsl_iso_features.npz")
    ap.add_argument("--out-meta", default=r"C:\signdata\gsl_iso_meta.json")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--max-frames", type=int, default=20)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    root = Path(args.root)
    items = load_manifest(root, limit=args.limit)
    for it in items:
        it["max_frames"] = args.max_frames

    n = len(items)
    print(f"[gsl_iso_track] clips={n} workers={args.workers} max_frames={args.max_frames}", flush=True)
    t0 = time.time()

    x16_all = np.zeros((n, BINS, FEAT_DIM), dtype=np.float32)
    mats = [None] * n

    with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker) as pool:
        for done, res in enumerate(pool.map(_track_clip_worker, items, chunksize=8), 1):
            i = res["idx"]
            x16_all[i] = res["x16"]
            mats[i] = res["mat"]
            items[i]["src_frames"] = res["src_frames"]
            items[i]["canon_frames"] = res["canon_frames"]
            items[i]["active_r"] = res["active_r"]
            items[i]["active_l"] = res["active_l"]
            items[i].pop("max_frames", None)
            if done % 150 == 0 or done == n:
                dt = time.time() - t0
                rate = done / max(dt, 1e-6)
                eta = (n - done) / max(rate, 1e-6)
                print(f"  [{done}/{n}] {dt:.1f}s ({rate:.2f} clips/s, ETA {eta:.0f}s)", flush=True)

    seq_lens = np.array([len(m) for m in mats], dtype=np.int32)
    seq_flat = np.concatenate([m for m in mats if len(m) > 0], axis=0) if any(len(m) > 0 for m in mats) else np.zeros((0, FEAT_DIM), dtype=np.float32)

    np.savez_compressed(args.out_npz, X16=x16_all, seq_flat=seq_flat, seq_lens=seq_lens)
    with open(args.out_meta, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    print(f"[gsl_iso_track] saved {args.out_npz} ({os.path.getsize(args.out_npz)/1e6:.2f} MB) and {args.out_meta} in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
