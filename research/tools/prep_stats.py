"""What clipprep.prepare does to the library: durations before/after per source, gap frames filled."""
import json, sys, glob, statistics as st, collections
sys.path.insert(0, sys.argv[2])
import clipprep
by = collections.defaultdict(list)
for f in glob.glob(sys.argv[1] + "/poses/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    if not d.get("frames"): continue
    p = clipprep.prepare(d)
    src = str(d.get("source", "")).split(":")[0][:10]
    by[src].append((len(d["frames"]), len(p["frames"]), (p.get("prep") or {}).get("gaps_filled", 0)))
for src, v in sorted(by.items(), key=lambda kv: -len(kv[1])):
    b = [x for x, _, _ in v]; a = [y for _, y, _ in v]
    print(f"{src:11s} n={len(v):5d} median {st.median(b)/25:.2f}s -> {st.median(a)/25:.2f}s  total {sum(b)/25/60:.1f} -> {sum(a)/25/60:.1f} min  trimmed {sum(1 for x,y,_ in v if y<x)}  min after {min(a)/25:.2f}s  clips with gaps filled {sum(1 for *_,g in v if g)}")
