"""How much of each recorded sign is preparation (hands rising from rest) and retraction (falling back)?
Wrist targets a[side].t are in arm lengths relative to the shoulder; y < ~-0.75 means the hand hangs low."""
import json, sys, glob, statistics as st, collections
signs = sys.argv[1]
by = collections.defaultdict(list)
LOW = -0.70
for f in glob.glob(signs + "/poses/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    fr = d["frames"]
    if len(fr) < 5 or "letter" in d.get("id", ""): continue
    src = str(d.get("source", "")).split(":")[0][:12]
    # active = some wrist present and above LOW
    act = []
    for x in fr:
        ys = [a["t"][1] for a in (x.get("a") or {}).values() if a and a.get("t")]
        act.append(bool(ys) and max(ys) > LOW)
    if not any(act): by[src].append((len(fr), 0, 0)); continue
    first = act.index(True); last = len(act) - 1 - act[::-1].index(True)
    by[src].append((len(fr), first, len(fr) - 1 - last))
for src, v in by.items():
    n = [a for a, b, c in v]; pre = [b for a, b, c in v]; post = [c for a, b, c in v]
    share = [(b + c) / a for a, b, c in v]
    print(f"{src:14s} n={len(v):5d} median frames {st.median(n):5.0f}  low-hand frames at start {st.median(pre):4.0f} end {st.median(post):4.0f}  median share low {st.median(share):.2f}  never-up {sum(1 for a,b,c in v if b==a)}")
