"""SignBridge server: Greek speech -> Greek text -> sign tokens.

Run:  python app.py      then open http://localhost:8000
"""
import asyncio
import json
import os
import re
import shutil
import tempfile
import threading
import time
import traceback
import uuid
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import clipprep
import feeder
import lexicon
import models
import phone
import review_api
import contextvars
import speech
import wordcheck
import wilor
from avatar_store import MAX_BYTES as MAX_AVATAR_BYTES, AvatarError, AvatarStore
from matcher import AVATARS_DIR, CLIPS_DIR, LETTERS_DIR, POSES_DIR, SignLibrary, coverage, letter_id
from speech import log

ROOT = Path(__file__).resolve().parent
WEB_DIR = ROOT.parent / "web"
library = SignLibrary()
import glossify  # noqa: E402  (after the library: it reads the vocabulary from it)
glossify.warm_up(library)

app = FastAPI(title="SignBridge")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# The extension's panel runs inside other sites (Delos, YouTube), so reading signs must work from any origin.
# But a web page you merely visit must not be able to CHANGE the library or read videos off this computer
# through the browser: anything that writes, and the feeder/review/WiLoR tools, answer only to this app's own
# pages (same origin), to localhost, or to a browser extension.
_LOCAL_ONLY = ("/api/feeder", "/api/review", "/api/wilor", "/api/phone", "/api/poses", "/api/eval",
               "/api/lecture-captions")
# Only text matching is open to other sites. Phase 6 audit: /api/transcribe and /api/youtube were open too, so any
# page you visited could make this PC fetch a URL with yt-dlp or occupy the speech model. Only our own pages use them.
_FOREIGN_POST_OK = ("/api/match",)


def foreign_origin(origin: str, host: str) -> bool:
    if not origin:
        return False
    from urllib.parse import urlsplit
    u = urlsplit(origin)
    if u.scheme in ("chrome-extension", "moz-extension"):
        return False
    return not (u.hostname in ("localhost", "127.0.0.1", "::1") or (u.netloc and u.netloc == host))


@app.middleware("http")
async def local_only_guard(request, call_next):
    origin = request.headers.get("origin", "")
    if origin and request.method != "OPTIONS" and foreign_origin(origin, request.headers.get("host", "")):
        path = request.url.path
        writes = request.method not in ("GET", "HEAD") and not path.startswith(_FOREIGN_POST_OK)
        if writes or path.startswith(_LOCAL_ONLY):
            from fastapi.responses import JSONResponse
            return JSONResponse({"detail": "This part of SignBridge answers only to its own pages."}, status_code=403)
    return await call_next(request)
app.add_middleware(phone.LanLockdown)  # added last = outermost: other devices only reach /phone
app.include_router(phone.router)
app.include_router(feeder.router)
app.include_router(wilor.router)


@app.exception_handler(Exception)
async def any_error(request, exc):
    """Every crash becomes readable JSON for the page and a full report in this window."""
    traceback.print_exc()
    return JSONResponse(status_code=500, content={"detail": f"{type(exc).__name__}: {exc}"})


for d in (CLIPS_DIR, LETTERS_DIR, POSES_DIR, AVATARS_DIR):
    d.mkdir(parents=True, exist_ok=True)
models.MODELS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/models", StaticFiles(directory=models.MODELS_DIR), name="models")
app.mount("/clips", StaticFiles(directory=CLIPS_DIR), name="clips")
app.mount("/letters", StaticFiles(directory=LETTERS_DIR), name="letters")


@app.get("/poses/{name}")
def get_pose(name: str, raw: int = 0):
    """A recorded sign, conditioned for playing inside a sentence (clipprep: hand gaps filled, preparation and
    retraction cut). ?raw=1 gives the file exactly as recorded (review and repair tools)."""
    if not re.fullmatch(r"[\w.\-]+\.json", name, flags=re.UNICODE) or ".." in name:
        raise HTTPException(404, "No such pose")
    path = POSES_DIR / name
    if not path.is_file():
        raise HTTPException(404, "No such pose")
    if raw:
        return FileResponse(path, media_type="application/json")
    try:
        return JSONResponse(clipprep.load(path))
    except (OSError, ValueError):
        return FileResponse(path, media_type="application/json")


app.mount("/avatars", StaticFiles(directory=AVATARS_DIR), name="avatars")
app.mount("/web", StaticFiles(directory=WEB_DIR), name="web")


feeder.setup(POSES_DIR, library)
review_api.setup(POSES_DIR.parent, library)
app.include_router(review_api.router)


# The current live session's lecture-term stems (wordcheck): set by /ws/live for the phrases of that session.
_LIVE_STEMS = contextvars.ContextVar("live_stems", default=frozenset())
_LIVE_TERMS = contextvars.ContextVar("live_terms", default=())


def segment(start, end, text):
    # A non-word that sounds like one of this lecture's terms is that term (wordcheck.correct_terms); the player
    # shows what was heard next to it (token "heard").
    text, fixes = wordcheck.correct_terms(text, _LIVE_TERMS.get())
    plan, tokens = library.plan(text)
    for f in fixes:
        for t in tokens:
            if t.get("word") == f["to"] and "heard" not in t:
                t["heard"] = f["heard"]
                break
    # Never fingerspell what recognition invented: non-words become a brief «?» (wordcheck.py, review R0-1).
    tokens = wordcheck.mark_unclear(tokens, _LIVE_STEMS.get())
    out = {"start": start, "end": end, "text": text, "tokens": tokens, "plan": plan}
    if fixes:
        out["corrected"] = fixes
    return out


# ---------- pages ----------
@app.get("/")
def index():
    return FileResponse(WEB_DIR / "index.html")


def embed_origins() -> list[str]:
    """Pages allowed to frame /embed and talk to it (SPEC §3). Only http(s) origins without a path."""
    raw = os.environ.get("SB_EMBED_ORIGINS", "http://127.0.0.1:8100,http://localhost:8100")
    return [o.strip().rstrip("/") for o in raw.split(",") if re.fullmatch(r"https?://[\w.\-\[\]:]+", o.strip().rstrip("/"))]


@app.get("/embed")
def embed():
    """Only the signer, for an iframe in the StudentBridge platform. Driven by postMessage (web/embed.js)."""
    from fastapi.responses import HTMLResponse
    from html import escape
    origins = embed_origins()
    page = (WEB_DIR / "embed.html").read_text(encoding="utf-8").replace("__SB_ORIGINS__", escape(",".join(origins)))
    csp = "frame-ancestors " + (" ".join(origins) if origins else "'none'")
    return HTMLResponse(page, headers={"Content-Security-Policy": csp, "Cache-Control": "no-store"})


class LectureCaptions(BaseModel):
    url: str
    prompt: str = ""


@app.post("/api/lecture-captions")
def lecture_captions_start(body: LectureCaptions):
    """Captions for a whole recorded lecture, made here with local Whisper (StudentBridge platform, Uniflix)."""
    import lecture_asr
    try:
        return lecture_asr.public(lecture_asr.start(body.url, body.prompt))
    except ValueError as e:
        raise HTTPException(400, str(e)) from None


@app.get("/api/lecture-captions/{jid}")
def lecture_captions_get(jid: str):
    import lecture_asr
    j = lecture_asr.JOBS.get(jid)
    if not j:
        raise HTTPException(404, "Unknown job")
    return lecture_asr.public(j)


@app.delete("/api/lecture-captions/{jid}")
def lecture_captions_cancel(jid: str):
    import lecture_asr
    j = lecture_asr.JOBS.get(jid)
    if j:
        j["cancel"] = True
    return {"ok": bool(j)}


@app.get("/fingerspell")
def fingerspell_page():
    return FileResponse(WEB_DIR / "fingerspell.html")


@app.get("/phone")
def phone_page():
    return FileResponse(WEB_DIR / "phone.html", headers={"Cache-Control": "no-store"})


@app.get("/api/models")
def model_status():
    return models.STATE


@app.get("/lab")
def lab_page():
    return FileResponse(WEB_DIR / "lab.html", headers={"Cache-Control": "no-store"})


@app.get("/feeder")
def feeder_page():
    return FileResponse(WEB_DIR / "feeder.html", headers={"Cache-Control": "no-store"})


@app.get("/review")
def review_page():
    return FileResponse(WEB_DIR / "review.html")


@app.get("/recorder")
def recorder_page():
    return FileResponse(WEB_DIR / "recorder.html")


# ---------- library ----------
@app.get("/api/health")
def health():
    return {"ok": True, "engine": speech.describe() if speech.ENGINE else "starting",
            "model_loaded": speech.model_loaded(), "busy": speech.run_lock.locked(),
            "llm": glossify.status(),
            "quality_gate": {"present": library.lexicon is not None, "warning": library.lexicon_warning,
                             "statuses": library.stats()["lexicon"]["statuses"]}}


@app.get("/api/library")
def library_info():
    library.reload()  # picks up newly added clips without restarting
    return library.stats()


@app.get("/api/signs")
def signs():
    library.reload()
    return library.list()


avatar_store = AvatarStore(AVATARS_DIR)


@app.get("/api/avatars")
def avatars():
    """Default characters (from the data zip) first, then the user's own uploaded VRM characters."""
    return avatar_store.list()


@app.post("/api/avatars")
async def avatar_upload(file: UploadFile = File(...), name: str = Form(""), replace: str = Form("")):
    """Add (or replace) a custom VRM character. Checked as data, never executed; see avatar_store.py."""
    data = await file.read(MAX_AVATAR_BYTES + 1)
    try:
        return avatar_store.add(file.filename or "", data, name=name, replace=replace)
    except AvatarError as e:
        raise HTTPException(400, str(e))


@app.delete("/api/avatars/{avatar_id}")
def avatar_delete(avatar_id: str):
    if not avatar_store.remove(avatar_id):
        raise HTTPException(404, "Δεν βρέθηκε αυτός ο δικός σου χαρακτήρας (οι προεπιλεγμένοι δεν διαγράφονται).")
    return {"removed": avatar_id}


SIGN_ID = re.compile(r"^[\w\-]{1,60}$")


@app.put("/api/poses/{sign_id}")
def save_pose(sign_id: str, clip: dict):
    """Save a sign recorded in the recorder page.

    Phase 1: a recording of a sign enters the lexicon as a NEW PENDING version (poses/<id>.v<N>.json). It does
    not play until you approve it on the review page, and it never replaces the recording that plays now.
    The fingerspelling letters are project files and are saved directly, as before.
    """
    if sign_id.startswith("letter-") and len(sign_id) == 8:
        sign_id = letter_id(sign_id[-1])  # "letter-α" -> "letter-alpha"
    if not SIGN_ID.match(sign_id):
        raise HTTPException(400, "The sign id may only contain letters, numbers, - and _.")
    frames = clip.get("frames")
    if not isinstance(frames, list) or not frames:
        raise HTTPException(400, "The recording is empty.")
    if sign_id.startswith("letter-"):
        clip["id"] = sign_id
        (POSES_DIR / f"{sign_id}.json").write_text(json.dumps(clip, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        library.reload()
        return {"ok": True, "frames": len(frames), "in_library": True, "status": "letter"}
    if lexicon.load_for_playback(POSES_DIR.parent)[0] is None:
        raise HTTPException(409, "The quality gate is not set up yet: run server\\migrate.bat once, then record again.")
    if sign_id not in library.entries:
        raise HTTPException(400, f"No sign in the vocabulary has the id «{sign_id}», so it could never play. "
                                 "Choose the sign from the list, or name the video file after its id (e.g. do.webm).")
    src = str(clip.get("source") or "")
    kind = "recorder-webcam" if src == "webcam" else "recorder-video-file"
    prov = {"source_kind": lexicon.fact(kind, "recorded", "saved by the recorder page"),
            "source_ref": lexicon.fact(src or None, "recorded" if src else "unknown", "recorder upload"),
            "created": lexicon.fact(clip.get("created"), "recorded" if clip.get("created") else "unknown", "recorder upload"),
            "dataset": lexicon.fact("own recording", "inferred", "recorded in this program by its user"),
            "licence": lexicon.fact(None, "unknown"), "tracking": lexicon.fact(None, "unknown"),
            "signer": lexicon.fact(None, "unknown")}
    try:
        v, created = lexicon.add_recording(POSES_DIR.parent, sign_id, dict(clip), prov, {}, created_by="recorder")
    except lexicon.LexiconError as e:
        raise HTTPException(409, str(e))
    library.reload()
    return {"ok": True, "frames": len(frames), "in_library": True, "status": v["status"], "version": v["version"],
            "pose": "/" + v["file"], "new": created}


class TextIn(BaseModel):
    text: str


@app.post("/api/match")
def match_text(body: TextIn):
    plan, tokens = library.plan(body.text)
    return {"tokens": tokens, "coverage": coverage(tokens), "plan": plan}


# ---------- background jobs (file / YouTube) with progress ----------
JOBS = {}


def new_job(kind):
    job = {"id": uuid.uuid4().hex[:10], "kind": kind, "stage": "queued", "progress": 0.0,
           "segments": [], "done": False, "error": None, "title": None, "video_id": None,
           "created": time.time()}
    JOBS[job["id"]] = job
    for old in [k for k, j in JOBS.items() if time.time() - j["created"] > 3600]:
        JOBS.pop(old, None)
    return job


def run_transcription(job, path):
    job["stage"] = "decoding"
    t = time.time()
    audio = speech.load_audio(path)
    job["duration"] = round(len(audio) / speech.SR, 1)
    log(f"Decoded {job['duration']} s of audio in {time.time() - t:.1f} s.")
    speech.init_engine()
    job["stage"] = "waiting" if speech.ENGINE == "local" and speech.run_lock.locked() else "transcribing"
    speech.transcribe_audio(
        audio,
        on_segment=lambda *s: job["segments"].append(segment(*s)),
        on_progress=lambda p: job.__setitem__("progress", round(p, 3)),
    )


def in_thread(job, work):
    def wrapper():
        try:
            work()
            job["stage"] = "done"
            job["progress"] = 1.0
        except Exception as e:
            traceback.print_exc()
            job["error"] = f"{type(e).__name__}: {e}"
            job["stage"] = "error"
        finally:
            job["done"] = True
    threading.Thread(target=wrapper, daemon=True).start()


MAX_UPLOAD_MB = int(os.environ.get("MAX_UPLOAD_MB", "1024"))  # audit O1: uploads were unbounded


def save_upload(upload: UploadFile, default_suffix: str) -> Path:
    suffix = Path(upload.filename or "").suffix or default_suffix
    fd, name = tempfile.mkstemp(suffix=suffix)
    size = 0
    with os.fdopen(fd, "wb") as f:
        while chunk := upload.file.read(1 << 20):
            size += len(chunk)
            if size > MAX_UPLOAD_MB << 20:
                break
            f.write(chunk)
    if size > MAX_UPLOAD_MB << 20:
        Path(name).unlink(missing_ok=True)
        raise HTTPException(413, f"Το αρχείο είναι μεγαλύτερο από {MAX_UPLOAD_MB} MB.")
    return Path(name)


@app.post("/api/transcribe")
def transcribe(file: UploadFile = File(...)):
    """Starts transcribing an uploaded file. Poll /api/job/{id} for progress and segments."""
    path = save_upload(file, ".mp4")
    job = new_job("file")
    log(f"File received: {file.filename} ({path.stat().st_size // 1024} KB)")

    def work():
        try:
            run_transcription(job, path)
        finally:
            path.unlink(missing_ok=True)

    in_thread(job, work)
    return {"job": job["id"]}


class YouTubeIn(BaseModel):
    url: str


def js_runtime():
    """YouTube downloads need Deno (recommended) or Node since late 2025."""
    return next((n for n in ("deno", "node") if shutil.which(n)), None)


@app.post("/api/youtube")
def youtube(body: YouTubeIn):
    try:
        import yt_dlp
    except ImportError:
        raise HTTPException(500, "yt-dlp is not installed: run setup.bat again.")
    job = new_job("youtube")

    def hook(d):
        if d.get("status") == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            job["progress"] = round(d.get("downloaded_bytes", 0) / total, 3) if total else 0.0

    def work():
        runtime = js_runtime()
        log(f"YouTube: {body.url} (JavaScript runtime: {runtime or 'NONE - install Deno'})")
        job["stage"] = "downloading"
        with tempfile.TemporaryDirectory() as tmp:
            opts = {
                "format": "bestaudio[ext=m4a]/bestaudio/best",
                "outtmpl": os.path.join(tmp, "audio.%(ext)s"),
                "quiet": True,
                "noplaylist": True,
                "progress_hooks": [hook],
                "js_runtimes": {"deno": {}, "node": {}},
            }
            try:
                with yt_dlp.YoutubeDL(opts) as ydl:
                    info = ydl.extract_info(body.url, download=True)
                    path = ydl.prepare_filename(info)
            except Exception as e:
                hint = "" if runtime else " Install Deno (see README) and restart start.bat."
                raise RuntimeError(f"Could not download the video: {e}.{hint}") from e
            job["title"], job["video_id"] = info.get("title"), info.get("id")
            log(f"Downloaded {os.path.getsize(path) // 1024} KB: {job['title']}")
            job["progress"] = 0.0
            run_transcription(job, path)

    in_thread(job, work)
    return {"job": job["id"]}


@app.get("/api/job/{job_id}")
def job_status(job_id: str, since: int = 0):
    job = JOBS.get(job_id)
    if not job:
        raise HTTPException(404, "Unknown job (the server was probably restarted).")
    segs = job["segments"]
    tokens = [t for s in segs for t in s["tokens"]]
    return {**{k: v for k, v in job.items() if k != "segments"},
            "segments": segs[since:], "total": len(segs), "coverage": coverage(tokens)}


# ---------- live audio (microphone / lecture tab) ----------
class LiveRecord:
    """Everything heard live is also written to transcripts/live_<date>.srt, with the real time each piece
    arrived - so tools/catchup.py can replay a real lecture exactly as the character received it."""

    def __init__(self, enabled: bool = False):
        # audit S1: saving what a lecturer says is opt-in (SAVE_LIVE=1 or ?record=1), never silent
        self.enabled = enabled
        self.t0, self.last, self.n, self.path = time.monotonic(), 0.0, 0, None

    @staticmethod
    def stamp(sec):
        h, rem = divmod(int(sec * 1000), 3600000)
        m, rem = divmod(rem, 60000)
        return f"{h:02}:{m:02}:{rem // 1000:02},{rem % 1000:03}"

    def add(self, text):
        text = " ".join(str(text).split())
        if not text or not self.enabled:
            return
        try:
            if self.path is None:
                folder = Path(__file__).resolve().parent.parent / "transcripts"
                folder.mkdir(exist_ok=True)
                self.path = folder / time.strftime("live_%Y%m%d_%H%M%S.srt")
            now = time.monotonic() - self.t0
            self.n += 1
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(f"{self.n}\n{self.stamp(self.last)} --> {self.stamp(now)}\n{text}\n\n")
            self.last = now
        except OSError:
            pass                      # a full disk must never stop the live translation


@app.websocket("/ws/live")
async def live(ws: WebSocket):
    """Receives raw 16 kHz mono 16-bit PCM; sends {"type": "final"|"partial"|"status", ...}."""
    # The HTTP origin guard does not see WebSockets (audit B6): without this, any web page open in the
    # browser could stream audio here and use the speech engine. Only our own pages and the extension may.
    origin = ws.headers.get("origin", "")
    if origin and foreign_origin(origin, ws.headers.get("host", "")):
        await ws.close(code=1008)
        return
    await ws.accept()
    session = speech.LiveSession(vocab=ws.query_params.get("vocab", ""))   # the lecture's terms, cleaned + capped
    _LIVE_STEMS.set(frozenset(wordcheck.stems_of(session.vocab)))
    _LIVE_TERMS.set(tuple(t.strip() for t in session.vocab.split(",") if t.strip()))
    log("Live client connected." + (f" Terms: {session.vocab[:80]}…" if session.vocab else ""))
    await asyncio.to_thread(speech.init_engine)
    if speech.LiveSession.partials_need_model():
        await asyncio.to_thread(speech.get_model)
    saving = os.environ.get("SAVE_LIVE") == "1" or ws.query_params.get("record") == "1"
    await ws.send_json({"type": "status", "text": "ready", "saving": saving})
    task = None
    record = LiveRecord(enabled=saving)

    async def process():
        final, partial, busy = await asyncio.to_thread(session.step)
        if busy:
            await ws.send_json({"type": "status", "text": "busy"})
        for text in final:
            record.add(text)
            t = time.perf_counter()
            try:
                seg = segment(0, 0, text)
            except Exception:                 # one bad sentence must never end the live session
                traceback.print_exc()
                seg = {"start": 0, "end": 0, "text": text, "tokens": [], "plan": None, "error": "plan_failed"}
            seg["audio_end_s"] = session.last_end_s   # stream position, so a client can measure latency
            seg["plan_ms"] = round((time.perf_counter() - t) * 1000, 1)
            await ws.send_json({"type": "final", "segment": seg})
        await ws.send_json({"type": "partial", "text": partial, "stable": session.stable})

    try:
        while True:
            data = await ws.receive_bytes()
            session.add(data)
            if session.ready() and (task is None or task.done()):
                if task is not None and task.exception():
                    raise task.exception()
                task = asyncio.create_task(process())
    except WebSocketDisconnect:
        pass
    except Exception:
        traceback.print_exc()
    finally:
        if task:
            task.cancel()
        log("Live client disconnected.")


if __name__ == "__main__":
    import uvicorn

    log(f"YouTube JavaScript runtime: {js_runtime() or 'none found (YouTube may fail: install Deno)'}")
    speech.init_engine()  # picks cloud / GPU / CPU (tests the GPU the first time)
    if speech.ENGINE == "local" or speech.DEVICE == "cuda":
        try:
            speech.get_model()  # load (and download) the model before accepting requests
        except Exception as e:
            # No internet on the first run, a blocked download, a full disk...: the character, typed text, the
            # recorder and the feeder do not need speech recognition, so the app still starts.
            log(f"Speech recognition is NOT available yet ({type(e).__name__}: {str(e)[:160]}).")
            log("Everything else works (typed text, signs, recorder, feeder). It will be tried again when first needed.")
    models.ensure_background()  # one-time download of the better hand-tracking model
    import smplx_import
    smplx_import.refresh_if_stale(log, after=library.reload)  # signs from an older importer are renewed by themselves
    if os.environ.get("PHONE_CAMERA", "1") != "0":
        phone.start_https(app, int(os.environ.get("HTTPS_PORT", "8443")))
    else:
        phone.STATE["error"] = "Phone camera is turned off in settings.txt (PHONE_CAMERA=0)."
    port = int(os.environ.get("PORT", "8000"))       # trial.bat runs a copy of the project on 8001
    print(f"\nSignBridge is running. Open http://localhost:{port} in Chrome.\n", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=port)
