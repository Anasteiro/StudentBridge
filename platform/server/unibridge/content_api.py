"""StudentBridgeContentAPI: the only door into the content library.

Two kinds of callers:
  * the StudentBridge pages on this computer (same origin) - browse, open, delete, upload, load demo data, pair;
  * the StudentBridge Connector browser extension - only with a token it got by pairing, and only to add material
    the student chose. It never sends passwords or cookies; it sends files and where they came from.
"""
from __future__ import annotations

import json
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Callable

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from pydantic import BaseModel, Field

from .library import ImportRefused, Library, MAX_BYTES

HOST = re.compile(r"^[a-z0-9.-]+(:\d+)?$")
EXT_ORIGINS = ("chrome-extension://", "moz-extension://")


def is_extension_origin(origin: str) -> bool:
    return origin.startswith(EXT_ORIGINS)


class Item(BaseModel):
    url: str = Field(max_length=2000)
    date: str = Field("", max_length=60)
    size: str = Field("", max_length=40)


class CourseListing(BaseModel):
    code: str = Field(max_length=80)
    title: str = Field("", max_length=300)
    url: str = Field("", max_length=2000)
    items: list[Item] = Field(default_factory=list, max_length=3000)
    instructors: list[str] = Field(default_factory=list, max_length=12)   # from the course home page
    video_links: list[str] = Field(default_factory=list, max_length=20)   # uniflix.uoa.gr links seen in the course


class StatusRequest(BaseModel):
    institution: str = Field(max_length=120)
    courses: list[CourseListing] = Field(max_length=200)


class LinkRequest(BaseModel):
    institution: str = Field(max_length=120)
    course_code: str = Field(max_length=80)
    course_title: str = Field("", max_length=300)
    course_url: str = Field("", max_length=2000)
    title: str = Field(max_length=300)
    url: str = Field(max_length=2000)
    section: str = Field("", max_length=500)
    kind: str = Field("link", pattern="^(link|restricted|video|external)$")
    note: str = Field("", max_length=300)


class DelosLecture(BaseModel):
    institution: str = Field(max_length=120)
    url: str = Field(max_length=2000)
    title: str = Field(max_length=300)
    course: str = Field("", max_length=300)
    captions: str = Field("", max_length=2_000_000)    # WebVTT text, only when the page itself offers it
    captions_lang: str = Field("", max_length=20)


class PairRequest(BaseModel):
    code: str = Field(max_length=20)
    label: str = Field("StudentBridge Connector", max_length=80)


def _inst(value: str) -> str:
    v = value.strip().lower()
    if not HOST.match(v):
        raise HTTPException(400, "Μη έγκυρο ίδρυμα")
    return v


def build_router(lib: Library, start_job: Callable[..., str], profiles: set[str],
                 demo_loader: Callable[[Library], int]) -> APIRouter:
    r = APIRouter()
    fails: dict[str, list[float]] = defaultdict(list)

    def ui_only(request: Request) -> None:
        """Student-facing actions: never from an extension or another site."""
        origin = request.headers.get("origin", "")
        if origin and is_extension_origin(origin):
            raise HTTPException(403, "Not allowed from the connector")

    def connector(request: Request) -> None:
        auth = request.headers.get("authorization", "")
        token = auth[7:].strip() if auth.lower().startswith("bearer ") else ""
        if not lib.check_token(token):
            raise HTTPException(401, "Ο σύνδεσμος δεν είναι συνδεδεμένος. Κάνε ξανά σύνδεση με κωδικό.")

    # ---------------- student-facing ----------------
    @r.get("/api/library")
    def library(request: Request):
        ui_only(request)
        return {"courses": lib.courses(), "connected": len(lib.tokens())}

    @r.get("/api/library/courses/{cid}")
    def course(cid: str, request: Request):
        ui_only(request)
        c = lib.course(cid)
        if not c:
            raise HTTPException(404, "Δεν βρέθηκε")
        # Subtitles made by local speech recognition only drive the signer: never listed for the student
        # (owner: scientific vocabulary is misrecognised; nothing built from speech is shown).
        c["items"] = [i for i in c.get("items", []) if not str(i.get("source_url", "")).endswith("#auto-captions")]
        return c

    @r.delete("/api/library/courses/{cid}")
    def delete_course(cid: str, request: Request):
        ui_only(request)
        if not lib.delete_course(cid):
            raise HTTPException(404, "Δεν βρέθηκε")
        return {"ok": True}

    @r.delete("/api/library/resources/{rid}")
    def delete_resource(rid: str, request: Request):
        ui_only(request)
        if not lib.delete_resource(rid):
            raise HTTPException(404, "Δεν βρέθηκε")
        return {"ok": True}

    @r.get("/api/library/resources/{rid}/file")
    def resource_file(rid: str, request: Request):
        ui_only(request)
        got = lib.resource_bytes(rid)
        if not got:
            raise HTTPException(404, "Δεν υπάρχει αρχείο")
        data, name = got
        from urllib.parse import quote
        return Response(data, media_type="application/octet-stream",
                        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(name)}"})

    @r.post("/api/library/resources/{rid}/open")
    def open_resource(rid: str, request: Request, profile: str = Form("clean")):
        ui_only(request)
        if profile not in profiles:
            raise HTTPException(400, "Άγνωστο προφίλ")
        got = lib.resource_bytes(rid)
        if not got:
            raise HTTPException(404, "Αυτό το υλικό δεν είναι αποθηκευμένο εδώ (άνοιξέ το στην πηγή του).")
        data, name = got
        title = str((lib.resource(rid) or {}).get("title") or "").strip()[:200]
        return {"id": start_job(data, name, profile, title)}

    @r.post("/api/library/upload")
    async def upload(request: Request, file: UploadFile = File(...), course: str = Form("Τα αρχεία μου"),
                     section: str = Form("")):
        ui_only(request)
        data = await file.read(MAX_BYTES + 1)
        title = (course or "Τα αρχεία μου").strip()[:300]
        cid = lib.map_course("upload", "local", title.lower(), title)
        try:
            return lib.import_file(cid, "upload", file.filename or "file", data, section=section[:500]) | {"course": cid}
        except ImportRefused as e:
            raise HTTPException(400, str(e)) from None

    @r.post("/api/library/demo")
    def demo(request: Request):
        ui_only(request)
        return {"courses": demo_loader(lib)}

    @r.delete("/api/library/source/{source}")
    def delete_source(source: str, request: Request):
        ui_only(request)
        return {"deleted_courses": lib.delete_source(source)}

    @r.post("/api/connect/code")
    def pair_code(request: Request):
        ui_only(request)
        return {"code": lib.new_pair_code(), "expires_in": 600}

    @r.post("/api/connect/revoke")
    def revoke(request: Request):
        ui_only(request)
        return {"revoked": lib.revoke_tokens()}

    # ---------------- connector (browser extension) ----------------
    @r.post("/api/connect/pair")
    def pair(body: PairRequest, request: Request):
        key = request.client.host if request.client else "?"
        now = time.time()
        fails[key] = [t for t in fails[key] if now - t < 600]
        if len(fails[key]) >= 8:
            raise HTTPException(429, "Πολλές λάθος προσπάθειες. Περίμενε λίγα λεπτά.")
        token = lib.redeem_pair_code(body.code, body.label)
        if not token:
            fails[key].append(now)
            raise HTTPException(400, "Λάθος ή ληγμένος κωδικός. Πάρε νέο κωδικό από το StudentBridge.")
        return {"token": token}

    @r.get("/api/connect/ping")
    def ping(request: Request):
        connector(request)
        return {"ok": True, "profiles": sorted(profiles), "max_mb": MAX_BYTES // 2**20}

    @r.post("/api/connect/eclass/status")
    def eclass_status(body: StatusRequest, request: Request):
        connector(request)
        inst = _inst(body.institution)
        out = []
        for c in body.courses:
            cid = lib.find_course("eclass_browser", inst, c.code)
            known = bool(cid)
            if not cid and c.title.strip():
                # The student chose this course to scan: it exists in the platform even with no files yet (or none
                # picked), so its Uniflix lectures can still be linked (owner bug report).
                cid = lib.map_course("eclass_browser", inst, c.code, c.title[:300], c.url[:2000])
            if c.instructors or c.video_links:
                lib.set_course_meta("eclass_browser", inst, c.code, instructors=c.instructors,
                                    links=[u for u in c.video_links if u.startswith("https://uniflix.uoa.gr/")])
            out.append({"code": c.code, "known": known,
                        "items": lib.status_of(cid, [i.model_dump() for i in c.items])})
        return {"courses": out}

    @r.post("/api/connect/eclass/import")
    async def eclass_import(request: Request, meta: str = Form(...), file: UploadFile = File(...)):
        connector(request)
        try:
            m = json.loads(meta)
            inst = _inst(str(m["institution"]))
            code = str(m["course_code"])[:80]
        except (ValueError, KeyError, TypeError):
            raise HTTPException(400, "Λάθος στοιχεία") from None
        data = await file.read(MAX_BYTES + 1)
        cid = lib.map_course("eclass_browser", inst, code, str(m.get("course_title", ""))[:300],
                             str(m.get("course_url", ""))[:2000])
        try:
            res = lib.import_file(cid, "eclass_browser", str(m.get("filename") or file.filename or "file"), data,
                                  title=str(m.get("title", ""))[:300], section=str(m.get("section", ""))[:500],
                                  source_url=str(m.get("url", ""))[:2000], remote_date=str(m.get("date", ""))[:60],
                                  remote_size=str(m.get("size", ""))[:40])
        except ImportRefused as e:
            raise HTTPException(400, str(e)) from None
        return res | {"course": cid}

    @r.post("/api/connect/eclass/link")
    def eclass_link(body: LinkRequest, request: Request):
        connector(request)
        cid = lib.map_course("eclass_browser", _inst(body.institution), body.course_code, body.course_title,
                             body.course_url)
        return lib.add_link(cid, "eclass_browser", body.title, body.url, section=body.section, kind=body.kind,
                            note=body.note) | {"course": cid}

    @r.post("/api/connect/delos/lecture")
    def delos_lecture(body: DelosLecture, request: Request):
        connector(request)
        inst = _inst(body.institution)
        title = body.course.strip() or "Διαλέξεις Delos"
        cid = lib.map_course("delos_browser", inst, title.lower(), title)
        res = lib.add_link(cid, "delos_browser", body.title, body.url, kind="video",
                           note="Το βίντεο μένει στο Delos· εδώ κρατάμε μόνο τον σύνδεσμο.")
        if body.captions.strip().startswith("WEBVTT"):
            stem = re.sub(r"[^\wͰ-Ͽ]+", "_", body.title)[:80] or "lecture"
            cap = lib.import_file(cid, "delos_browser", f"{stem}.vtt", body.captions.encode("utf-8"),
                                  title=f"Υπότιτλοι: {body.title}", source_url=body.url + "#captions")
            res["captions"] = cap
        return res | {"course": cid}

    return r


def load_demo(lib: Library, samples: Path) -> int:
    """Clearly-labelled sample courses so the platform can be tried without any account."""
    plan = {
        ("DEMO-GRAPH", "ΔΟΚΙΜΑΣΤΙΚΟ · Θεωρία Γράφων"): ["διάλεξη_γράφοι.pptx", "σημειώσεις_γράφοι.docx",
                                                     "διάλεξη_7_γράφοι.vtt"],
        ("DEMO-TEXT", "ΔΟΚΙΜΑΣΤΙΚΟ · Ακαδημαϊκό κείμενο"): ["κείμενο.md"],
    }
    n = 0
    for (code, title), files in plan.items():
        cid = lib.map_course("demo", "demo.studentbridge", code, title)
        for f in files:
            p = samples / f
            if p.exists():
                lib.import_file(cid, "demo", p.name, p.read_bytes(), section="Υλικό", source_url=f"demo:{code}/{f}")
        n += 1
    return n
