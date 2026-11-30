"""Research idea 1 check: does RTMW3D-x's depth know which way an arm bone points (towards or away from the camera)?

    python tools/eval/z3d_check.py loop_pc_rtmw3d_loop          (a closed-loop run tracked with --rtmw3d)

The closed loop knows the truth. For every frame where a bone clearly leaves the picture plane (true depth change
over 0.2 shoulder widths, where the sign matters), compare the sign RTMW3D gives with the true sign, for both
possible directions of the model's z axis. Also: the same for MediaPipe's body model (the cue used today) and the
correlation of each with the true depth change. Prints JSON; changes nothing.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "server"))


def main(run):
    import run as R
    import lift3d
    from serve import safe_name
    src = R.RUNS / run
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    rows = {"elbow": [], "wrist": []}                       # (true dz, rtmw3d dz or nan, body-model dz or nan)
    clips = 0
    recs = []
    for it in job["items"]:
        p = src / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if not rec.get("ok") or not rec.get("truth"):
            continue
        clips += 1
        recs.append(rec)
        for tr, r in zip(rec["truth"], rec.get("raws") or []):
            for side in lift3d.SIDES:
                s = tr.get(side)
                if not s or not s.get("E"):
                    continue
                S, E, W = (np.asarray(s[k], float) for k in ("S", "E", "W"))
                sw = rec["geometry"][side]["sw"] if rec.get("geometry", {}).get(side) else 1.0
                ce, cw = lift3d._cue3d(r, side)
                be = bw = None
                Wd = r.get("poseWorld")
                if Wd:
                    sh, el, wr = lift3d.POSE[side]
                    sww = float(np.linalg.norm(np.subtract(Wd[11], Wd[12]))) or 1e-6
                    be = (lift3d._toward(Wd, el) - lift3d._toward(Wd, sh)) / sww
                    bw = (lift3d._toward(Wd, wr) - lift3d._toward(Wd, el)) / sww
                nan = float("nan")
                rows["elbow"].append(((E[2] - S[2]) / sw, nan if ce is None else ce, nan if be is None else be))
                rows["wrist"].append(((W[2] - E[2]) / sw, nan if cw is None else cw, nan if bw is None else bw))
    out = {"run": run, "clips": clips, "Z3D_TOWARD_in_code": lift3d.Z3D_TOWARD}
    for bone, v in rows.items():
        a = np.asarray(v, float).reshape(-1, 3)
        clear = np.abs(a[:, 0]) > 0.2
        res = {"frames": int(len(a)), "frames_sign_matters": int(clear.sum())}
        for j, name in ((1, "rtmw3d"), (2, "body_model")):
            ok = clear & ~np.isnan(a[:, j])
            if ok.sum() < 10:
                res[name] = {"frames": int(ok.sum())}
                continue
            agree = float(np.mean(np.sign(a[ok, j]) == np.sign(a[ok, 0])))
            both = ~np.isnan(a[:, j])
            res[name] = {"frames": int(ok.sum()), "sign_agrees": round(agree, 3),
                         "sign_agrees_if_axis_flipped": round(1 - agree, 3),
                         "corr_with_true_dz": round(float(np.corrcoef(a[both, j], a[both, 0])[0, 1]), 3)}
        out[bone] = res
    # end to end: the sign the lift finally chose (prior + cue + continuity), per cue, against the truth
    prof = lift3d.signer_lengths([(r["raws"], r.get("width") or r["size"][0], r.get("height") or r["size"][1]) for r in recs])
    has3d = any(x.get("z3d") for r in recs for x in r.get("raws") or [])
    for cue in ("body", "rtmw3d", "both") if has3d else ("body",):
        hit = {"elbow": [], "wrist": []}
        for rec in recs:
            arms, info = lift3d.lift(rec["raws"], rec.get("width") or rec["size"][0], rec.get("height") or rec["size"][1],
                                     yaw=False, lengths=prof, cue=cue)
            if not info.get("ok"):
                continue
            for tr, a in zip(rec["truth"], arms):
                for side in lift3d.SIDES:
                    s, g = tr.get(side), a.get(side)
                    if not s or not s.get("E") or not g or "e" not in g:
                        continue
                    sw = rec["geometry"][side]["sw"]
                    tz_e = (s["E"][2] - s["S"][2]) / sw
                    tz_w = (s["W"][2] - s["E"][2]) / sw
                    if abs(tz_e) > 0.2:
                        hit["elbow"].append(np.sign(g["e"][2]) == np.sign(tz_e))
                    if abs(tz_w) > 0.2:
                        hit["wrist"].append(np.sign(g["t"][2] - g["e"][2]) == np.sign(tz_w))
        out[f"lift_sign_correct_{cue}"] = {k: round(float(np.mean(v)), 3) if v else None for k, v in hit.items()}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
