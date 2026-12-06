"""Phase 2 evaluation server: a SEPARATE little web server for the evaluation page (web/eval.html).

It is not the SignBridge app and changes nothing in it. It listens on 127.0.0.1 only, serves the page and the
browser code from web/, hands out ONE job (a list of videos or library clips), and writes each result into
eval_runs/<run>/raw/. It can only read files that the job lists; it never writes outside the run folder.

    python tools/eval/serve.py eval_runs/<run>          (normally started by tools/eval/run.py)
"""
import json
import os
import re
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))

from fastapi import FastAPI, HTTPException, Request  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

SAFE = re.compile(r"[^\w\-.]+")


def safe_name(item_id: str) -> str:
    return SAFE.sub("_", item_id)[:150] + ".json"


def atomic_write(path: Path, data: bytes):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".part")
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def make_app(run_dir: Path, with_wilor: bool = False) -> FastAPI:
    run_dir = Path(run_dir).resolve()
    job = json.loads((run_dir / "job.json").read_text(encoding="utf-8"))
    items = {it["id"]: it for it in job["items"]}
    raw = run_dir / "raw"
    app = FastAPI()
    lock = threading.Lock()

    @app.middleware("http")
    async def local_only(request: Request, call_next):
        host = request.client.host if request.client else ""
        if host not in ("127.0.0.1", "::1", "localhost", "testclient"):
            return JSONResponse({"detail": "local only"}, status_code=403)
        return await call_next(request)

    @app.get("/eval.html")
    def page():
        return FileResponse(ROOT / "web" / "eval.html")

    @app.get("/api/eval/job")
    def get_job():
        out = dict(job)
        out["items"] = [dict(it, done=(raw / safe_name(it["id"])).exists()) for it in job["items"]]
        return out

    @app.get("/api/eval/video")
    def video(id: str):
        it = items.get(id)
        if not it or "path" not in it:
            raise HTTPException(404, "not in this job")
        p = Path(it["path"])
        if not p.is_file():
            raise HTTPException(404, "file missing")
        return FileResponse(p)

    @app.get("/api/eval/clip")
    def clip(id: str):
        it = items.get(id)
        if not it or "clip" not in it:
            raise HTTPException(404, "not in this job")
        clip = json.loads(Path(it["clip"]).read_text(encoding="utf-8"))
        import clipprep                              # the avatar gets the hands production plays; scoring keeps the raw clip
        sig = float(job.get("config", {}).get("hand_smooth", clipprep.HAND_SMOOTH))
        if sig > 0:
            clip["frames"] = clipprep.smooth_hands(clip.get("frames") or [], sig)
        return clip

    @app.post("/api/eval/result")
    async def result(id: str, request: Request):
        if id not in items:
            raise HTTPException(404, "not in this job")
        body = await request.body()
        try:
            json.loads(body)  # refuse anything that is not JSON
        except ValueError:
            raise HTTPException(400, "not JSON")
        with lock:
            atomic_write(raw / safe_name(id), body)
        return {"ok": True}

    if with_wilor:
        import wilor  # the production module, unchanged: it starts the local WiLoR service on demand
        app.include_router(wilor.router)
    models = ROOT / "server" / "models"
    if models.is_dir():
        app.mount("/models", StaticFiles(directory=models), name="models")
    app.mount("/web", StaticFiles(directory=ROOT / "web"), name="web")
    return app


def main():
    import argparse
    import uvicorn
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--wilor", action="store_true")
    a = ap.parse_args()
    uvicorn.run(make_app(Path(a.run_dir), a.wilor), host="127.0.0.1", port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
