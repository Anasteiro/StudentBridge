"""Test-retest stability: the same video, changed in a way that should NOT change the sign, tracked again.

    python tools/eval/stability.py baseline_track_py baseline_track_py_crf35            (stronger compression)
    python tools/eval/stability.py baseline_track_py baseline_track_py_s075             (3/4 resolution)
    python tools/eval/stability.py baseline_track_py baseline_track_py_flip --flip      (mirrored video)

For a mirrored video the correct answer is known exactly: the same motion with the hands swapped and x
negated. Any difference is measurement error of the tracking + conversion chain (or a hand-identity error).
For compression and resolution the motion should not change at all. These give a LOWER bound on tracking
noise without any ground truth; they cannot show errors that are the same in both versions.
Outputs per video and a summary into eval_runs/<variant run>/stability.json.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import metrics as M  # noqa: E402
from serve import safe_name  # noqa: E402

RUNS = HERE.parents[1] / "eval_runs"
FLIPX = np.array([-1.0, 1.0, 1.0])


def compare(fa, fb, flip):
    out = {"pairs": 0, "found_both": 0, "found_one": 0, "h_dist": [], "finger_deg": [], "palm_deg": [], "t_dist": [], "side_swapped": 0}
    for a, b in zip(fa, fb):
        for side in M.SIDES:
            sb = ("Left" if side == "Right" else "Right") if flip else side
            ha, hb = (a.get("h") or {}).get(side), (b.get("h") or {}).get(sb)
            ta = ((a.get("a") or {}).get(side) or {}).get("t")
            tb = ((b.get("a") or {}).get(sb) or {}).get("t")
            if bool(ha) != bool(hb):
                out["found_one"] += 1
            if ha and hb and len(ha) == 63 and len(hb) == 63:
                out["found_both"] += 1
                A, B = M.pts21(ha), M.pts21(hb)
                if flip:
                    B = B * FLIPX
                out["h_dist"].append(float(np.mean(np.linalg.norm(A - B, axis=1))))
                ang = [float(M.angle(A[j] - A[i], B[j] - B[i])) for _, i, j in M.CHAIN]
                out["finger_deg"].append(float(np.mean(ang)))
                _, na = M.palm_basis(A[0], A[5], A[9], A[17])
                _, nb = M.palm_basis(B[0], B[5], B[9], B[17])
                # B was mirrored back above, so both describe the same hand: the normals should agree
                out["palm_deg"].append(float(M.angle(na, nb)))
            if ta and tb:
                tb2 = np.asarray(tb) * (FLIPX if flip else 1)
                out["t_dist"].append(float(np.linalg.norm(np.asarray(ta) - tb2)))
                if flip:
                    other = ((b.get("a") or {}).get(side) or {}).get("t")
                    if other is not None and np.linalg.norm(np.asarray(ta) - np.asarray(other) * FLIPX) < 0.5 * np.linalg.norm(np.asarray(ta) - tb2):
                        out["side_swapped"] += 1
            out["pairs"] += 1
    res = {"pairs": out["pairs"], "found_both": out["found_both"],
           "found_disagree": out["found_one"] / out["pairs"] if out["pairs"] else None,
           "h_dist": M.mean(out["h_dist"]), "finger_deg": M.mean(out["finger_deg"]),
           "finger_deg_p90": M.pct(out["finger_deg"], 90), "palm_deg": M.mean(out["palm_deg"]),
           "t_dist": M.mean(out["t_dist"])}
    if flip:
        res["side_swapped"] = out["side_swapped"]
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("base")
    ap.add_argument("variant")
    ap.add_argument("--flip", action="store_true")
    a = ap.parse_args()
    jb = json.loads((RUNS / a.base / "job.json").read_text(encoding="utf-8"))
    rows = []
    for it in jb["items"]:
        pa, pb = RUNS / a.base / "raw" / safe_name(it["id"]), RUNS / a.variant / "raw" / safe_name(it["id"])
        if not pa.exists() or not pb.exists():
            continue
        ra, rb = json.loads(pa.read_text(encoding="utf-8")), json.loads(pb.read_text(encoding="utf-8"))
        if not ra.get("ok") or not rb.get("ok"):
            continue
        rows.append({"id": it["id"], **compare(ra["frames"], rb["frames"], a.flip)})
    keys = [k for k in rows[0] if k not in ("id", "pairs", "found_both")] if rows else []
    summ = {k: {"median": M.pct([r[k] for r in rows], 50), "mean": M.mean([r[k] for r in rows]), "p90": M.pct([r[k] for r in rows], 90)} for k in keys}
    out = {"base": a.base, "variant": a.variant, "flip": a.flip, "videos": len(rows), "summary": summ, "per_video": rows}
    (RUNS / a.variant / "stability.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "per_video"}, indent=1))


if __name__ == "__main__":
    main()
