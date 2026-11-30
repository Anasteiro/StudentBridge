"""UniBridge server. Start with start.bat / start.command, then open http://localhost:8100

Everything runs on this computer. The server only listens on 127.0.0.1, so nobody else on the network can reach
it, and uploaded material is processed in memory and never sent anywhere.
"""
from __future__ import annotations

import asyncio
import copy
import hashlib
import json
import os
import logging
import sys
import threading
import time
import uuid
from collections import Counter, OrderedDict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile  # noqa: E402
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from unibridge import checks, config, erase, facepilot_desktop, lexicon, office, readers, slide_check  # noqa: E402
from unibridge.content_api import build_router, is_extension_origin, load_demo  # noqa: E402
from unibridge.library import Library  # noqa: E402
from unibridge import lti  # noqa: E402
from unibridge.lessons import LessonStore  # noqa: E402
from unibridge.profile_store import ProfileStore  # noqa: E402
from unibridge.workspace_api import build_router as build_workspace_router  # noqa: E402
from unibridge.uniflix_api import build_router as build_uniflix_router  # noqa: E402
from unibridge.compare_api import build_router as build_compare_router  # noqa: E402
from unibridge.adapter import Adapter, Cancelled  # noqa: E402
from unibridge.llm import Cache, OllamaClient  # noqa: E402
from unibridge.profiles import PROFILES, PROMPT_VERSION  # noqa: E402
from unibridge.render import render  # noqa: E402
from unibridge.tts import TTS, document_texts  # noqa: E402

VERSION = "0.2.0"
log = logging.getLogger("unibridge")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

settings = config.load()
WEB = config.ROOT / "web"
cache = Cache(settings.data_dir / "cache.sqlite")
client = OllamaClient(settings.llm_url, settings.llm_model, settings.llm_timeout, cache, settings.vision_model)
tts = TTS(settings.voices_dir, settings.data_dir / "tts", settings.tts_voice)

app = FastAPI(title="UniBridge", version=VERSION)
app.mount("/static", StaticFiles(directory=str(WEB)), name="static")

# --- jobs: one document at a time (the model is the bottleneck), newest 40 kept ---------------------------------
_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="job")
_audio_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="audio")
_jobs: "OrderedDict[str, dict]" = OrderedDict()
_parsed: "OrderedDict[str, object]" = OrderedDict()   # file hash -> Document, so switching profile is instant
_lock = threading.Lock()


def _llm_mode() -> str:
    if settings.llm == "off":
        return "off"
    return "on" if client.available() else "missing"


def _features() -> dict:
    return {"explain": _llm_mode() == "on", "tts": tts.available()}


@app.middleware("http")
async def local_only(request: Request, call_next):
    # Block other websites from driving this local server through the user's browser.
    origin = request.headers.get("origin", "")
    if origin and request.method not in ("GET", "HEAD", "OPTIONS"):
        host = request.headers.get("host", "")
        # The StudentBridge Connector extension may call only /api/connect/* (and those need its pairing token).
        connector_call = is_extension_origin(origin) and request.url.path.startswith("/api/connect/")
        # LTI: the institution's platform posts the signed launch here; the signature is what is checked.
        lti_call = request.url.path in ("/lti/login", "/lti/launch")
        if not (connector_call or lti_call or origin.endswith("//" + host)
                or origin.startswith(("http://localhost", "http://127.0.0.1"))):
            return JSONResponse({"detail": "Forbidden origin"}, status_code=403)
    resp = await call_next(request)
    # Pages and their CSS/JS: the browser must re-check with this (local) server every time, so an update is seen at
    # once (with no header the browser kept yesterday's sb.css for hours). A re-check is a ~1 ms 304.
    if request.method == "GET" and "cache-control" not in resp.headers and (
            request.url.path.startswith("/static/") or resp.headers.get("content-type", "").startswith("text/html")):
        resp.headers["Cache-Control"] = "no-cache"
    return resp


def _page(name: str):
    return FileResponse(WEB / name, headers={"Cache-Control": "no-cache"})


@app.get("/", response_class=HTMLResponse)
def home():
    return _page("home.html")


@app.get("/clearnotes", response_class=HTMLResponse)
def clearnotes_page():
    return _page("index.html")


@app.get("/settings", response_class=HTMLResponse)
def settings_page():
    return _page("settings.html")


@app.get("/facepilot/download", response_class=HTMLResponse)
def facepilot_download_page():
    return _page("facepilot-download.html")






@app.get("/privacy", response_class=HTMLResponse)
def privacy_page():
    """Απόρρητο / Privacy: the text of docs/PRIVACY.md, every claim backed by code or a test."""
    return _page("privacy.html")


@app.get("/how", response_class=HTMLResponse)
def how_page():
    """«Πώς δουλεύει»: one lesson → every student, each step with its measured number (MEASUREMENTS files)."""
    return _page("how.html")


@app.get("/workspace/{lesson_id}", response_class=HTMLResponse)
def workspace_page(lesson_id: str):
    return _page("workspace.html")


# FacePilot runs in the page; its code, the vendored MediaPipe runtime and the model are served from this computer
# only (SPEC §7). Three fixed folders, no directory listing, StaticFiles refuses paths that leave them.
FACEPILOT = config.ROOT.parent / "facepilot"
for _sub in ("src", "vendor", "models"):   # vendor/ and models/ appear after setup; until then: 404, FacePilot off
    if (FACEPILOT / _sub).is_dir():
        app.mount(f"/facepilot/{_sub}", StaticFiles(directory=str(FACEPILOT / _sub)), name=f"facepilot-{_sub}")
app.include_router(facepilot_desktop.build_router(FACEPILOT / "desktop" / "dist"))


library = Library(settings.data_dir)
app.include_router(build_router(library, lambda d, n, p, t="": _start_job(d, n, p, t), set(PROFILES),
                                lambda lib: load_demo(lib, config.ROOT / "samples")))
lti_tool = lti.LtiTool(settings.data_dir / "lti_platforms.json", library)
app.include_router(lti.build_router(lti_tool))


def _read_doc(data: bytes, name: str):
    return readers.read_any(data, name, use_docling=settings.pdf_reader, docling_ocr=settings.docling_ocr)


LESSONS = LessonStore(settings.data_dir / "lessons.json")
PROFILE = ProfileStore(settings.data_dir / "profile.json")
_uniflix_router = build_uniflix_router(library, LESSONS, PROFILE, settings.data_dir)
def _ask_llm():
    """The local model for «Ρώτα τη διάλεξη», or None (then the lecture's passages are shown instead)."""
    return client if settings.llm != "off" and client.available() else None


_workspace_router = build_workspace_router(library, LESSONS, PROFILE, _read_doc, refresh_video=_uniflix_router.fresh_video,
                                           ask_llm=_ask_llm)
app.include_router(_workspace_router)
if __name__ == "__main__" or os.environ.get("UNIBRIDGE_WARM") == "1":
    # fill the notes cache in the background at start (not in tests): the first open of a lesson is then instant
    threading.Thread(target=_workspace_router.warm, name="warm-notes", daemon=True).start()
    if settings.llm != "off":       # and load the local model now, so no student request waits for a cold start
        threading.Thread(target=client.warm, name="warm-llm", daemon=True).start()
app.include_router(_uniflix_router)
app.include_router(build_compare_router(_ask_llm))


@app.post("/api/me/erase")
async def erase_my_data(request: Request):
    """«Διαγραφή όλων των δεδομένων μου». Only from StudentBridge's own pages (exact origin), only with the typed word
    in a JSON body, so no other website or the connector can trigger it."""
    origin = request.headers.get("origin", "")
    host = request.headers.get("host", "")
    if not origin or origin != f"http://{host}" or is_extension_origin(origin):
        raise HTTPException(403, "Η διαγραφή γίνεται μόνο από τις Ρυθμίσεις του StudentBridge.")
    try:
        body = await request.json()
    except Exception:
        raise HTTPException(400, "bad json") from None
    if not isinstance(body, dict) or str(body.get("confirm", "")).strip() != erase.CONFIRM:
        raise HTTPException(400, f"Γράψε «{erase.CONFIRM}» για επιβεβαίωση.")
    done = await asyncio.to_thread(erase.erase_all, library, LESSONS, PROFILE, cache, settings.data_dir, _jobs)
    log.info("all student data erased on request")
    return {"ok": True, "erased": done}


# --- «Έλεγξε τις διαφάνειές μου» (lecturer: accessibility check of their own material, code only) ------------------
_CHECKABLE = (".pptx", ".pdf", ".docx")


@app.post("/api/lecturer/check")
async def lecturer_check(request: Request, file: UploadFile = File(...)):
    if is_extension_origin(request.headers.get("origin", "")):
        raise HTTPException(403, "Not allowed from the connector")
    name = Path(file.filename or "").name
    if Path(name).suffix.lower() not in _CHECKABLE:
        raise HTTPException(400, "Δεκτά αρχεία: PowerPoint (.pptx), PDF, Word (.docx).")
    data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, f"Το αρχείο ξεπερνά τα {settings.max_upload_mb} MB")
    try:
        return await asyncio.to_thread(slide_check.check, data, name, _read_doc)
    except Exception as e:
        raise HTTPException(422, f"Δεν διαβάστηκε το αρχείο: {str(e)[:160]}") from None


@app.get("/api/lecturer/check/{rid}")
async def lecturer_check_resource(rid: str, request: Request):
    """The same check for a file already in the library (the demo: one of the course's own decks)."""
    if is_extension_origin(request.headers.get("origin", "")):
        raise HTTPException(403, "Not allowed from the connector")
    res, got = library.resource(rid), library.resource_bytes(rid)
    if not res or not got or Path(res["filename"]).suffix.lower() not in _CHECKABLE:
        raise HTTPException(404, "Δεν βρέθηκε αρχείο PowerPoint/PDF/Word με αυτό το id.")
    return await asyncio.to_thread(slide_check.check, got[0], res["filename"], _read_doc)


@app.get("/library", response_class=HTMLResponse)
def library_page():
    return _page("library.html")


@app.get("/insights", response_class=HTMLResponse)
def insights_page():
    return _page("insights.html")


@app.get("/api/status")
def status():
    return {
        "version": VERSION,
        "llm": _llm_mode(),
        "llm_model": settings.llm_model,
        "vision": bool(settings.vision_model) and _llm_mode() == "on",
        "docling": readers._docling_available() and settings.pdf_reader != "off",
        "tts": tts.available(),
        "wordfreq": lexicon.AVAILABLE,
        "formats": sorted(readers.SUPPORTED),
        "max_upload_mb": settings.max_upload_mb,
        "profiles": [{"id": p.id, "name": p.name, "short": p.short, "uses_ai": bool(p.rewrite or p.summary
                      or p.glossary or p.describe_images)} for p in PROFILES.values()],
    }


@app.post("/api/jobs")
async def create_job(profile: str = Form("clean"), text: str = Form(""), file: UploadFile | None = File(None)):
    if profile not in PROFILES:
        raise HTTPException(400, "Άγνωστο προφίλ")
    if file is not None and file.filename:
        data = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        if len(data) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(413, f"Το αρχείο ξεπερνά τα {settings.max_upload_mb} MB")
        name = Path(file.filename).name
        if Path(name).suffix.lower() not in readers.SUPPORTED:
            raise HTTPException(400, "Δεν υποστηρίζεται αυτός ο τύπος αρχείου. "
                                     f"Δεκτά: {', '.join(sorted(readers.SUPPORTED))}")
    elif text.strip():
        data, name = text.encode("utf-8"), "Κείμενο.md"
    else:
        raise HTTPException(400, "Ανεβάστε ένα αρχείο ή επικολλήστε κείμενο.")
    return {"id": _start_job(data, name, profile)}


def _start_job(data: bytes, name: str, profile: str, title: str = "") -> str:
    job_id = uuid.uuid4().hex[:12]
    job = {"id": job_id, "state": "queued", "profile": profile, "name": name, "done": 0, "total": 0,
           "label": "Σε αναμονή", "error": "", "created": time.time(), "cancel": False, "data": data,
           "audio": {"state": "none"}}
    with _lock:
        _jobs[job_id] = job
        while len(_jobs) > 40:
            _jobs.popitem(last=False)
    _pool.submit(_run, job, data, name, profile, title)
    return job_id


def _run(job: dict, data: bytes, name: str, profile_id: str, title: str = "") -> None:
    try:
        job.update(state="reading", label="Ανάγνωση αρχείου")
        key = hashlib.sha256(data).hexdigest() + Path(name).suffix
        with _lock:
            cached = _parsed.get(key)
        if cached is None:
            cached = readers.read_any(data, name, use_docling=settings.pdf_reader, docling_ocr=settings.docling_ocr)
            with _lock:
                _parsed[key] = cached
                while len(_parsed) > 8:
                    _parsed.popitem(last=False)
        doc = copy.deepcopy(cached)
        if name == "Κείμενο.md" and doc.title in ("Κείμενο", ""):
            doc.title = "Επικολλημένο κείμενο"
        if title:                     # opened from a course: its friendly title, not a PDF file stem («figures_new»)
            doc.title = title
        profile = PROFILES[profile_id]
        wants_ai = bool(profile.rewrite or profile.summary or profile.glossary or profile.describe_images)
        use_llm = settings.llm != "off" and wants_ai and client.available()
        if (profile.rewrite or profile.summary or profile.glossary) and not use_llm and settings.llm != "off":
            doc.warnings.append("Το τοπικό μοντέλο AI δεν είναι διαθέσιμο, οπότε έγιναν μόνο ασφαλείς αλλαγές με "
                                "κανόνες. Ξεκινήστε το Ollama (llm.bat) για πλήρη προσαρμογή.")
        adapter = Adapter(client if use_llm else None, vision_model=settings.vision_model if use_llm else "",
                          should_stop=lambda: job["cancel"], parallel=settings.llm_parallel)
        job.update(state="adapting", doc=doc)

        def progress(done, total, label):
            job.update(done=done, total=total, label=label)

        report = adapter.adapt(doc, profile, progress)
        job.update(state="rendering", label="Δημιουργία σελίδας")
        html_out = render(doc, profile, report, served=True, job_id=job["id"], features=_features())
        fix = None
        if Path(name).suffix.lower() in (".pptx", ".docx"):
            try:
                fixed, changes = office.fix_original(data, name, doc)
                fix = {"bytes": fixed, "changes": changes}
            except Exception as e:
                log.warning("could not build corrected file: %s", e)
        job.update(
            state="done", label="Έτοιμο", html=html_out, doc=doc, report=report, fix=fix,
            checks=checks.check_output(html_out), author=checks.author_report(doc),
            stats={"sections": len(doc.sections), "words": doc.word_count(), "reader": doc.reader},
            warnings=doc.warnings, title=doc.title,
        )
        _log_insights(job, report)
    except Cancelled:
        job.update(state="cancelled", label="Ακυρώθηκε")
    except readers.UnsupportedFile as e:
        job.update(state="error", error=str(e), label="Σφάλμα")
    except Exception as e:
        log.exception("job failed")
        job.update(state="error", error=f"Δεν ήταν δυνατή η επεξεργασία του αρχείου ({e.__class__.__name__}: {e})",
                   label="Σφάλμα")


def _log_insights(job: dict, report) -> None:
    rec = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "job": job["id"], "profile": job["profile"],
           "model": settings.llm_model if report.mode == "ai" else "rules", "prompts": PROMPT_VERSION,
           "before": report.before, "after": report.after, "events": report.events}
    with _lock, open(settings.data_dir / "insights.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def _get(job_id: str) -> dict:
    job = _jobs.get(job_id)
    if not job:
        raise HTTPException(404, "Η εργασία δεν βρέθηκε (ίσως έκλεισε ο server).")
    return job


def _done(job_id: str) -> dict:
    j = _get(job_id)
    if j["state"] != "done":
        raise HTTPException(409, "Δεν είναι ακόμα έτοιμο.")
    return j


@app.get("/api/jobs/{job_id}")
def job_status(job_id: str):
    j = _get(job_id)
    out = {k: j.get(k) for k in ("id", "state", "profile", "name", "done", "total", "label", "error", "title",
                                 "checks", "author", "stats", "warnings")}
    if j.get("report") is not None:
        out["report"] = {k: v for k, v in asdict(j["report"]).items() if k != "events"}
    out["fix"] = j["fix"]["changes"] if j.get("fix") else None
    out["audio"] = {k: v for k, v in j["audio"].items() if k != "bytes"}
    out["partial"] = j["state"] == "adapting" and j.get("doc") is not None and j.get("done", 0) > 0
    return out


@app.post("/api/jobs/{job_id}/cancel")
def cancel(job_id: str):
    _get(job_id)["cancel"] = True
    return {"ok": True}


@app.get("/api/jobs/{job_id}/view", response_class=HTMLResponse)
def view(job_id: str):
    j = _get(job_id)
    if j["state"] == "done":
        return HTMLResponse(j["html"])
    if j["state"] == "adapting" and j.get("doc") is not None:
        # Preview while the model is still working: what is ready is shown, the rest as the original.
        return HTMLResponse(render(j["doc"], PROFILES[j["profile"]], None, served=True, job_id=job_id,
                                   features=_features(), partial=(j["done"], j["total"])))
    raise HTTPException(409, "Δεν είναι ακόμα έτοιμο.")


def _fname(j: dict, ext: str, suffix: str = "") -> dict:
    stem = "".join(c for c in Path(j["name"]).stem if c.isalnum() or c in " -_")[:60].strip() or "unibridge"
    fname = f"{stem} - {suffix or PROFILES[j['profile']].name}{ext}"
    return {"Content-Disposition": f"attachment; filename*=UTF-8''{quote(fname)}"}


@app.get("/api/jobs/{job_id}/download")
def download(job_id: str):
    j = _done(job_id)
    page = render(j["doc"], PROFILES[j["profile"]], j["report"], served=False)
    return Response(page, media_type="text/html; charset=utf-8", headers=_fname(j, ".html"))


@app.get("/api/jobs/{job_id}/docx")
def download_docx(job_id: str):
    j = _done(job_id)
    data = office.export_docx(j["doc"], PROFILES[j["profile"]])
    return Response(data, headers=_fname(j, ".docx"),
                    media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document")


@app.get("/api/jobs/{job_id}/fixed")
def download_fixed(job_id: str):
    j = _done(job_id)
    if not j.get("fix"):
        raise HTTPException(404, "Διορθωμένο αρχείο υπάρχει μόνο για .pptx και .docx.")
    ext = Path(j["name"]).suffix.lower()
    mt = ("application/vnd.openxmlformats-officedocument.presentationml.presentation" if ext == ".pptx"
          else "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    return Response(j["fix"]["bytes"], media_type=mt, headers=_fname(j, ext, "προσβάσιμο"))


# --- speech -----------------------------------------------------------------------------------------------------

@app.post("/api/tts")
async def speak(request: Request):
    if not tts.available():
        raise HTTPException(503, "Η φωνή του UniBridge δεν είναι εγκατεστημένη (setup_voice).")
    body = await request.json()
    text = str(body.get("text", "")).strip()
    if not text:
        raise HTTPException(400, "Χωρίς κείμενο")
    try:
        rate = float(body.get("rate", 1.0))
    except (TypeError, ValueError):
        rate = 1.0
    try:
        return Response(tts.wav(text[:2000], rate), media_type="audio/wav")
    except Exception as e:
        log.warning("tts failed: %s", e)
        raise HTTPException(503, "Η φωνή δεν απάντησε.")


@app.post("/api/jobs/{job_id}/audio")
def start_audio(job_id: str):
    j = _done(job_id)
    if not tts.available():
        raise HTTPException(503, "Η φωνή του UniBridge δεν είναι εγκατεστημένη (setup_voice).")
    if j["audio"]["state"] in ("running", "done"):
        return {"ok": True}
    j["audio"] = {"state": "running", "done": 0, "total": 0}

    def work():
        try:
            def prog(d, t):
                j["audio"].update(done=d, total=t)
            data, ext = tts.document_audio(document_texts(j["doc"]), prog, should_stop=lambda: j["cancel"])
            j["audio"].update(state="done", bytes=data, ext=ext)
        except Exception as e:
            log.exception("audio failed")
            j["audio"] = {"state": "error", "error": str(e)}
    _audio_pool.submit(work)
    return {"ok": True}


@app.get("/api/jobs/{job_id}/audio")
def get_audio(job_id: str):
    j = _done(job_id)
    a = j["audio"]
    if a.get("state") != "done":
        raise HTTPException(409, "Ο ήχος δεν είναι έτοιμος.")
    ext = "." + a["ext"]
    return Response(a["bytes"], media_type="audio/mpeg" if ext == ".mp3" else "audio/wav", headers=_fname(j, ext))


# --- «Εξήγησέ μου», feedback, quality page ----------------------------------------------------------------------

@app.post("/api/explain")
async def explain(request: Request):
    if _llm_mode() != "on":
        raise HTTPException(503, "Το τοπικό AI δεν είναι διαθέσιμο.")
    body = await request.json()
    text, ctx = str(body.get("text", ""))[:1500], str(body.get("context", ""))[:200]
    out = Adapter(client).explain(text, ctx)
    return {"text": out or ""}


@app.post("/api/feedback")
async def feedback(request: Request):
    try:
        item = await request.json()
    except Exception:
        raise HTTPException(400, "bad json")
    rec = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "job": str(item.get("job", ""))[:20],
           "profile": str(item.get("profile", ""))[:20], "block": int(item.get("block", -1) or -1),
           "vote": "up" if item.get("vote") == "up" else "down", "text": str(item.get("text", ""))[:600]}
    with _lock, open(settings.data_dir / "feedback.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"ok": True}


def _read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


@app.get("/api/insights")
def insights():
    runs = _read_jsonl(settings.data_dir / "insights.jsonl")
    fb = _read_jsonl(settings.data_dir / "feedback.jsonl")
    per_profile: dict[str, Counter] = {}
    reasons: Counter = Counter()
    for r in runs:
        c = per_profile.setdefault(r.get("profile", "?"), Counter())
        c["runs"] += 1
        for e in r.get("events", []):
            c[e.get("outcome", "?")] += 1
            if e.get("outcome") == "kept" and e.get("note"):
                note = e["note"].replace("Κρατήθηκε το πρωτότυπο (", "").rstrip(")")
                for part in note.split("; "):
                    reasons[part.split(":")[0].strip()[:90]] += 1
    votes: dict[str, Counter] = {}
    for f in fb:
        votes.setdefault(f.get("profile", "?"), Counter())[f.get("vote", "?")] += 1
    wps = [(r["before"].get("words_per_sentence"), r["after"].get("words_per_sentence")) for r in runs
           if r.get("before", {}).get("words") and r.get("after", {}).get("words")]
    return {
        "runs": len(runs),
        "profiles": {k: dict(v) for k, v in per_profile.items()},
        "reasons": reasons.most_common(8),
        "votes": {k: dict(v) for k, v in votes.items()},
        "recent_feedback": [f for f in fb if f.get("vote") == "down"][-10:],
        "avg_words_per_sentence": [round(sum(x for x, _ in wps) / len(wps), 1),
                                   round(sum(y for _, y in wps) / len(wps), 1)] if wps else None,
        "model": settings.llm_model, "prompts": PROMPT_VERSION,
    }


import atexit  # noqa: E402

atexit.register(tts.close)      # stop the voice process together with UniBridge


if __name__ == "__main__":
    import uvicorn
    port = settings.port
    print(f"\n  UniBridge {VERSION} is running. Open  http://localhost:{port}  in your browser.\n"
          f"  Language model: {_llm_mode()} ({settings.llm_model})   Greek voice: "
          f"{'yes' if tts.available() else 'no (setup_voice)'}   Press Ctrl+C to stop.\n")
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")
