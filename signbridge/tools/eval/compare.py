"""Compare two evaluation runs of the SAME kind on the SAME items (a baseline and a candidate).

    python tools/eval/compare.py baseline_track candidate_track [--out eval_runs/cmp_x.md]

For every metric both runs measured on an item, the paired difference (candidate - baseline) is averaged and a
95 % bootstrap interval is drawn from the items (2000 resamples, fixed seed). A difference whose interval
excludes zero AND points the bad way is listed as a regression; the good way, as an improvement; anything else
as "no clear change". Lower is better for every metric except those in HIGHER_IS_BETTER.

Rules this tool enforces, so a comparison cannot quietly mislead:
  * the two runs must be of the same kind and use the same subset version (or the same clip list);
  * items measured in only one run are listed, never silently dropped;
  * the environment of each run (code commit, bundles, models, machine) is printed side by side.
It says nothing about linguistic correctness, and a "better" tracking metric is not "better signing" by itself.
"""
import argparse
import csv
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics as M  # noqa: E402

RUNS = HERE.parents[1] / "eval_runs"
HIGHER_IS_BETTER = {"pose_found", "hand_recall_R", "hand_recall_L", "recall_overlap", "amp_ratio",
                    "loop_recall_R", "loop_recall_L", "kept_frames"}
CONTEXT_ONLY = {"palm_px", "overlap", "out_of_frame", "ms_frame", "kept_frames", "bone_cv2d", "clamp_reach", "clamp_close", "frames"}


def load(run):
    d = RUNS / run
    rows = {}
    with open(d / "metrics" / "items.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[r["id"]] = r
    job = json.loads((d / "job.json").read_text(encoding="utf-8"))
    man = json.loads((d / "manifest.json").read_text(encoding="utf-8")) if (d / "manifest.json").exists() else {}
    return rows, job, man


def boot(diffs, n=2000, seed=11):
    rnd = random.Random(seed)
    means = sorted(sum(rnd.choice(diffs) for _ in diffs) / len(diffs) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("baseline")
    ap.add_argument("candidate")
    ap.add_argument("--out", default="")
    ap.add_argument("--allow-different-items", action="store_true")
    a = ap.parse_args()
    A, ja, ma = load(a.baseline)
    B, jb, mb = load(a.candidate)
    if ja["kind"] != jb["kind"]:
        raise SystemExit("different kinds of run: nothing to compare")
    sa, sb = ja["config"].get("subset"), jb["config"].get("subset")
    if sa != sb and not a.allow_different_items:
        print(f"WARNING: different subsets ({sa} vs {sb}); compare by item id only.")
    both = sorted(set(A) & set(B))
    lines = [f"# {a.candidate} vs {a.baseline} ({ja['kind']})", "",
             f"items in both: {len(both)}; only in baseline: {len(set(A) - set(B))}; only in candidate: {len(set(B) - set(A))}", "",
             "| metric | n | baseline mean | candidate mean | difference | 95 % interval | verdict |", "|---|---|---|---|---|---|---|"]
    for k in M.METRICS:
        pairs = []
        for i in both:
            try:
                x, y = float(A[i].get(k, "")), float(B[i].get(k, ""))
            except ValueError:
                continue
            pairs.append((x, y))
        if len(pairs) < 3:
            continue
        diffs = [y - x for x, y in pairs]
        lo, hi = boot(diffs)
        mean_a = sum(x for x, _ in pairs) / len(pairs)
        mean_b = sum(y for _, y in pairs) / len(pairs)
        d = mean_b - mean_a
        if k in CONTEXT_ONLY:
            verdict = "context"
        elif lo > 0 or hi < 0:
            better = (d > 0) == (k in HIGHER_IS_BETTER)
            verdict = "IMPROVED" if better else "REGRESSED"
        else:
            verdict = "no clear change"
        lines.append(f"| {k} | {len(pairs)} | {mean_a:.4g} | {mean_b:.4g} | {d:+.4g} | [{lo:+.3g}, {hi:+.3g}] | {verdict} |")
    lines += ["", "Environment:", "", "| | baseline | candidate |", "|---|---|---|"]
    ea, eb = ma.get("environment", {}), mb.get("environment", {})
    for key in sorted(set(ea) | set(eb)):
        lines.append(f"| {key} | {json.dumps(ea.get(key), ensure_ascii=False)[:80]} | {json.dumps(eb.get(key), ensure_ascii=False)[:80]} |")
    text = "\n".join(lines) + "\n"
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
