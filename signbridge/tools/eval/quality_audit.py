"""Is the feeder's quality score meaningful? Compares it with independent, physically grounded checks.

    python tools/eval/quality_audit.py --library server/signs [--takes server/feeder_data/takes] --out eval_runs/quality_audit

For every video-tracked recording (source "dataset:...") it recomputes, from the stored frames alone:
  bone_cv3d   how much the hand's bone lengths change over the clip (a real hand: ~0)
  joint_bad   share of hand frames with an impossible finger joint
  palm_flips  palm turning over 90 degrees in 1/25 s
  jit_h       acceleration of the hand points
  hand_share  share of frames that carry a hand at all
and reports how these relate to the stored dataset_score, agreeing_takes, spread and the doubtful flag
(Spearman rank correlation; no claim of calibration). Read only.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "server"))
import metrics as M  # noqa: E402


def clip_checks(frames):
    out = {"frames": len(frames)}
    bones, bad, flips, n_hand = [], 0, 0, 0
    seq = {s: [] for s in M.SIDES}
    prev_n = {}
    for f in frames:
        has = False
        for s in M.SIDES:
            h = (f.get("h") or {}).get(s)
            if not h or len(h) != 63:
                seq[s].append(None)
                prev_n[s] = None
                continue
            has = True
            P = M.pts21(h)
            pl = np.linalg.norm(P[9] - P[0]) or 1e-6
            bones.append((s, [np.linalg.norm(P[b] - P[a]) / pl for a, b in M.SEGMENTS]))
            bad += M.implausible_joints(P)
            _, n = M.palm_basis(P[0], P[5], P[9], P[17])
            if prev_n.get(s) is not None and float(M.angle(prev_n[s], n)) > 90:
                flips += 1
            prev_n[s] = n
            seq[s].append(h)
        n_hand += has
    cvs = []
    for s in M.SIDES:
        B = np.asarray([b for side, b in bones if side == s])
        if len(B) >= 5:
            cvs.append(float(np.mean(B.std(0) / np.maximum(B.mean(0), 1e-6))))
    nh = sum(1 for _ in bones)
    out["bone_cv3d"] = float(np.mean(cvs)) if cvs else None
    out["joint_bad"] = bad / nh if nh else None
    out["palm_flips"] = flips
    out["jit_h"] = M.mean([M.jitter(seq[s]) for s in M.SIDES])
    out["hand_share"] = n_hand / len(frames) if frames else None
    return out


def spearman(x, y):
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(pairs) < 8:
        return None, len(pairs)
    a, b = np.asarray(pairs, float).T
    ra, rb = a.argsort().argsort(), b.argsort().argsort()
    return round(float(np.corrcoef(ra, rb)[0, 1]), 3), len(pairs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--library", required=True)
    ap.add_argument("--takes", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    lib = Path(a.library)
    lex = {}
    lp = lib / "lexicon.json"
    if lp.exists():
        L = json.loads(lp.read_text(encoding="utf-8"))
        for sid, rec in L.get("signs", {}).items():
            for v in rec.get("versions", []):
                lex[Path(v["file"]).stem] = (v.get("quality") or {})
    rows = []
    for f in sorted((lib / "poses").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        if not str(j.get("source", "")).startswith("dataset:"):
            continue
        r = {"id": f.stem, "dataset_score": j.get("dataset_score"), "takes": j.get("takes"),
             "agreeing": j.get("agreeing_takes"), "spread": j.get("spread")}
        q = lex.get(f.stem, {})
        d = q.get("doubtful")
        r["doubtful"] = (d.get("value") if isinstance(d, dict) else d)
        r.update(clip_checks(j.get("frames") or []))
        rows.append(r)
    res = {"recordings": len(rows)}
    sc = [r["dataset_score"] for r in rows if r["dataset_score"] is not None]
    if sc:
        res["score_distribution"] = {"min": min(sc), "p10": float(np.percentile(sc, 10)), "median": float(np.median(sc)),
                                     "p90": float(np.percentile(sc, 90)), "max": max(sc),
                                     "share_above_0.9": sum(1 for s in sc if s > 0.9) / len(sc)}
    res["takes_distribution"] = {str(k): sum(1 for r in rows if r["takes"] == k) for k in sorted({r["takes"] for r in rows if r["takes"] is not None})}
    corr = {}
    for q in ("dataset_score", "spread", "agreeing"):
        for m in ("bone_cv3d", "joint_bad", "palm_flips", "jit_h", "hand_share"):
            c, n = spearman([r[q] for r in rows], [r[m] for r in rows])
            corr[f"{q}~{m}"] = {"rho": c, "n": n}
    res["spearman"] = corr
    # doubtful vs not: medians of the independent checks
    grp = {}
    for flag in (True, False):
        g = [r for r in rows if bool(r["doubtful"]) == flag]
        grp["doubtful" if flag else "not_doubtful"] = {"n": len(g), **{m: (float(np.median([r[m] for r in g if r[m] is not None])) if any(r[m] is not None for r in g) else None)
                                                                       for m in ("bone_cv3d", "joint_bad", "palm_flips", "jit_h", "hand_share")}}
    res["doubtful_groups"] = grp
    # takes: does the score pick the take the independent checks prefer?
    if a.takes and Path(a.takes).is_dir():
        picks, agree = 0, 0
        trows = []
        for d in sorted(p for p in Path(a.takes).iterdir() if p.is_dir()):
            ts = []
            for f in d.glob("*.json"):
                t = json.loads(f.read_text(encoding="utf-8"))
                c = clip_checks(t.get("frames") or [])
                ts.append((t.get("score"), c))
                trows.append({"sign": d.name, "score": t.get("score"), **c})
            ts = [t for t in ts if t[0] is not None and t[1]["bone_cv3d"] is not None]
            if len(ts) >= 3:
                picks += 1
                by_score = max(range(len(ts)), key=lambda i: ts[i][0])
                by_bone = min(range(len(ts)), key=lambda i: ts[i][1]["bone_cv3d"])
                agree += by_score == by_bone
        res["takes"] = {"takes": len(trows), "signs_with_3plus": picks, "score_picks_most_stable_hand": agree}
        for m in ("bone_cv3d", "joint_bad", "jit_h", "hand_share"):
            c, n = spearman([r["score"] for r in trows], [r[m] for r in trows])
            res["takes"][f"score~{m}"] = {"rho": c, "n": n}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "recordings.json").write_text(json.dumps(rows, ensure_ascii=False, indent=0), encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
