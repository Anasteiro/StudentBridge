"""Score finger-easing runs: SA1 hand-shape error and finger jitter (mean angular acceleration of finger bones,
degrees per frame^2 at the replay rate), avatar vs the clip itself. Run from signbridge/:
    python ../research/tools/ease_report.py ease_base ease_1e-12 ..."""
import json, statistics as st, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, "tools/eval")
import fidelity as F
from serve import safe_name


def jitter(seq):
    """median over hands/bones of mean |second difference| of the finger directions, in degrees"""
    out = []
    for side in ("Left", "Right"):
        series = [fr.get("finger_dirs_local", {}).get(side) for fr in seq]
        keys = next((list(s) for s in series if s), [])
        for k in keys:
            v = [s[k] for s in series if s and k in s]
            if len(v) < 5:
                continue
            V = np.array(v, dtype=float)
            d = np.degrees(np.arccos(np.clip((V[1:] * V[:-1]).sum(1), -1, 1)))
            out.append(float(np.mean(np.abs(np.diff(d)))))
    return float(np.median(out)) if out else None


for run in sys.argv[1:]:
    rd = Path("eval_runs") / run
    job = json.loads((rd / "job.json").read_text(encoding="utf-8"))
    res = {}
    for it in job["items"]:
        p = rd / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if not rec.get("ok"):
            continue
        clip = json.loads(Path(it["clip"]).read_text(encoding="utf-8"))
        src = F.from_clip(clip)
        av = F.from_rig_run(rec["prod"], clip=clip)
        c = F.compare_sequences(src, av)
        kind = it.get("source_kind")
        r = res.setdefault(kind, {"hs": [], "jit": [], "srcjit": [], "pass": 0, "n": 0})
        r["n"] += 1
        r["pass"] += bool(c.get("passed"))
        if c.get("handshape_deg") is not None:
            r["hs"].append(c["handshape_deg"])
        j, sj = jitter(av), jitter(src)
        if j is not None and sj is not None:
            r["jit"].append(j); r["srcjit"].append(sj)
    line = []
    for kind, r in sorted(res.items()):
        jt = f", jitter {st.median(r['jit']):.2f} vs clip {st.median(r['srcjit']):.2f}" if r["jit"] else ""
        line.append(f"{kind}: hand {st.median(r['hs']):.1f} deg, pass {r['pass']}/{r['n']}{jt}")
    print(run, " | ".join(line))
