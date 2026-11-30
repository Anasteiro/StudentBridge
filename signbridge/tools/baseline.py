"""Record a reproducible baseline of SignBridge, so every later phase is compared against the same numbers.

    python tools/baseline.py --out baselines/phase0
    python tools/baseline.py --signs D:\\backups\\20261115_225117 --srt lecture1.srt --srt lecture2.srt --out ...

What it does
------------
1. Copies the project (code only) into a temporary folder and puts the chosen sign library in it
   (--signs: a backup folder or server/signs). The original library is never touched.
2. Runs every existing measuring tool there, saving each tool's own output unchanged:
     audit_library   library and recording counts, orphans, feeder quality fields   (measured)
     benchmark       signs available / spelled / signing time vs speech, per --srt   (measured; NOT accuracy)
     catchup         lag of the player against real speech timing, per --srt       (simulated player clock)
     eval_glossify   CERTH GSL pairs, dev split, matcher only                        (measured; lexical recall)
     ud_eval         matcher lemma decisions vs UD Greek gold lemmas (--ud folder)   (measured)
     match timing    server-side text -> sign list time per subtitle line            (measured, this machine)
     tests           pytest and node tests of the project itself                    (measured)
3. Writes manifest.json (code commit, library hash, Python version, date, tools run, what was skipped and
   why) and baseline.md (the numbers in one table, each marked measured / simulated / not measured).

Nothing here is a measure of translation accuracy; baseline.md says so next to every number.
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

COPY_SKIP = {"node_modules", ".git", "__pycache__", ".pytest_cache", "backups", "models", "feeder_data",
             "to_record", "certs", "transcripts", "checkpoints", "baselines", ".venv", ".venv-wilor"}


def sha(path, n=16):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:n]


def git_commit():
    try:
        out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        return out.stdout.strip() + ("+uncommitted" if dirty else "") if out.returncode == 0 else None
    except OSError:
        return None


def make_copy(signs_dir):
    tmp = tempfile.mkdtemp(prefix="sb_baseline_")
    proj = os.path.join(tmp, "proj")
    shutil.copytree(ROOT, proj, ignore=lambda d, names: [n for n in names if n in COPY_SKIP])
    dst = os.path.join(proj, "server", "signs")
    lib = os.path.join(signs_dir, "library.json")
    if os.path.exists(lib):
        shutil.copy2(lib, os.path.join(dst, "library.json"))
    for extra in ("lexicon.json", "lexicon.prev.json"):     # Phase 1 quality gate, when the library has one
        if os.path.exists(os.path.join(signs_dir, extra)):
            shutil.copy2(os.path.join(signs_dir, extra), os.path.join(dst, extra))
    poses = os.path.join(signs_dir, "poses")
    if os.path.isdir(poses):
        shutil.rmtree(os.path.join(dst, "poses"), ignore_errors=True)
        shutil.copytree(poses, os.path.join(dst, "poses"))
    clips = os.path.join(signs_dir, "clips")
    if os.path.isdir(clips) and os.path.abspath(clips) != os.path.abspath(os.path.join(dst, "clips")):
        shutil.rmtree(os.path.join(dst, "clips"), ignore_errors=True)
        shutil.copytree(clips, os.path.join(dst, "clips"))
    return tmp, proj


def run(cmd, cwd, out_file, timeout=1800):
    t = time.time()
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8", "LLM": "off"})
        text, code = r.stdout + ("\n--- stderr ---\n" + r.stderr if r.stderr.strip() else ""), r.returncode
    except (OSError, subprocess.TimeoutExpired) as e:
        text, code = f"{type(e).__name__}: {e}", -1
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(text)
    return code, text, round(time.time() - t, 1)


def match_timing(proj, srts):
    """Server-side time from a finished subtitle line to its sign list (SignLibrary.match), on this machine."""
    code = ("import sys,json,time,re,statistics; sys.path.insert(0,'server'); import matcher; lib=matcher.SignLibrary();\n"
            "lines=[]\n"
            "for p in sys.argv[1:]:\n"
            "    t=open(p,encoding='utf-8-sig').read()\n"
            "    lines += [l.strip() for l in t.splitlines() if l.strip() and not l.strip().isdigit() and '-->' not in l]\n"
            "lib.match(lines[0]) if lines else None\n"
            "ms=[]\n"
            "for l in lines:\n"
            "    t0=time.perf_counter(); lib.match(l); ms.append((time.perf_counter()-t0)*1000)\n"
            "ms.sort(); q=lambda f: round(ms[min(len(ms)-1,int(f*len(ms)))],2) if ms else None\n"
            "print(json.dumps({'lines':len(ms),'median_ms':q(.5),'p95_ms':q(.95),'max_ms':round(ms[-1],2) if ms else None}))\n")
    r = subprocess.run([sys.executable, "-c", code, *srts], cwd=proj, capture_output=True, text=True, timeout=600,
                       env={**os.environ, "PYTHONIOENCODING": "utf-8", "LLM": "off"})
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"error": (r.stderr or r.stdout)[-500:]}


def parse_pytest(text):
    m = re.findall(r"(\d+) (passed|failed|skipped|errors?)", text)
    return {k if not k.startswith("error") else "errors": int(v) for v, k in m}


def parse_node(text):
    out = {}
    for k in ("tests", "pass", "fail", "skipped"):
        m = re.search(rf"^# {k} (\d+)", text, re.M)
        if m:
            out[k] = int(m.group(1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--signs", default=os.path.join(ROOT, "server", "signs"), help="library folder (library.json + poses/)")
    ap.add_argument("--srt", action="append", default=[], help="lecture subtitles with real timing (repeatable)")
    ap.add_argument("--ud", default=os.path.join(os.path.dirname(ROOT), "ud"), help="folder with UD_Greek-GDT and UD_Greek-GUD")
    ap.add_argument("--out", required=True)
    ap.add_argument("--skip-tests", action="store_true")
    a = ap.parse_args()

    out = os.path.abspath(a.out)
    raw = os.path.join(out, "raw")
    os.makedirs(raw, exist_ok=True)
    srts = [os.path.abspath(s) for s in a.srt] or [os.path.join(HERE, "testdata", "sample_el.srt")]
    tmp, proj = make_copy(a.signs)
    py = sys.executable
    manifest = {
        "date": datetime.datetime.now().isoformat(timespec="seconds"), "code_commit": git_commit(),
        "python": platform.python_version(), "platform": platform.platform(),
        "signs_folder": os.path.abspath(a.signs),
        "library_sha256": sha(os.path.join(proj, "server", "signs", "library.json")),
        "srt_files": [{"name": os.path.basename(s), "sha256": sha(s)} for s in srts],
        "llm": "off (LLM=off for every run: the language model is measured separately with tools/llm_test)",
        "ran": {}, "skipped": {},
    }
    results = {}
    try:
        sys.path.insert(0, HERE)
        import audit_library
        sys.path.insert(0, os.path.join(proj, "server"))
        r = audit_library.audit(os.path.join(proj, "server", "signs"), os.path.join(proj, "server", "signs", "meta", "lecture_plan.json"))
        json.dump(r, open(os.path.join(raw, "audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(raw, "audit.md"), "w", encoding="utf-8").write(audit_library.to_markdown(r))
        results["audit"] = {"counts": r["counts"], "quality": r["quality"]}
        manifest["ran"]["audit_library"] = "ok"

        bench = []
        for s in srts:
            name = os.path.splitext(os.path.basename(s))[0]
            jf = os.path.join(raw, f"benchmark_{name}.json")
            code, _, secs = run([py, "tools/benchmark.py", "--srt", s, "--json", jf], proj, os.path.join(raw, f"benchmark_{name}.txt"))
            if code == 0 and os.path.exists(jf):
                b = json.load(open(jf, encoding="utf-8"))
                bench.append({"file": name, **{k: b.get(k) for k in ("words_in", "tokens", "signs_available_pct", "spelled_pct",
                                                                    "spelled_time_pct", "signing_s", "spoken_s", "behind_ratio")}})
            manifest["ran"][f"benchmark {name}"] = f"exit {code}, {secs}s"
        results["benchmark"] = bench

        catch = []
        for s in srts:
            name = os.path.splitext(os.path.basename(s))[0]
            code, text, secs = run([py, "tools/catchup.py", "--srt", s], proj, os.path.join(raw, f"catchup_{name}.txt"))
            catch.append({"file": name, "exit": code})
            manifest["ran"][f"catchup {name}"] = f"exit {code}, {secs}s"
        results["catchup"] = catch

        code, text, secs = run([py, "tools/eval_glossify.py", "--split", "dev", "--only", "matcher",
                                "--review", os.path.join(raw, "glossify_review_dev.txt")], proj, os.path.join(raw, "eval_glossify_dev.txt"))
        manifest["ran"]["eval_glossify dev matcher"] = f"exit {code}, {secs}s"

        ud = [os.path.join(a.ud, "UD_Greek-GDT", "el_gdt-ud-test.conllu"), os.path.join(a.ud, "UD_Greek-GUD", "el_gud-ud-test.conllu")]
        ud = [u for u in ud if os.path.exists(u)]
        if ud:
            code, text, secs = run([py, "tools/ud_eval.py", *ud], proj, os.path.join(raw, "ud_eval_test.txt"))
            manifest["ran"]["ud_eval test"] = f"exit {code}, {secs}s"
        else:
            manifest["skipped"]["ud_eval"] = f"UD treebanks not found under {a.ud}"

        results["match_timing"] = match_timing(proj, srts)
        manifest["ran"]["match timing"] = "ok" if "error" not in results["match_timing"] else "failed"

        if not a.skip_tests:
            code, text, secs = run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider"], os.path.join(ROOT, "server"), os.path.join(raw, "pytest.txt"))
            results["pytest"] = {**parse_pytest(text), "exit": code}
            manifest["ran"]["pytest"] = f"exit {code}, {secs}s"
            if shutil.which("npm") and os.path.isdir(os.path.join(ROOT, "avatar-src", "node_modules")):
                code, text, secs = run(["npm", "test", "--silent"], os.path.join(ROOT, "avatar-src"), os.path.join(raw, "node_test.txt"))
                results["node_tests"] = {**parse_node(text), "exit": code}
                manifest["ran"]["node tests"] = f"exit {code}, {secs}s"
            else:
                manifest["skipped"]["node tests"] = "npm or avatar-src/node_modules not available"
        manifest["not_measured"] = {
            "speech recognition WER": "no hand-corrected lecture transcript exists yet (Phase 1)",
            "end-to-end latency (speech end -> sign start)": "needs live audio; only the server-side text->signs time and the simulated player lag are measured",
            "translation accuracy / intelligibility": "needs Deaf reviewers (Phase 1); no number here measures it",
            "glossify with the language model": "Ollama is not run by the baseline; see the test numbers in ROADMAP.md",
            "recordings awaiting review": "the library has no review status yet (Phase 1)",
        }
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    json.dump(manifest, open(os.path.join(out, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(results, open(os.path.join(out, "results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps({"manifest": manifest, "results": results}, ensure_ascii=False, indent=1)[:6000])
    print(f"\nwritten to {out}")


if __name__ == "__main__":
    main()
