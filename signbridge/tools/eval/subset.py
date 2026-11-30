"""Choose a representative, versioned evaluation subset from an inventory (inventory.py output).

    python tools/eval/subset.py eval_runs/inventory_sts --n 160 --out eval_runs/subset_v1.json

How it chooses (deliberately NOT the easiest videos):
  1. every video gets a bin on six axes from the inventory: resolution, sharpness, brightness, amount of motion,
     signer size in the picture, and how often the wrists are inside the picture (low = incomplete visibility);
     sharpness/brightness/motion/size are split into thirds of THIS collection (low / mid / high);
  2. a greedy pass first covers every (axis, bin) pair at least `--min-per-bin` times, so the hard corners
     (blurred, dark, tiny signer, hands leaving the picture) are always in;
  3. the rest is filled with the least-represented bins, ties broken by a fixed random seed;
  4. dev / holdout split by LABEL (a label is never in both), about `--holdout` of the labels in holdout.
     Tune and debug on dev only; run holdout once per candidate system and report it unchanged.
Two-handed signs, crossings and complex handshapes cannot be read off the inventory; they are measured by the
first tracking run (metrics.overlap, id_switch, joint_bad) and reported per subset item, so the subset can be
checked and, if needed, re-balanced as subset_v2 - never silently edited.
"""
import argparse
import collections
import hashlib
import json
import random
import sys
from pathlib import Path

import numpy as np

AXES = ("res", "sharp", "bright", "motion", "size", "wrists")


def bins(rows):
    def tertile(key):
        v = [r[key] for r in rows if isinstance(r.get(key), (int, float))]
        if len(v) < 3:
            return lambda x: "na"
        a, b = np.percentile(v, [33.3, 66.7])
        return lambda x: "na" if not isinstance(x, (int, float)) else ("low" if x <= a else "mid" if x <= b else "high")
    sharp, bright, motion, size = tertile("sharpness"), tertile("brightness"), tertile("motion"), tertile("shoulder_frac")
    out = {}
    for r in rows:
        h = r.get("height") or 0
        res = "<=240p" if h <= 260 else "<=480p" if h <= 500 else "<=720p" if h <= 740 else ">720p"
        w = r.get("wrists_inside")
        wr = "na" if not isinstance(w, (int, float)) else ("partly" if w < 0.75 else "inside")
        out[r["rel"]] = {"res": res, "sharp": sharp(r.get("sharpness")), "bright": bright(r.get("brightness")),
                         "motion": motion(r.get("motion")), "size": size(r.get("shoulder_frac")), "wrists": wr}
    return out


def select(rows, n, seed=7, min_per_bin=3):
    rnd = random.Random(seed)
    ok = [r for r in rows if not r.get("probe_error") and not r.get("decode_error") and (r.get("pose_found", 1) or 0) > 0]
    B = bins(ok)
    pool = sorted(ok, key=lambda r: r["rel"])
    rnd.shuffle(pool)
    chosen, count = [], collections.Counter()
    # 1. cover every bin
    need = collections.Counter({(ax, B[r["rel"]][ax]): min_per_bin for r in pool for ax in AXES})
    while len(chosen) < n:
        best, gain = None, 0
        for r in pool:
            if r in chosen:
                continue
            g = sum(1 for ax in AXES if need[(ax, B[r["rel"]][ax])] > 0)
            if g > gain:
                best, gain = r, g
        if not best:
            break
        chosen.append(best)
        for ax in AXES:
            k = (ax, B[best["rel"]][ax])
            need[k] = max(0, need[k] - 1)
            count[k] += 1
    # 2. fill with the least represented bins
    while len(chosen) < min(n, len(pool)):
        best = min((r for r in pool if r not in chosen),
                   key=lambda r: (sum(count[(ax, B[r["rel"]][ax])] for ax in AXES), rnd.random()))
        chosen.append(best)
        for ax in AXES:
            count[(ax, B[best["rel"]][ax])] += 1
    return chosen, B, count


def split_of(label_norm: str, holdout: float) -> str:
    h = int(hashlib.sha1(label_norm.encode("utf-8")).hexdigest()[:8], 16) / 0xFFFFFFFF
    return "holdout" if h < holdout else "dev"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inventory")
    ap.add_argument("--n", type=int, default=160)
    ap.add_argument("--holdout", type=float, default=0.3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--min-per-bin", type=int, default=3)
    ap.add_argument("--root", default="", help="the folder the inventory was made of (default: read from the inventory)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--exclude", nargs="*", default=[],
                    help="earlier subset files: their videos (same file content, or same path) are never picked again")
    a = ap.parse_args()
    inv = Path(a.inventory)
    rows = [json.loads(l) for l in (inv / "inventory.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    root = Path(a.root) if a.root else Path(json.loads((inv / "root.json").read_text(encoding="utf-8"))["root"])
    seen_sha, seen_rel = set(), set()
    for f in a.exclude:
        for v in json.loads(Path(f).read_text(encoding="utf-8")).get("videos", []):
            if v.get("sha256"):
                seen_sha.add(v["sha256"])
            seen_rel.add(v["id"].replace("\\", "/").split("/", 1)[-1] if "/" in v["id"] else v["id"])
            seen_rel.add(v["id"].replace("\\", "/"))
    if a.exclude:
        before = len(rows)

        def used(r):
            rel = r["rel"].replace("\\", "/")
            return (r.get("sha256") and r["sha256"] in seen_sha) or rel in seen_rel or rel.split("/", 1)[-1] in seen_rel
        rows = [r for r in rows if not used(r)]
        print(f"excluded {before - len(rows)} videos already used in {len(a.exclude)} earlier subset(s)")
    chosen, B, count = select(rows, a.n, a.seed, a.min_per_bin)
    # dev / holdout must not share signs. Normally split by label; if the labels are not real sign labels
    # (almost all identical, as CERTH folder names are without their gloss list) split by signer instead,
    # and say so in the subset file.
    import re as _re
    labels = {r["label_norm"] for r in chosen}
    split_by = "label"
    if len(labels) < max(5, len(chosen) // 10):
        split_by = "signer" if all(_re.search(r"signer\d+", r["rel"]) for r in chosen) else "category"
        print(f"WARNING: only {len(labels)} different labels among {len(chosen)} videos - splitting by {split_by}.")

    def key(r):
        if split_by == "label":
            return r["label_norm"]
        if split_by == "signer":
            return _re.search(r"signer\d+", r["rel"]).group(0)
        return r["category"]
    vids = []
    for r in sorted(chosen, key=lambda r: r["rel"]):
        vids.append({"id": r["rel"], "path": str(root / r["rel"]), "kind": r.get("kind", "video"), "label": r["label"],
                     "label_norm": r["label_norm"], "category": r["category"], "split": split_of(key(r), a.holdout),
                     "bins": B[r["rel"]], "sha256": r.get("sha256"), "licence": r.get("licence", "unknown"),
                     "source": r.get("source", "unknown")})
    version = hashlib.sha256(json.dumps([[v["id"], v["sha256"], v["split"]] for v in vids]).encode()).hexdigest()[:12]
    sub = {"version": version, "made_from": str(inv), "params": vars(a), "videos": vids,
           "coverage": {f"{ax}={b}": c for (ax, b), c in sorted(count.items())},
           "splits": dict(collections.Counter(v["split"] for v in vids)), "split_by": split_by,
           "excluded_from": [str(f) for f in a.exclude],
           "note": "Do not edit by hand: make a new version with different parameters. Tune on dev only."}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(sub, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"subset {version}: {len(vids)} items, {sub['splits']} (split by {split_by})")
    if len(sub["splits"]) < 2:
        print("WARNING: everything landed in one split - change --holdout or check the labels.")
    for k, c in sub["coverage"].items():
        print(f"   {k}: {c}")


if __name__ == "__main__":
    main()
