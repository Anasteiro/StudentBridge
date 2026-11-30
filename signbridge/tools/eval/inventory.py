"""Read-only inventory of a folder of sign videos (for example the Spread the Sign download).

    python tools/eval/inventory.py "C:\\...\\spreadthesign_greek_all" --out eval_runs/inventory_sts
    python tools/eval/inventory.py D:\\signdata --out eval_runs/inventory_x --no-pose      (faster, no body check)

It opens every video to READ it and never writes next to it. For each file it records:
  where it is      category folder, file name, the label the name suggests, size, a content hash
  what it is       codec, resolution, frame rate, duration, frame count (ffprobe, or OpenCV when ffprobe is missing)
  how it looks     brightness, contrast, sharpness, motion and background uniformity on 8 sampled frames
  who is in it     (unless --no-pose) on 5 sampled frames: is a body found, how big the signer is in the picture,
                   whether head, shoulders and both wrists are inside the picture
  duplicates       identical files (same hash) and near-identical videos (same picture fingerprint)
  labels           the same normalized label in several folders or several files (variants or duplicates?)
Outputs: inventory.jsonl (one line per file), summary.json and summary.md. Licence: recorded as UNKNOWN for
every file unless --licence is given; the inventory never guesses it.
"""
import argparse
import collections
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np

VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v", ".wmv", ".mpg", ".mpeg", ".flv", ".3gp"}


def normalize_label(s: str) -> str:
    """Lower case, take suffix removed, single spaces: 'Πόδι_2' -> 'πόδι', 'ΚΑΛΗΜΕΡΑ (3)' -> 'καλημερα'.
    Accents are KEPT: 'πορτοκάλι' (orange, the fruit) and 'πορτοκαλί' (orange, the colour) are different words.
    A name that is only a number ('100') stays the number. (v1 dropped accents and numbers.)"""
    s = unicodedata.normalize("NFC", s.strip())
    if not re.fullmatch(r"\d+", s):
        s = re.sub(r"(?:[_\-\s]+\d{1,2}|\s*\(\d{1,2}\))$", "", s)
    s = s.lower()
    return re.sub(r"[\s_]+", " ", s).strip()


def gloss_labels(csvs) -> dict:
    """CERTH GSL lists ('police2_signer2_rep2_glosses/glosses0016|ΓΕΙΑ' per line) -> {folder path: gloss}.
    The (1)/(2) variant markers are dropped, as the feeder does."""
    out = {}
    for c in csvs:
        for line in Path(c).read_text(encoding="utf-8", errors="replace").splitlines():
            p = line.split("|")
            if len(p) >= 2 and "/" in p[0].replace("\\", "/"):
                key = "/".join(p[0].strip().replace("\\", "/").split("/")[-2:])
                out[key] = re.sub(r"\([^)]*\)", "", p[1]).strip() or p[1].strip()
    return out


def find_gloss_lists(root: Path):
    """CERTH ships its labels as *iso*.csv files next to (or above) the picture folders."""
    found = []
    for d in [root, root.parent, root.parent.parent]:
        found += [p for p in d.glob("*.csv") if "iso" in p.name.lower()]
    return sorted(set(found))


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def dir_hash(d: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(d.iterdir()):
        if f.is_file():
            h.update(f.name.encode("utf-8"))
            h.update(sha256(f).encode())
    return h.hexdigest()


def probe(p: Path) -> dict:
    if shutil.which("ffprobe"):
        try:
            r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,pix_fmt,bit_rate:format=duration,bit_rate,format_name",
                                "-of", "json", str(p)], capture_output=True, text=True, timeout=60)
            j = json.loads(r.stdout or "{}")
            st = (j.get("streams") or [{}])[0]
            fm = j.get("format") or {}

            def frac(x):
                try:
                    a, b = x.split("/")
                    return float(a) / float(b) if float(b) else None
                except Exception:
                    return None
            return {"codec": st.get("codec_name"), "width": st.get("width"), "height": st.get("height"),
                    "fps": frac(st.get("avg_frame_rate") or "") or frac(st.get("r_frame_rate") or ""),
                    "frames": int(st["nb_frames"]) if str(st.get("nb_frames", "")).isdigit() else None,
                    "duration": float(fm["duration"]) if fm.get("duration") else None,
                    "bitrate": int(fm["bit_rate"]) if str(fm.get("bit_rate", "")).isdigit() else None,
                    "container": fm.get("format_name"), "pix_fmt": st.get("pix_fmt"), "probe": "ffprobe"}
        except Exception as e:
            return {"probe_error": repr(e)}
    import cv2
    cap = cv2.VideoCapture(str(p))
    if not cap.isOpened():
        return {"probe_error": "cannot open"}
    fps = cap.get(cv2.CAP_PROP_FPS) or None
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0) or None
    out = {"width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
           "fps": fps, "frames": n, "duration": (n / fps) if n and fps else None, "probe": "opencv"}
    cap.release()
    return out


def sample_frames(p: Path, k: int = 8):
    import cv2
    cap = cv2.VideoCapture(str(p))
    frames = []
    while len(frames) < 1500:            # 60 s at 25 fps is plenty for a dictionary clip
        ok, fr = cap.read()
        if not ok:
            break
        frames.append(fr)
    cap.release()
    if not frames:
        return [], 0, []
    idx = sorted({min(len(frames) - 1, round(i * (len(frames) - 1) / max(1, k - 1))) for i in range(k)})
    return [frames[i] for i in idx], len(frames), frames


def dhash(gray, size=8):
    import cv2
    s = cv2.resize(gray, (size + 1, size), interpolation=cv2.INTER_AREA)
    bits = (s[:, 1:] > s[:, :-1]).flatten()
    return "".join("1" if b else "0" for b in bits)


def look(frames, all_frames) -> dict:
    """Picture quality on sampled frames. Sharpness = variance of the Laplacian (higher = sharper; depends on
    resolution, so compare like with like). Motion = mean absolute change between consecutive frames (0-255)."""
    import cv2
    if not frames:
        return {}
    grays = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in frames]
    bright = float(np.mean([g.mean() for g in grays]))
    contrast = float(np.mean([g.std() for g in grays]))
    sharp = float(np.median([cv2.Laplacian(g, cv2.CV_64F).var() for g in grays]))
    # background: the left and right 12 % strips, where a centred signer rarely is
    g0 = grays[0]
    w = g0.shape[1]
    strips = np.concatenate([g0[:, : int(w * 0.12)].ravel(), g0[:, -int(w * 0.12):].ravel()])
    bg_std = float(strips.std())
    allg = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in all_frames[:: max(1, len(all_frames) // 60)]]
    motion = float(np.mean([np.abs(a.astype(np.int16) - b.astype(np.int16)).mean() for a, b in zip(allg, allg[1:])])) if len(allg) > 1 else 0.0
    # blockiness: compression artefacts at 8-pixel borders relative to elsewhere
    d = np.abs(np.diff(g0.astype(np.int16), axis=1))
    block = float(d[:, 7::8].mean() / max(1e-6, d.mean())) if d.shape[1] > 16 else None
    return {"brightness": round(bright, 1), "contrast": round(contrast, 1), "sharpness": round(sharp, 1),
            "motion": round(motion, 2), "bg_std": round(bg_std, 1), "blockiness": round(block, 3) if block else None,
            "fingerprint": [dhash(g) for g in grays[:: max(1, len(grays) // 4)]][:4]}


class PoseCheck:
    def __init__(self, model: Path):
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        self.mp = mp
        self.det = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=str(model)), running_mode=vision.RunningMode.IMAGE, num_poses=2))

    def check(self, frames) -> dict:
        import cv2
        found, people, shoulder, head_in, wrists_in, cx, top = 0, 0, [], [], [], [], []
        pick = frames[:: max(1, len(frames) // 5)][:5]
        for f in pick:
            rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
            r = self.det.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
            people = max(people, len(r.pose_landmarks))
            if not r.pose_landmarks:
                continue
            found += 1
            P = r.pose_landmarks[0]
            inside = lambda p: p.visibility > 0.5 and 0 <= p.x <= 1 and 0 <= p.y <= 1  # noqa: E731
            shoulder.append(abs(P[11].x - P[12].x))
            head_in.append(1 if inside(P[0]) and P[0].y > 0.02 else 0)
            wrists_in.append((1 if inside(P[15]) else 0) + (1 if inside(P[16]) else 0))
            cx.append((P[11].x + P[12].x) / 2)
            top.append(min(P[i].y for i in range(0, 11)))
        n = len(pick) or 1
        return {"pose_found": round(found / n, 2), "people_max": people,
                "shoulder_frac": round(float(np.median(shoulder)), 3) if shoulder else None,
                "head_inside": round(float(np.mean(head_in)), 2) if head_in else None,
                "wrists_inside": round(float(np.mean(wrists_in)) / 2, 2) if wrists_in else None,
                "centre_x": round(float(np.median(cx)), 3) if cx else None,
                "head_top_y": round(float(np.median(top)), 3) if top else None}


IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp"}


def scan(root: Path):
    """Video files, and folders of numbered pictures (the CERTH GSL / NTUA GSLL layout) as one item each."""
    for dp, _, files in os.walk(root):
        imgs = [f for f in files if Path(f).suffix.lower() in IMG_EXT]
        if len(imgs) >= 8 and not any(Path(f).suffix.lower() in VIDEO_EXT for f in files):
            yield Path(dp)
        for f in sorted(files):
            p = Path(dp) / f
            if p.suffix.lower() in VIDEO_EXT:
                yield p


def frames_of_dir(d: Path):
    import cv2
    files = sorted(f for f in d.iterdir() if f.suffix.lower() in IMG_EXT)
    allf = [cv2.imread(str(f)) for f in files]
    allf = [f for f in allf if f is not None]
    if not allf:
        return [], 0, []
    k = 8
    idx = sorted({min(len(allf) - 1, round(i * (len(allf) - 1) / (k - 1))) for i in range(k)})
    return [allf[i] for i in idx], len(allf), allf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", required=True)
    ap.add_argument("--no-pose", action="store_true")
    ap.add_argument("--model-dir", default="", help="folder with pose_landmarker_heavy.task (default: download on first use)")
    ap.add_argument("--licence", default="", help="only if you KNOW it, e.g. 'CC BY 4.0'; otherwise it stays unknown")
    ap.add_argument("--source", default="", help="where the files came from, e.g. 'spreadthesign.com, downloaded by me'")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--labels", action="append", default=[], help="CERTH-style list 'folder|GLOSS' (default: *iso*.csv found near the folder)")
    a = ap.parse_args()
    root = Path(a.root).resolve()
    lists = [Path(x) for x in a.labels] or find_gloss_lists(root)
    glosses = gloss_labels(lists) if lists else {}
    if lists:
        print(f"  labels from {', '.join(p.name for p in lists)}: {len(glosses)} entries")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "root.json").write_text(json.dumps({"root": str(root)}, ensure_ascii=False), encoding="utf-8")
    done = {}
    inv = out / "inventory.jsonl"
    if inv.exists():                       # resume
        for line in inv.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["rel"]] = r
    pose = None
    if not a.no_pose:
        model = find_pose_model(a.model_dir)
        pose = PoseCheck(model) if model else None
        if not pose:
            print("  (no pose model found: running without the body check; see --model-dir)")
    files = list(scan(root))
    if a.limit:
        files = files[: a.limit]
    print(f"{len(files)} video files under {root} ({len(done)} already done)")
    t0 = time.time()
    with open(inv, "a", encoding="utf-8") as fh:
        for i, p in enumerate(files, 1):
            rel = p.relative_to(root).as_posix()
            if rel in done:
                continue
            parts = Path(rel).parts
            is_dir = p.is_dir()
            gl = glosses.get("/".join(Path(rel).parts[-2:]))
            rec = {"rel": rel, "kind": "frames" if is_dir else "video", "category": parts[0] if len(parts) > 1 else "",
                   "file": p.name, "label": gl or (p.stem if not is_dir else p.name),
                   "label_norm": normalize_label(gl or (p.stem if not is_dir else p.name)), "label_from": "list" if gl else "file name",
                   "bytes": sum(f.stat().st_size for f in p.iterdir()) if is_dir else p.stat().st_size,
                   "sha256": dir_hash(p) if is_dir else sha256(p), "source": a.source or "unknown", "licence": a.licence or "unknown"}
            if not is_dir:
                rec.update(probe(p))
            try:
                fr, n, allf = frames_of_dir(p) if is_dir else sample_frames(p)
                if is_dir and allf:
                    h, w = allf[0].shape[:2]
                    rec.update(width=w, height=h, fps=30.0, frames=n, duration=round(n / 30, 3), codec="images",
                               fps_note="assumed 30 (the GSL cameras), as the feeder does")
                rec["decoded_frames"] = n
                rec.update(look(fr, allf))
                if pose and fr:
                    rec.update(pose.check(fr))
            except Exception as e:
                rec["decode_error"] = repr(e)
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            fh.flush()
            done[rel] = rec
            if i % 50 == 0 or i == len(files):
                el = time.time() - t0
                print(f"  {i}/{len(files)}  ({el / max(1, i - 0):.2f} s per file)", flush=True)
    # labels may have changed since an earlier run (better rules, a label list given now): refresh them all
    for rel, r in done.items():
        gl = glosses.get("/".join(Path(rel).parts[-2:]))
        base = gl or (Path(rel).name if r.get("kind") == "frames" else Path(rel).stem)
        r["label"], r["label_norm"], r["label_from"] = base, normalize_label(base), ("list" if gl else "file name")
    tmp = inv.with_name(inv.name + ".part")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in done.values()), encoding="utf-8")
    os.replace(tmp, inv)
    summarise(out, list(done.values()))


def find_pose_model(model_dir: str):
    for d in [model_dir, os.environ.get("EVAL_MODEL_DIR", ""), str(Path(__file__).resolve().parents[2] / "server" / "models")]:
        if not d:
            continue
        for name in ("pose_landmarker_heavy.task", "pose_landmarker.task"):
            p = Path(d) / name
            if p.exists():
                return p
    # first use: fetch the same model the feeder page uses (Apache-2.0, Google)
    url = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_heavy/float16/latest/pose_landmarker_heavy.task"
    dest = Path(__file__).resolve().parents[2] / "server" / "models" / "pose_landmarker_heavy.task"
    try:
        import urllib.request
        dest.parent.mkdir(parents=True, exist_ok=True)
        print("  downloading the pose model once (30 MB)…")
        urllib.request.urlretrieve(url, dest)
        return dest
    except Exception:
        return None


def summarise(out: Path, rows: list):
    rows = [r for r in rows if r]
    S = {"files": len(rows), "bytes": sum(r.get("bytes", 0) for r in rows)}
    num = lambda k: [r[k] for r in rows if isinstance(r.get(k), (int, float))]  # noqa: E731

    def dist(k):
        v = num(k)
        if not v:
            return None
        return {"n": len(v), "min": round(min(v), 3), "p10": round(float(np.percentile(v, 10)), 3), "median": round(float(np.median(v)), 3),
                "p90": round(float(np.percentile(v, 90)), 3), "max": round(max(v), 3)}
    for k in ("duration", "fps", "width", "height", "bitrate", "brightness", "contrast", "sharpness", "motion", "bg_std",
              "shoulder_frac", "head_inside", "wrists_inside", "pose_found", "centre_x"):
        S[k] = dist(k)
    S["resolutions"] = collections.Counter(f"{r.get('width')}x{r.get('height')}" for r in rows).most_common(15)
    S["fps_values"] = collections.Counter(str(round(r["fps"], 2)) if r.get("fps") else "?" for r in rows).most_common(10)
    S["codecs"] = collections.Counter(str(r.get("codec")) for r in rows).most_common(10)
    S["containers"] = collections.Counter(Path(r["rel"]).suffix.lower() for r in rows).most_common(10)
    cats = collections.Counter(r["category"] for r in rows)
    S["categories"] = len(cats)
    S["files_per_category"] = cats.most_common()
    S["errors"] = [r["rel"] for r in rows if r.get("probe_error") or r.get("decode_error")][:200]
    S["unreadable"] = len(S["errors"])
    S["more_than_one_person"] = sum(1 for r in rows if (r.get("people_max") or 0) > 1)
    S["no_body_found"] = sum(1 for r in rows if r.get("pose_found") == 0)
    S["wrists_often_outside"] = sum(1 for r in rows if isinstance(r.get("wrists_inside"), float) and r["wrists_inside"] < 0.5)
    # duplicates: identical bytes, and near-identical pictures (all four fingerprints within 6 bits)
    by_hash = collections.defaultdict(list)
    for r in rows:
        by_hash[r.get("sha256")].append(r["rel"])
    S["identical_files"] = [v for v in by_hash.values() if len(v) > 1]
    S["identical_groups"] = len(S["identical_files"])
    near = []
    dur = {r["rel"]: r.get("duration") or r.get("decoded_frames") or 0 for r in rows}
    fp = [(r["rel"], r.get("fingerprint") or []) for r in rows if r.get("fingerprint") and not any(r["rel"] in g for g in S["identical_files"])]
    buckets = collections.defaultdict(list)
    for rel, f in fp:
        buckets[f[0][:16]].append((rel, f))
    for lst in buckets.values():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                a, b = lst[i][1], lst[j][1]
                da, db = dur.get(lst[i][0]) or 0, dur.get(lst[j][0]) or 0
                same_len = da and db and abs(da - db) <= 0.05 * max(da, db)
                # same picture fingerprints AND the same length: a candidate duplicate (to be looked at; the
                # same signer in the same studio gives similar fingerprints, so the length must match too)
                if same_len and len(a) == len(b) and all(sum(x != y for x, y in zip(u, v)) <= 6 for u, v in zip(a, b)):
                    near.append([lst[i][0], lst[j][0]])
    S["near_identical_pairs"] = near[:500]
    S["near_identical_count"] = len(near)
    # labels: one label in several files / several categories (variants, duplicates or homonyms - to be checked)
    by_label = collections.defaultdict(list)
    for r in rows:
        by_label[r["label_norm"]].append(r["rel"])
    multi = {k: v for k, v in by_label.items() if len(v) > 1}
    S["labels"] = len(by_label)
    S["labels_with_several_files"] = len(multi)
    S["several_files_examples"] = dict(list(sorted(multi.items(), key=lambda kv: -len(kv[1])))[:40])
    S["phrases"] = sum(1 for k in by_label if " " in k)
    S["labels_from_file_names"] = sum(1 for r in rows if r.get("label_from", "file name") == "file name")
    S["number_only_labels"] = sum(1 for k in by_label if k.isdigit())
    S["identical_across_categories"] = sum(1 for g in S["identical_files"] if len({x.split("/")[0] for x in g}) > 1)
    if len(by_label) < 20 and len(rows) > 100:
        S["warning"] = ("Almost all files share one label: the names are not sign labels (e.g. CERTH 'glossesNNNN'). "
                        "Give the label list with --labels, or the subset cannot keep dev and holdout apart.")
    S["licence"] = collections.Counter(r.get("licence", "unknown") for r in rows).most_common()
    (out / "summary.json").write_text(json.dumps(S, ensure_ascii=False, indent=1), encoding="utf-8")
    md = [f"# Video inventory: {S['files']} files, {S['categories']} folders", "",
          f"- labels: {S['labels']} different (after normalising), {S['phrases']} of them are phrases (more than one word)",
          f"- one label in several files: {S['labels_with_several_files']} labels",
          f"- identical files: {S['identical_groups']} groups; near-identical pictures: {S['near_identical_count']} pairs",
          f"- unreadable: {S['unreadable']}; no body found: {S['no_body_found']}; more than one person: {S['more_than_one_person']}",
          f"- wrists mostly outside the picture: {S['wrists_often_outside']}",
          f"- resolutions: {S['resolutions']}", f"- frame rates: {S['fps_values']}", f"- codecs: {S['codecs']}",
          f"- licence: {S['licence']}", "", "| measure | min | p10 | median | p90 | max |", "|---|---|---|---|---|---|"]
    for k in ("duration", "brightness", "contrast", "sharpness", "motion", "bg_std", "shoulder_frac", "wrists_inside", "head_inside"):
        d = S.get(k)
        if d:
            md.append(f"| {k} | {d['min']} | {d['p10']} | {d['median']} | {d['p90']} | {d['max']} |")
    (out / "summary.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
