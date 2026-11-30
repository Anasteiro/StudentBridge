"""Run the fixed Phase 5 demo list (demo_sentences.txt) through the GSL plan: every line, good and bad.
    python tools/eval/phase5/demo_run.py [path/to/library.json]
"""
import sys,os,pathlib,json
os.environ["LLM"]="off"
sys.path.insert(0,"server")
import matcher, gslplan
lib=matcher.SignLibrary(pathlib.Path("" + (sys.argv[1] if len(sys.argv) > 1 else "server/signs/library.json") + ""))
for line in open(pathlib.Path(__file__).with_name("demo_sentences.txt"),encoding="utf-8"):
    if line.startswith("#") or not line.strip(): continue
    plan,toks=gslplan.build(lib,line.strip())
    out=" ".join((t.get("gloss") or ("«"+t.get("word","")+"»")) + ("~" if (t.get("nm") or {}).get("head")=="shake" else "") for t in toks)
    rules=[r["rule"] for c in plan["clauses"] for r in c["rules"]]
    print(f"{line.strip():<52} → {out}   {rules} conf={plan['confidence']}")
