"""Run one evaluation job end to end: write the job, serve the evaluation page, drive a browser, wait for results.

    python tools/eval/run.py track --subset eval_runs/subset_v1.json --run baseline_track [--rtmw] [--wilor]
    python tools/eval/run.py rig   --library server/signs --ids big,next --run baseline_rig
    python tools/eval/run.py rig   --library server/signs --sample 120 --run baseline_rig
    python tools/eval/run.py loop  --library server/signs --sample 40 --run baseline_loop

Browser: --browser chrome opens your own Chrome (Windows default; minimise it, do not close it);
--browser headless uses Playwright's Chromium (needs `pip install playwright` and `playwright install chromium`).
Re-running the same --run resumes: finished items are skipped.

Nothing here writes to the sign library. Everything goes to eval_runs/<run>/.
"""
import argparse
import datetime
import hashlib
import json
import os
import platform
import random
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = ROOT / "eval_runs"
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def git_commit() -> str:
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def file_hash(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def environment() -> dict:
    """What a later run must match to be comparable: code, bundles, models, machine."""
    env = {"commit": git_commit(), "python": platform.python_version(), "os": platform.platform(),
           "machine": platform.machine(), "cpus": os.cpu_count(), "date": datetime.datetime.now().isoformat(timespec="seconds")}
    bundles = {}
    for name in ("eval.bundle.js", "feeder.bundle.js", "avatar.bundle.js"):
        p = ROOT / "web" / name
        if p.exists():
            bundles[name] = file_hash(p)
    env["bundles"] = bundles
    models = {}
    for p in sorted((ROOT / "server" / "models").glob("*.onnx")) if (ROOT / "server" / "models").is_dir() else []:
        models[p.name] = file_hash(p)
    env["models"] = models
    try:
        pkg = json.loads((ROOT / "avatar-src" / "package-lock.json").read_text(encoding="utf-8"))
        deps = pkg.get("packages", {})
        env["js_packages"] = {k.split("node_modules/")[-1]: v.get("version") for k, v in deps.items()
                              if k.split("node_modules/")[-1] in ("@mediapipe/tasks-vision", "three", "@pixiv/three-vrm", "kalidokit", "onnxruntime-web")}
    except Exception:
        pass
    try:
        import mediapipe
        env["mediapipe_python"] = mediapipe.__version__
    except Exception:
        pass
    md = os.environ.get("EVAL_MODEL_DIR", "")
    if md and Path(md).is_dir():
        env["model_files"] = {p.name: file_hash(p) for p in sorted(Path(md).glob("*.task"))}
    env["mediapipe_models"] = "storage.googleapis.com/mediapipe-models/*/float16/latest (hand_landmarker, pose_landmarker_heavy, face_landmarker)"
    return env


def free_port(start=8765) -> int:
    for p in range(start, start + 50):
        with socket.socket() as s:
            try:
                s.bind(("127.0.0.1", p))
                return p
            except OSError:
                continue
    raise SystemExit("no free port")


def write_job(run_dir: Path, kind: str, config: dict, items: list):
    run_dir.mkdir(parents=True, exist_ok=True)
    job = {"kind": kind, "config": config, "items": items}
    p = run_dir / "job.json"
    if p.exists():
        old = json.loads(p.read_text(encoding="utf-8"))
        if old.get("kind") != kind or old.get("config") != config or [i["id"] for i in old["items"]] != [i["id"] for i in items]:
            raise SystemExit(f"{run_dir} already holds a different job. Use another --run name.")
    p.write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    man = run_dir / "manifest.json"
    if not man.exists():
        man.write_text(json.dumps({"kind": kind, "config": config, "items": len(items), "environment": environment()},
                                  ensure_ascii=False, indent=1), encoding="utf-8")


def serve(run_dir: Path, port: int, wilor: bool):
    import uvicorn
    from serve import make_app
    cfg = uvicorn.Config(make_app(run_dir, wilor), host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(cfg)
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(100):
        if server.started:
            return server
        time.sleep(0.1)
    raise SystemExit("evaluation server did not start")


def remaining(run_dir: Path) -> int:
    from serve import safe_name
    job = json.loads((run_dir / "job.json").read_text(encoding="utf-8"))
    return sum(1 for it in job["items"] if not (run_dir / "raw" / safe_name(it["id"])).exists())


def drive_headless(url: str, run_dir: Path, model_dir: str = None, timeout_s: int = 6 * 3600, gl: bool = True):
    from playwright.sync_api import sync_playwright
    exe = os.environ.get("EVAL_CHROMIUM") or None
    with sync_playwright() as p:
        # Without a GPU, MediaPipe's GPU path through a software GL is far slower than its CPU path: tracking jobs
        # switch WebGL off so MediaPipe falls back to CPU (its own fallback); avatar jobs need WebGL to render.
        flags = (["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if gl
                 else ["--disable-webgl", "--disable-3d-apis"])
        b = p.chromium.launch(executable_path=exe, args=flags + ["--disable-background-timer-throttling", "--autoplay-policy=no-user-gesture-required"])
        page = b.new_page()
        page.on("console", lambda m: m.type in ("error",) and print("  [page]", m.text[:300]))
        page.on("pageerror", lambda e: print("  [page error]", str(e)[:300]))
        if model_dir:
            # no internet for the model files (this sandbox): serve the same .task files from a local folder
            def route(r):
                f = Path(model_dir) / r.request.url.split("?")[0].split("/")[-1]
                if f.exists():
                    r.fulfill(path=str(f), content_type="application/octet-stream")
                else:
                    r.abort()
            page.route("https://storage.googleapis.com/**", route)
        page.goto(url)
        t0 = time.time()
        last = None
        while time.time() - t0 < timeout_s:
            st = page.evaluate("[window.__evalDone || false, window.__evalStatus || '']")
            if st[1] != last:
                print("  ", st[1])
                last = st[1]
            if st[0]:
                break
            time.sleep(2)
        b.close()


def drive_chrome(url: str, run_dir: Path):
    """Your own Chrome, in its own window, with background slowdown switched off (as feeder.bat does)."""
    candidates = [os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
                  os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
                  os.path.expandvars(r"%LocalAppData%\Google\Chrome\Application\chrome.exe"),
                  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    exe = next((c for c in candidates if Path(c).exists()), None)
    prof = run_dir / "chrome-profile"
    if exe:
        subprocess.Popen([exe, f"--user-data-dir={prof}", "--new-window", "--disable-background-timer-throttling",
                          "--disable-backgrounding-occluded-windows", "--disable-renderer-backgrounding", url])
    else:
        import webbrowser
        webbrowser.open(url)
    last = None
    while True:
        n = remaining(run_dir)
        if n != last:
            print(f"   {n} items left")
            last = n
        if n == 0:
            return
        time.sleep(5)


def library_items(library: Path, ids=None, sample=0, seed=7, kinds=("dictasign", "dataset"), per_kind=0):
    """Clips from a sign library folder (server/signs or a backup). Read only."""
    poses = library / "poses"
    files = sorted(poses.glob("*.json"))
    out = []
    for f in files:
        if ids and f.stem not in ids:
            continue
        try:
            head = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        src = str(head.get("source", ""))
        kind = "dictasign" if src.startswith("dictasign") else "dataset" if src.startswith("dataset") else "other"
        if not ids and kind not in kinds:
            continue
        if not head.get("frames") or re.search(r"\.v\d+$", f.stem):   # current files only, not version copies
            continue
        out.append({"id": f.stem, "clip": str(f.resolve()), "source_kind": kind})
    if (sample or per_kind) and not ids:
        rnd = random.Random(seed)
        by = {}
        for it in out:
            by.setdefault(it["source_kind"], []).append(it)
        picked = []
        for k, lst in sorted(by.items()):
            rnd.shuffle(lst)
            picked += lst[: per_kind] if per_kind else lst[: max(1, round(sample * len(lst) / len(out)))]
        out = sorted(picked, key=lambda x: x["id"])
    return out


def prepare(v: dict) -> str:
    """The file the feeder would actually track: picture folders and codecs a browser cannot play are converted
    exactly as the feeder converts them (feeder.frames_to_mp4 / browser_video, cached under server/feeder_data)."""
    import feeder
    p = Path(v["path"])
    if v.get("kind") == "frames" or p.is_dir():
        return str(feeder.frames_to_mp4(p))
    return str(feeder.browser_video(p))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("kind", choices=["track", "rig", "loop", "render"])
    ap.add_argument("--run", required=True)
    ap.add_argument("--subset", help="subset manifest (track)")
    ap.add_argument("--split", default="", help="dev or holdout (track); default both")
    ap.add_argument("--library", help="sign library folder holding poses/ (rig, loop)")
    ap.add_argument("--ids", default="")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--per-kind", type=int, default=0, help="this many clips of each source kind (SMPL-X, video)")
    ap.add_argument("--avatar", default="", help="VRM file (rig, loop); default: server/signs/avatars/default.vrm")
    ap.add_argument("--rtmw", action="store_true")
    ap.add_argument("--wilor", action="store_true")
    ap.add_argument("--rtmw3d", action="store_true", help="track: also run RTMW3D-x and record its depth (raw z3d)")
    ap.add_argument("--no-face", action="store_true")
    ap.add_argument("--look-ahead", type=float, default=None, help="rig: seconds a clip is sampled ahead (experiment)")
    ap.add_argument("--clip-ease", type=float, default=None, help="rig: easing base while a clip plays (experiment)")
    ap.add_argument("--stutter", action="store_true", help="rig: uneven browser clock (stalls and double ticks)")
    ap.add_argument("--size", default="")
    ap.add_argument("--browser", choices=["chrome", "headless"], default="chrome" if os.name == "nt" else "headless")
    ap.add_argument("--model-dir", default=os.environ.get("EVAL_MODEL_DIR", ""))
    a = ap.parse_args()

    run_dir = RUNS / a.run
    cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": not a.no_face}
    if a.kind == "track":
        sub = json.loads(Path(a.subset).read_text(encoding="utf-8"))
        items = [{"id": v["id"], "path": prepare(v), "split": v.get("split", "")} for v in sub["videos"]
                 if not a.split or v.get("split") == a.split]
        cfg.update(rtmw=a.rtmw, wilor=a.wilor, subset=sub.get("version", ""))
        if a.rtmw3d:
            import models
            if not models.rtmw3d_ready():
                raise SystemExit("RTMW3D-x is not downloaded: python server/models.py rtmw3d")
            cfg["rtmw3d"] = True
    else:
        lib = Path(a.library or ROOT / "server" / "signs").resolve()
        ids = [x for x in a.ids.split(",") if x]
        items = library_items(lib, ids, a.sample, per_kind=a.per_kind)
        av = Path(a.avatar) if a.avatar else lib / "avatars" / "default.vrm"
        if not av.exists():
            av = ROOT / "server" / "signs" / "avatars" / "default.vrm"
        # the page fetches the character through the evaluation server: copy it into the run folder's web share
        cfg.update(avatar=f"/web/eval_avatar/{av.name}", avatar_file=str(av.resolve()), library=str(lib))
        if a.stutter:
            cfg["stutter"] = True
        if a.look_ahead is not None:
            cfg["look_ahead"] = a.look_ahead
        if a.clip_ease is not None:
            cfg["clip_ease"] = a.clip_ease
        if a.kind in ("loop", "render"):
            cfg.update(rtmw=a.rtmw, wilor=a.wilor)
        if a.size:
            cfg["size"] = [int(x) for x in a.size.split("x")]
        share = ROOT / "web" / "eval_avatar"
        share.mkdir(exist_ok=True)
        if not (share / av.name).exists():
            import shutil
            shutil.copyfile(av, share / av.name)
    if not items:
        raise SystemExit("nothing to do")
    write_job(run_dir, a.kind, cfg, items)
    left = remaining(run_dir)
    print(f"{a.kind}: {len(items)} items, {left} still to do -> {run_dir}")
    if left:
        port = free_port()
        serve(run_dir, port, a.wilor)
        url = f"http://127.0.0.1:{port}/eval.html"
        print(f"   page: {url}")
        if a.browser == "headless":
            drive_headless(url, run_dir, a.model_dir or None, gl=a.kind != "track")
        else:
            drive_chrome(url, run_dir)
    if a.kind == "render":
        print("   rendered; now track the pictures: python tools/eval/loop.py", run_dir.name)
        return
    import metrics
    metrics.summarise(run_dir)


if __name__ == "__main__":
    main()
