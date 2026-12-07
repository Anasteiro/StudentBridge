"""Recorded lectures from Uniflix inside StudentBridge: link a library course, list its lectures, open one in the
study space, and make its captions on this computer (SignBridge's local Whisper). See uniflix.py for the rules.
"""
from __future__ import annotations

import json
import re
import threading
import time
import urllib.request
from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from . import uniflix as U
from .content_api import is_extension_origin
from .lessons import LessonStore
from .material_filter import personal_name
from .library import Library
from .profile_store import ProfileStore

READABLE = (".pptx", ".docx", ".pdf", ".md", ".txt")


class LinkIn(BaseModel):
    id: str = Field("", max_length=24)
    url: str = Field("", max_length=500)       # or a pasted Uniflix course link


def _local(url: str, method: str = "GET", body: dict | None = None, timeout: float = 5.0) -> dict:
    """Talk to SignBridge on 127.0.0.1 only, never through a proxy."""
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=timeout) as r:
        return json.loads(r.read())


def build_router(lib: Library, lessons: LessonStore, profile: ProfileStore, data_dir: Path,
                 signbridge_url: str = "http://127.0.0.1:8000", fetcher: U.Fetcher | None = None) -> APIRouter:
    r = APIRouter()
    fx = fetcher or U.Fetcher(Path(data_dir) / "uniflix_cache",
                              enabled=lambda: profile.get()["connections"]["uniflix"])
    ux = U.Uniflix(fx)
    caption_jobs: dict[str, str] = {}          # lesson id -> SignBridge job id
    jlock = threading.Lock()

    def ui_only(request: Request) -> None:
        if is_extension_origin(request.headers.get("origin", "")):
            raise HTTPException(403, "Not allowed from the connector")

    def course_or_404(cid: str) -> dict:
        c = lib.course(cid)
        if not c:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        return c

    def run(fn, *a, **kw):
        try:
            return fn(*a, **kw)
        except U.UniflixOff as e:
            raise HTTPException(409, str(e)) from None
        except U.UniflixError as e:
            raise HTTPException(502, str(e)) from None

    def _fill_facts(x: dict, vid: str) -> dict:
        """Lessons made by an older parser lack the lecturer/date/length: take them from the course's (cached)
        lecture list so the lecturer is credited on screen. Offline, switched off or not found: unchanged."""
        link = (lib.course_meta(x.get("course_id", "")) or {}).get("uniflix") or {}
        if not link.get("id"):
            return x
        try:
            lec = next((l for l in ux.lectures(link["id"]) if l["id"] == vid), None)
        except Exception:
            return x
        if not lec:
            return x
        return lessons.fill_missing(x["id"], {k: lec.get(k) for k in ("lecturers", "date", "seconds")}) or x

    def fresh_video(x: dict) -> dict:
        """A Uniflix lesson whose playable address is still valid for a while (re-read from the player page when it
        is missing or about to expire; a weekday-only title from an older parser is fixed too). Offline or switched
        off: the lesson is returned as it is, never an error."""
        v = x.get("video") or {}
        vid = x.get("uniflix_id", "")
        if v.get("kind") != "uniflix" or not re.fullmatch(U.ID, vid or ""):
            return x
        if not x.get("lecturers"):
            x = _fill_facts(x, vid)
        bad_title = bool(U._WEEKDAY.match((x.get("title") or "").split(" (")[0].strip()))
        if v.get("src") and int(v.get("expires") or 0) > time.time() + 15 * 60 and not bad_title:
            return x
        try:
            p = ux.player(vid)
        except Exception:
            return x
        if not p["media"]:
            return x
        title = ""
        if bad_title:
            c = lib.course(x["course_id"]) or {}
            title = (c.get("title") or "") + (f" (μέρος {x['part']})" if x.get("part") else "")
        return lessons.set_uniflix_video(x["id"], p["media"][0], p.get("expires", 0), title) or x

    r.fresh_video = fresh_video          # the workspace router uses it (app.py wires them)

    # ------------------------------------------------------------------ linking
    @r.get("/api/library/courses/{cid}/uniflix")
    def course_uniflix(cid: str, request: Request, refresh: bool = False):
        """The linked Uniflix course, or the candidates with their evidence. Links automatically only on strong
        evidence (a link inside eClass, or the one course whose title AND a lecturer match)."""
        ui_only(request)
        c = course_or_404(cid)
        meta = lib.course_meta(cid)
        enabled = profile.get()["connections"]["uniflix"]
        out = {"enabled": enabled, "instructors": meta["instructors"], "link": meta["uniflix"], "candidates": []}
        if c["source"] == "demo" or (meta["uniflix"] and not refresh):
            return out
        if not enabled:
            return out
        cands = run(ux.match, c["title"], meta["instructors"], meta["links"])
        out["candidates"] = cands
        if meta["uniflix"] is None:            # never re-link over the student's own choice ("refresh" only lists)
            pick = U.best(cands)
            if pick:
                link = {"id": pick["id"], "title": pick["title"], "department": pick["department"],
                        "how": pick["verdict"], "matched": pick["matched"], "lecturers": pick["lecturers"]}
                lib.set_uniflix(cid, link)
                out["link"] = link
        return out

    @r.put("/api/library/courses/{cid}/uniflix")
    def set_link(cid: str, body: LinkIn, request: Request):
        ui_only(request)
        course_or_404(cid)
        uid = body.id
        if not uid and body.url:
            m = re.search(rf"uniflix\.uoa\.gr/vod/search\?(?:.*&)?c=({U.ID})", body.url)
            if not m:
                raise HTTPException(400, "Επικόλλησε τη διεύθυνση ενός μαθήματος του Uniflix (…/vod/search?c=…).")
            uid = m.group(1)
        if not re.fullmatch(U.ID, uid or ""):
            raise HTTPException(400, "Λάθος μάθημα Uniflix")
        lecs = run(ux.lectures, uid, all_pages=False)
        title = next((x["title"] for x in run(ux.catalogue) if x["id"] == uid), "") or (lecs[0]["course"] if lecs else "")
        names = list(dict.fromkeys(n for x in lecs for n in x["lecturers"]))
        meta = lib.course_meta(cid)
        link = {"id": uid, "title": title, "department": lecs[0]["department"] if lecs else "", "how": "student",
                "matched": U.lecturer_overlap(meta["instructors"], names), "lecturers": names[:8]}
        lib.set_uniflix(cid, link)
        return link

    @r.delete("/api/library/courses/{cid}/uniflix")
    def unlink(cid: str, request: Request):
        ui_only(request)
        course_or_404(cid)
        lib.set_uniflix(cid, {"id": "", "how": "none"})      # "none": the student said this course has no lectures
        return {"ok": True}

    # ------------------------------------------------------------------ lectures
    @r.get("/api/library/courses/{cid}/lectures")
    def course_lectures(cid: str, request: Request):
        ui_only(request)
        course_or_404(cid)
        meta = lib.course_meta(cid)
        link = meta["uniflix"]
        if not link or not link.get("id"):
            raise HTTPException(404, "Το μάθημα δεν έχει συνδεθεί με το Uniflix")
        lecs = U.my_lectures(run(ux.lectures, link["id"]), meta["instructors"])
        for x in lecs:
            ls = lessons.by_uniflix(cid, x["id"])
            x["lesson_id"] = ls["id"] if ls else ""
            x["captions"] = "ready" if ls and ls.get("captions_resource_id") else (
                "working" if ls and ls["id"] in caption_jobs else "none")
        return {"link": link, "lectures": lecs, "sections": len({n for x in lecs for n in x["lecturers"]}) > 1}

    @r.post("/api/uniflix/lectures/{vid}/open")
    def open_lecture(vid: str, request: Request, course_id: str):
        """A study space for one recorded lecture: the original video, the course's notes, captions when ready."""
        ui_only(request)
        c = course_or_404(course_id)
        if not re.fullmatch(U.ID, vid):
            raise HTTPException(400, "Λάθος διάλεξη")
        old = lessons.by_uniflix(course_id, vid)
        if old:
            return fresh_video(old)
        link = lib.course_meta(course_id)["uniflix"] or {}
        lec = None
        if link.get("id"):
            lec = next((x for x in run(ux.lectures, link["id"]) if x["id"] == vid), None)
        p = run(ux.player, vid)
        mats = [i["id"] for i in c["items"] if i["kind"] == "file" and Path(i["filename"]).suffix.lower() in READABLE
                and not personal_name(i["filename"], i.get("title", ""))][:20]
        title = (lec["title"] if lec else c["title"]) + (f" (μέρος {lec['part']})" if lec and lec["part"] else "")
        extra = {"uniflix_id": vid}
        if lec:
            extra |= {"date": lec["date"], "lecturers": lec["lecturers"], "part": lec["part"], "seconds": lec["seconds"]}
        x = lessons.create(title=title, course_id=course_id, material_resource_ids=mats, extra=extra,
                           video={"kind": "uniflix", "url": p["page"], "src": p["media"][0] if p["media"] else ""})
        return lessons.set_uniflix_video(x["id"], x["video"].get("src", ""), p.get("expires", 0)) or x

    # ------------------------------------------------------------------ captions (local Whisper via SignBridge)
    def _finish(lid: str, job: dict) -> dict:
        x = lessons.get(lid)
        stem = re.sub(r"[^\wͰ-Ͽ]+", "_", x["title"])[:60] or "lecture"
        res = lib.import_file(x["course_id"], lib.course(x["course_id"])["source"], f"{stem}.vtt", job["vtt"].encode("utf-8"),
                              title=f"Αυτόματοι υπότιτλοι: {x['title']}", section="Διαλέξεις (Uniflix)",
                              source_url=x["video"]["url"] + "#auto-captions")
        lessons.update(lid, captions_resource_id=res["id"], captions_auto=True)
        return {"state": "done", "progress": 1.0, "label": "", "model": job.get("model", ""),
                "seconds": job.get("seconds")}

    @r.post("/api/lessons/{lid}/captions")
    def make_captions(lid: str, request: Request):
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        x = fresh_video(x)
        src = x["video"].get("src", "")
        if not src:
            raise HTTPException(400, "Δεν βρέθηκε αρχείο βίντεο σε αυτή τη διάλεξη για να γίνουν υπότιτλοι.")
        prompt = f"Διάλεξη πανεπιστημίου: {x['title']}. " + ", ".join(x.get("lecturers", []))
        try:
            job = _local(signbridge_url + "/api/lecture-captions", "POST", {"url": src, "prompt": prompt})
        except Exception:
            raise HTTPException(503, "Οι υπότιτλοι γίνονται από τη SignBridge, που δεν τρέχει. "
                                     "Ξεκίνα το StudentBridge με το start.") from None
        with jlock:
            caption_jobs[lid] = job["id"]
        return {k: job.get(k) for k in ("state", "progress", "label")}

    @r.get("/api/lessons/{lid}/captions")
    def captions_state(lid: str, request: Request):
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        if x.get("captions_resource_id"):
            return {"state": "done", "progress": 1.0, "label": ""}
        jid = caption_jobs.get(lid)
        if not jid:
            return {"state": "none", "progress": 0, "label": ""}
        try:
            job = _local(f"{signbridge_url}/api/lecture-captions/{jid}")
        except Exception:
            return {"state": "error", "progress": 0, "label": "Η SignBridge σταμάτησε να απαντά."}
        if job["state"] == "done":
            with jlock:
                caption_jobs.pop(lid, None)
            return _finish(lid, job)
        if job["state"] in ("error", "cancelled"):
            with jlock:
                caption_jobs.pop(lid, None)
        out = {k: job.get(k) for k in ("state", "progress", "label", "duration")}
        if job.get("cues"):
            out["cues"] = job["cues"]
        return out

    return r
