"""Visual inspection: draw what the tracker saw on the original video frames, and pick example frames per failure.

    python tools/eval/inspect_frames.py baseline_track_py --out eval_runs/baseline_track_py/examples
    python tools/eval/inspect_frames.py baseline_track_py --id found/xristis.mp4 --frames 10,11,12

Colours: rig-Right hand blue, rig-Left hand orange, body arms grey. Landmarks are stored in the MIRRORED
picture the feeder tracks; they are drawn back on the original picture (x -> 1 - x).
Automatic examples (one sheet each): a clean frame, an impossible finger joint, a palm flip between two frames,
a hand missing although the body model sees the wrist, and a hand assigned to the other side than the body
model suggests. Each sheet names the video, the frame and the measured value.
"""
import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics as M  # noqa: E402
import track_py as T  # noqa: E402
from serve import safe_name  # noqa: E402

RUNS = HERE.parents[1] / "eval_runs"
BONES = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11), (11, 12),
         (9, 13), (13, 14), (14, 15), (15, 16), (13, 17), (0, 17), (17, 18), (18, 19), (19, 20)]
COL = {"right": (220, 120, 30), "left": (30, 140, 240)}


def draw(img, raw, scale=3):
    H, W = img.shape[:2]
    big = cv2.resize(img, (W * scale, H * scale), interpolation=cv2.INTER_CUBIC)
    P = lambda p: (int((1 - p[0]) * W * scale), int(p[1] * H * scale))  # noqa: E731
    pose = raw.get("pose")
    if pose:
        for a, b in ((11, 12), (11, 13), (13, 15), (12, 14), (14, 16)):
            if pose[a][3] > 0.5 and pose[b][3] > 0.5:
                cv2.line(big, P(pose[a]), P(pose[b]), (160, 160, 160), 2, cv2.LINE_AA)
    for side in ("right", "left"):
        lm = raw.get(side)
        if not lm:
            continue
        for a, b in BONES:
            cv2.line(big, P(lm[a]), P(lm[b]), COL[side], 2, cv2.LINE_AA)
        for p in lm:
            cv2.circle(big, P(p), 3, COL[side], -1, cv2.LINE_AA)
    return big


def frame_images(path, raws):
    seq, _ = T.frames_at(Path(path))
    return [f for _, f in seq][: len(raws)]


def sheet(panels, title):
    h = max(p.shape[0] for p in panels)
    panels = [cv2.copyMakeBorder(p, 0, h - p.shape[0], 0, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for p in panels]
    row = np.concatenate(panels, axis=1)
    bar = np.full((34, row.shape[1], 3), 255, np.uint8)
    cv2.putText(bar, title[:140], (8, 23), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (30, 30, 30), 1, cv2.LINE_AA)
    return np.concatenate([bar, row], axis=0)


def per_frame_flags(raws, W, H):
    out = []
    prev_n = {}
    for i, r in enumerate(raws):
        f = {"i": i, "joint_bad": False, "flip": None, "missing": [], "id_disagree": []}
        pose = r.get("pose")
        for side, pw, other in (("right", 15, 16), ("left", 16, 15)):
            lm = r.get(side)
            if pose and pose[pw][3] > 0.5 and 0 <= pose[pw][0] <= 1 and 0 <= pose[pw][1] <= 1 and not lm:
                f["missing"].append(side)
            if not lm:
                prev_n[side] = None
                continue
            P = np.asarray(lm, float)
            P3 = np.c_[P[:, 0] * W, P[:, 1] * H, P[:, 2] * W]
            if M.implausible_joints(P3):
                f["joint_bad"] = True
            _, n = M.palm_basis(P3[0], P3[5], P3[9], P3[17])
            if prev_n.get(side) is not None:
                a = float(M.angle(prev_n[side], n))
                if a > 90:
                    f["flip"] = (side, a)
            prev_n[side] = n
            if pose:
                d_m = np.hypot((P[0, 0] - pose[pw][0]) * W, (P[0, 1] - pose[pw][1]) * H)
                d_o = np.hypot((P[0, 0] - pose[other][0]) * W, (P[0, 1] - pose[other][1]) * H)
                if d_o < d_m:
                    f["id_disagree"].append(side)
        out.append(f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--out", default="")
    ap.add_argument("--id", default="")
    ap.add_argument("--frames", default="")
    a = ap.parse_args()
    run = RUNS / a.run
    job = json.loads((run / "job.json").read_text(encoding="utf-8"))
    out = Path(a.out) if a.out else run / "examples"
    out.mkdir(parents=True, exist_ok=True)
    if a.id:
        it = next(i for i in job["items"] if i["id"] == a.id)
        rec = json.loads((run / "raw" / safe_name(it["id"])).read_text(encoding="utf-8"))
        imgs = frame_images(it["path"], rec["raws"])
        idx = [int(x) for x in a.frames.split(",")]
        cv2.imwrite(str(out / (safe_name(it["id"])[:-5] + "_frames.png")), sheet([draw(imgs[i], rec["raws"][i]) for i in idx], f"{a.id} frames {a.frames}"))
        return
    found = {}
    for it in job["items"]:
        p = run / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if not rec.get("ok"):
            continue
        W, H = rec["width"], rec["height"]
        flags = per_frame_flags(rec["raws"], W, H)
        for f in flags:
            i = f["i"]
            if f["joint_bad"] and "joint" not in found:
                found["joint"] = (it, rec, [i], f"impossible finger joint: {it['id']} frame {i}")
            if f["flip"] and "flip" not in found and i > 0:
                found["flip"] = (it, rec, [i - 1, i], f"palm turned {f['flip'][1]:.0f} deg in 1/25 s ({f['flip'][0]} hand): {it['id']} frames {i - 1}-{i}")
            if f["missing"] and "missing" not in found:
                found["missing"] = (it, rec, [i], f"{'/'.join(f['missing'])} hand missing, wrist visible: {it['id']} frame {i}")
            if f["id_disagree"] and "identity" not in found:
                found["identity"] = (it, rec, [i], f"hand side disagrees with the body model ({','.join(f['id_disagree'])}): {it['id']} frame {i}")
            if (not f["joint_bad"] and not f["flip"] and not f["missing"] and not f["id_disagree"]
                    and rec["raws"][i].get("right") and rec["raws"][i].get("left") and "clean" not in found and i > 10):
                found["clean"] = (it, rec, [i], f"no flag raised: {it['id']} frame {i}")
    for name, (it, rec, idx, title) in found.items():
        imgs = frame_images(it["path"], rec["raws"])
        img = sheet([draw(imgs[i], rec["raws"][i]) for i in idx], title)
        cv2.imwrite(str(out / f"{name}.png"), img)
        print(name, "->", out / f"{name}.png", "|", title)


if __name__ == "__main__":
    main()
