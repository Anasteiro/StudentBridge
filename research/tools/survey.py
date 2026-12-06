"""Library survey: which channels every pose recording carries, how long it is, how often hands go missing."""
import json, sys, collections, statistics as st
from pathlib import Path
signs = Path(sys.argv[1])
lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
print("library type:", type(lib).__name__, "entries:", len(lib) if hasattr(lib, '__len__') else '?')
items = lib.get("signs") or lib.get("entries") or lib if isinstance(lib, dict) else lib
sample = next(iter(items.items())) if isinstance(items, dict) else items[0]
print("sample entry:", json.dumps(sample, ensure_ascii=False)[:600])
keys = collections.Counter(); bkeys = collections.Counter(); qkeys = collections.Counter(); ekeys = collections.Counter()
durs = []; miss_any = []; both = 0; n = 0; fpsc = collections.Counter()
for f in sorted((signs / "poses").glob("*.json")):
    try: d = json.loads(f.read_text(encoding="utf-8"))
    except Exception: continue
    fr = d.get("frames") or []
    if not fr: continue
    n += 1; fpsc[d.get("fps")] += 1
    durs.append(len(fr) / (d.get("fps") or 25))
    ks = set(); 
    for x in fr: ks |= set(x)
    for k in ks: keys[k] += 1
    for x in fr[:1]:
        for k in (x.get("b") or {}): bkeys[k] += 1
        for k in (x.get("q") or {}): qkeys[k] += 1
        for k in (x.get("e") or x.get("x") or {}): ekeys[k] += 1
    sides = [set((x.get("h") or {}).keys()) | set((x.get("a") or {}).keys()) for x in fr]
    allsides = set().union(*sides)
    if len(allsides) == 2: both += 1
    if allsides:
        miss = sum(1 for s in sides if s != allsides) / len(sides)
        miss_any.append(miss)
print("pose files:", n, "fps:", fpsc.most_common(5))
print("frame keys (files containing):", keys.most_common())
print("q bones in first frame:", qkeys.most_common(12))
print("b keys:", bkeys.most_common(10)); print("expr keys:", ekeys.most_common(12))
print("duration s: median %.2f p10 %.2f p90 %.2f max %.2f" % (st.median(durs), sorted(durs)[len(durs)//10], sorted(durs)[9*len(durs)//10], max(durs)))
print("two-handed (some frame):", both)
print("files where a hand is missing in >20%% of frames: %d" % sum(1 for m in miss_any if m > 0.2))
