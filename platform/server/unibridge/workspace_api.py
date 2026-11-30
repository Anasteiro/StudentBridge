"""Shared profile (SPEC §4), lessons (SPEC §5), alignment (SPEC §6) and the SignBridge status probe.

All of it is for the student's own pages on this computer: the connector extension gets nothing here.
"""
from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path
from typing import Callable

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from . import ask
from .terms import key_terms
from .content_api import is_extension_origin
from .lessons import LessonStore, align, clean_captions, doc_blocks, material_match, parse_cues
from .material_filter import is_personal, personal_name
from .library import Library
from .profile_store import ProfileStore

CAPTION_EXT = (".vtt", ".srt")
MATERIAL_EXT = (".pptx", ".docx", ".pdf", ".md", ".txt")
SIGNBRIDGE = "http://127.0.0.1:8000"


class LessonIn(BaseModel):
    title: str = Field(max_length=200)
    course_id: str = Field(max_length=64)
    captions_resource_id: str = Field("", max_length=64)
    material_resource_ids: list[str] = Field(default_factory=list, max_length=20)
    video: dict = Field(default_factory=dict)


def human_title(name: str) -> str:
    """'διάλεξη_7_γράφοι.vtt' -> 'Διάλεξη 7 γράφοι'. Titles that are not file names stay as they are."""
    stem = Path(name).stem if Path(name).suffix.lower() in CAPTION_EXT + MATERIAL_EXT else name
    stem = re.sub(r"[_\s]+", " ", stem).strip()
    return (stem[:1].upper() + stem[1:]) if stem else "Διάλεξη"


def _ext(name: str) -> str:
    return Path(name or "").suffix.lower()


class AskIn(BaseModel):
    question: str = Field("", max_length=500)


MIN_MATCH = 0.08          # below this no material is about the lecture: align against everything (old behaviour)
BLOCKS_VERSION = "r5"      # bump when readers/doc_blocks change what they extract (r5: icon tokens glued to words)


def build_router(lib: Library, lessons: LessonStore, profile: ProfileStore,
                 read_doc: Callable[[bytes, str], object], signbridge_url: str = SIGNBRIDGE,
                 refresh_video: Callable[[dict], dict] | None = None,
                 ask_llm: Callable[[], object] | None = None) -> APIRouter:
    r = APIRouter()
    memo: dict[str, list[dict]] = {}
    cache_dir = Path(getattr(lib, "root", ".")) / "blocks_cache"

    def parsed_blocks(res: dict) -> list[dict] | None:
        """A file's notes blocks, parsed once per file content (sha256) and reader version: in memory, and on disk so
        a restart doesn't pay again (a 20-PDF lesson took ~17 s to parse on every open). None if the file is gone."""
        sha = res.get("sha256") or ""
        key = f"{BLOCKS_VERSION}-{sha}" if re.fullmatch(r"[0-9a-f]{64}", sha) else ""
        if key and key in memo:
            return memo[key]
        f = cache_dir / f"{key}.json" if key else None
        if f and f.exists():
            try:
                memo[key] = json.loads(f.read_text(encoding="utf-8"))
                return memo[key]
            except (OSError, ValueError):
                pass
        got = lib.resource_bytes(res["id"])
        if not got:
            return None
        out = doc_blocks(read_doc(*got))
        if key:
            memo[key] = out
            try:
                cache_dir.mkdir(parents=True, exist_ok=True)
                tmp = f.with_suffix(".part")
                tmp.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
                tmp.replace(f)
            except OSError:
                pass                      # a read-only disk only loses the speed-up
        return out

    def ui_only(request: Request) -> None:
        origin = request.headers.get("origin", "")
        if origin and is_extension_origin(origin):
            raise HTTPException(403, "Not allowed from the connector")

    # ------------------------------------------------------------------ profile
    @r.get("/api/profile")
    def get_profile(request: Request):
        ui_only(request)
        return profile.get()

    @r.put("/api/profile")
    async def put_profile(request: Request):
        ui_only(request)
        try:
            patch = json.loads((await request.body())[:20000] or b"{}")
        except ValueError:
            raise HTTPException(400, "Μη έγκυρο JSON") from None
        if not isinstance(patch, dict):
            raise HTTPException(400, "Μη έγκυρο προφίλ")
        return profile.update(patch)

    @r.post("/api/profile/reset")
    def reset_profile(request: Request):
        ui_only(request)
        return profile.reset()

    # ------------------------------------------------------------------ lessons
    def _check_resources(course_id: str, ids: list[str]) -> None:
        for rid in ids:
            res = lib.resource(rid) if rid else None
            if rid and (not res or res.get("course_id") != course_id):
                raise HTTPException(400, "Το υλικό δεν ανήκει σε αυτό το μάθημα")

    @r.get("/api/lessons")
    def list_lessons(request: Request):
        ui_only(request)
        titles = {c["id"]: c["title"] for c in lib.courses()}
        return [x | {"course_title": titles.get(x["course_id"], "")} for x in lessons.all() if x["course_id"] in titles]

    @r.post("/api/lessons")
    def create_lesson(body: LessonIn, request: Request):
        ui_only(request)
        if not lib.course(body.course_id):
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        _check_resources(body.course_id, [body.captions_resource_id, *body.material_resource_ids])
        return lessons.create(title=body.title, course_id=body.course_id, video=body.video,
                              captions_resource_id=body.captions_resource_id,
                              material_resource_ids=body.material_resource_ids)

    @r.post("/api/lessons/from-course/{cid}")
    def lesson_from_course(cid: str, request: Request, captions: str = ""):
        """One click from "Τα μαθήματά μου": captions + every readable file of the course + the lecture link."""
        ui_only(request)
        c = lib.course(cid)
        if not c:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        items = c["items"]
        caps = [i for i in items if i["kind"] == "file" and _ext(i["filename"]) in CAPTION_EXT]
        cap = next((i for i in caps if i["id"] == captions), caps[0] if caps else None)
        if cap:
            old = lessons.find(cid, cap["id"])
            if old:
                return old
        mats = [i["id"] for i in items if i["kind"] == "file" and _ext(i["filename"]) in MATERIAL_EXT
                and not personal_name(i["filename"], i.get("title", ""))][:20]
        if not cap and not mats:
            raise HTTPException(400, "Το μάθημα δεν έχει ακόμα υπότιτλους ή σημειώσεις για χώρο μελέτης.")
        vid = next((i for i in items if i["kind"] == "video" and re.match(r"https?://", i.get("source_url") or "")), None)
        video = ({"kind": "delos" if "delos" in (vid.get("source") or "") else "url", "url": vid["source_url"]}
                 if vid else {"kind": "local"})
        title = human_title(cap["title"].removeprefix("Υπότιτλοι: ")) if cap else c["title"]
        return lessons.create(title=title, course_id=cid, captions_resource_id=cap["id"] if cap else "",
                              material_resource_ids=mats, video=video)

    @r.get("/api/lessons/{lid}")
    def get_lesson(lid: str, request: Request):
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        return refresh_video(x) if refresh_video else x

    @r.delete("/api/lessons/{lid}")
    def delete_lesson(lid: str, request: Request):
        ui_only(request)
        if not lessons.delete(lid):
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        return {"ok": True}

    @r.get("/api/lessons/{lid}/content")
    def lesson_content(lid: str, request: Request):
        """Everything the workspace shows: timed captions, notes blocks and their alignment."""
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        if refresh_video:
            x = refresh_video(x)
        cues, materials, blocks = gather(x)
        return {"lesson": x, "cues": cues, "materials": materials, "blocks": blocks,
                "alignment": {"lesson_id": lid, **align_best(cues, materials, blocks)}}

    def align_best(cues: list[dict], materials: list[dict], blocks: list[dict]) -> dict:
        """Align the captions with the material(s) this lecture is about, not with every week's slides in a row.
        Sets materials[].match (0..1) and .primary; alignment["materials"] = the ids it aligned against."""
        score = material_match(blocks, cues) if cues else {}
        for m in materials:
            m["match"] = score.get(m["id"], 0.0)
        best = max(score.values(), default=0.0)
        if len(score) > 1:
            chosen = [mid for mid, s in sorted(score.items(), key=lambda kv: -kv[1])
                      if best >= MIN_MATCH and s >= 0.6 * best][:2]
        else:
            chosen = list(score)
        for m in materials:
            m["primary"] = m["id"] in chosen
        materials.sort(key=lambda m: (not m.get("primary"), -m.get("match", 0.0)))
        use = [b for b in blocks if b.get("material") in chosen] if chosen else blocks
        got = align([{"block_id": b["block_id"], "text": b["text"]} for b in use], cues)
        done = {o["block_id"] for o in got["blocks"]}
        got["blocks"] += [{"block_id": b["block_id"], "start": None, "end": None, "confidence": 0.0}
                          for b in blocks if b["block_id"] not in done]
        got["materials"] = chosen
        return got

    def gather(x: dict) -> tuple[list[dict], list[dict], list[dict]]:
        """(cues, materials, blocks) of a lesson; lists about other students already left out."""
        cues = []
        got = lib.resource_bytes(x["captions_resource_id"]) if x["captions_resource_id"] else None
        if got:
            data, _ = got
            try:
                text = data.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = data.decode("cp1253", errors="replace")
            cues = parse_cues(text)
            if x.get("captions_auto"):     # made by local Whisper: drop its known artifacts (lessons.clean_captions)
                hint = f"Διάλεξη πανεπιστημίου: {x.get('title', '')}. " + ", ".join(x.get("lecturers", []))
                cues = clean_captions(cues, hint)
        materials, blocks = [], []
        for n, rid in enumerate(x["material_resource_ids"]):
            res = lib.resource(rid)
            if not res:
                continue
            try:
                raw = parsed_blocks(res)
            except Exception as e:  # a broken file must not break the whole lesson
                materials.append({"id": rid, "title": res["title"], "error": str(e)[:200]})
                continue
            if raw is None:
                continue
            bl = [b | {"block_id": f"m{n}-{b['block_id']}", "material": rid} for b in raw]
            if is_personal(res["filename"], res["title"], " ".join(b["text"] for b in bl)):
                # a list about other students (grades, attendance): never shown, signed or adapted here
                materials.append({"id": rid, "title": res["title"], "filename": res["filename"], "blocks": 0,
                                  "hidden": "personal"})
                continue
            materials.append({"id": rid, "title": res["title"], "filename": res["filename"], "blocks": len(bl)})
            blocks.extend(bl)
        return cues, materials, blocks

    # ------------------------------------------------------------------ Ρώτα τη διάλεξη
    indexes: dict[str, tuple[str, ask.Index]] = {}

    @r.post("/api/lessons/{lid}/ask")
    def ask_lecture(lid: str, body: AskIn, request: Request):
        """Answer a question ONLY from this lecture's captions and notes, with sources (see unibridge/ask.py)."""
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        if not body.question.strip():
            raise HTTPException(400, "Γράψε μια ερώτηση.")
        key = "|".join([BLOCKS_VERSION, x.get("captions_resource_id", ""), *x.get("material_resource_ids", []),
                        *[(lib.resource(r) or {}).get("sha256", "") for r in x.get("material_resource_ids", [])]])
        hit = indexes.get(lid)
        if not hit or hit[0] != key:
            cues, materials, blocks = gather(x)
            titles = {m["id"]: m["title"] for m in materials}
            primary = set(align_best(cues, materials, blocks)["materials"]) if cues else set()
            # Answers come from the slides and files only, never from the lecturer's speech (owner):
            # recognition misspells scientific terms. Captions still choose this lecture's own deck (primary).
            hit = (key, ask.Index(ask.passages([], blocks, titles, primary)))
            indexes[lid] = hit
        llm = ask_llm() if ask_llm else None
        return ask.answer(body.question, hit[1], llm).public()

    @r.get("/api/lessons/{lid}/terms")
    def lesson_terms(lid: str, request: Request, n: int = 30):
        """The lecture's key terms (frequent in its own slides, uncommon in everyday Greek), for live captions:
        SignBridge /ws/live?vocab=… gives them to the recogniser as context (unibridge/terms.py)."""
        ui_only(request)
        x = lessons.get(lid)
        if not x:
            raise HTTPException(404, "Δεν βρέθηκε το μάθημα")
        cues, materials, blocks = gather(x)
        primary = set(align_best(cues, materials, blocks)["materials"]) if cues else set()
        use = [b for b in blocks if not primary or b.get("material") in primary]
        return {"terms": key_terms([b.get("text", "") for b in use], n=max(1, min(n, 60))),
                "from": "primary" if primary else "all"}

    # ------------------------------------------------------------------ SignBridge
    @r.get("/api/sign/status")
    def sign_status(request: Request):
        ui_only(request)
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 127.0.0.1 only, never a proxy
            with opener.open(signbridge_url + "/api/health", timeout=0.8) as resp:
                ok = resp.status == 200
        except Exception:
            ok = False
        return {"available": ok, "url": signbridge_url, "embed": signbridge_url + "/embed"}

    def warm() -> int:
        """Parse every lesson's material once (fills the notes cache), so the first open on stage is not the slow one.
        Returns how many lessons were warmed. Errors are skipped: a broken file must not stop the others."""
        n = 0
        for x in lessons.all():
            try:
                gather(x)
                n += 1
            except Exception:
                continue
        return n

    r.warm = warm
    return r
