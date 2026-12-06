"""Finger jitter of replay runs: per finger bone, the angle the bone's world direction turns between replay steps (60 Hz); jitter is
the mean |change| of that angle from step to step (deg/step^2), median over bones and clips. 'instant' = the
targets themselves (no easing), the most jitter easing could let through. Run from signbridge/."""
import glob, json, statistics as st, sys
import numpy as np

def ang(a, b):
    return np.degrees(np.arccos(np.clip((a * b).sum(-1) / (np.linalg.norm(a, axis=-1) * np.linalg.norm(b, axis=-1) + 1e-9), -1, 1)))

def jit(steps):
    out = []
    for side in ("Left", "Right"):
        qs = [s.get(side, {}).get("dirs", {}) for s in steps]
        bones = [k for k in (qs[len(qs) // 2] or {}) if any(f in k for f in ("Index", "Middle", "Ring", "Little", "Thumb"))]
        for b in bones:
            v = [q[b] for q in qs if b in q]
            if len(v) < 10: continue
            V = np.array(v, float); d = ang(V[1:], V[:-1])
            out.append(float(np.mean(np.abs(np.diff(d)))))
    return float(np.median(out)) if out else None

for run in sys.argv[1:]:
    acc = {}
    job = json.load(open(f"eval_runs/{run}/job.json", encoding="utf-8"))
    kind = {it["id"]: it.get("source_kind") for it in job["items"]}
    from serve import safe_name  # noqa
    for it in job["items"]:
        try: r = json.load(open(f"eval_runs/{run}/raw/{safe_name(it['id'])}", encoding="utf-8"))
        except OSError: continue
        if not r.get("ok"): continue
        for mode in ("prod", "instant"):
            j = jit(r[mode]["steps"])
            if j is not None: acc.setdefault((kind[it["id"]], mode), []).append(j)
    print(run, " | ".join(f"{k}/{m}: {st.median(v):.2f}" for (k, m), v in sorted(acc.items())))
