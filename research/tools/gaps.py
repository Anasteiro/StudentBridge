"""Structure of missing-hand gaps: per side and channel (a = arm target, h = hand points), leading / interior / trailing."""
import json, sys, glob, collections
signs = sys.argv[1]
st = collections.Counter(); lens = collections.Counter(); files = collections.Counter()
for f in glob.glob(signs + "/poses/*.json"):
    d = json.load(open(f, encoding="utf-8")); fr = d["frames"]
    if "letter" in d.get("id", ""): continue
    src = str(d.get("source", "")).split(":")[0][:10]
    hit = set()
    for ch in ("a", "h"):
        for side in ("Left", "Right"):
            pres = [bool((x.get(ch) or {}).get(side)) for x in fr]
            if not any(pres): continue
            i0 = pres.index(True); i1 = len(pres) - 1 - pres[::-1].index(True)
            if i0: st[(src, ch, "lead")] += 1
            if i1 < len(pres) - 1: st[(src, ch, "trail")] += 1
            run = 0
            for p in pres[i0:i1 + 1]:
                if not p: run += 1
                elif run:
                    st[(src, ch, "interior")] += 1; lens[min(run, 20)] += 1; hit.add(src); run = 0
    for s in hit: files[s] += 1
for k in sorted(st): print(k, st[k])
print("interior gap lengths (frames, 20=20+):", sorted(lens.items()))
print("files with an interior gap:", files)
