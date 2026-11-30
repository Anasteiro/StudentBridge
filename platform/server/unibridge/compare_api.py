"""«Δες το όπως κάθε φοιτητής»: one passage of the notes, adapted for every reading profile, side by side.

The same ClearNotes adapter and the same guards as a full document: a guard failure keeps the original (status
"kept" with the reason); a passage too short to rewrite stays as it is ("skipped"); profiles that only change the
presentation ("clean", "lowvision") return the original text with their style. Results are cached by the model's own
cache (same prompt -> same answer), so the pitch screen is instant the second time. Nothing leaves the computer.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from typing import Callable

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from .adapter import Adapter
from .content_api import is_extension_origin
from .model import Block, Document, Section
from .profiles import PROFILES

DEFAULT = ["dyslexia", "adhd", "easy", "lowvision"]


class CompareIn(BaseModel):
    text: str = Field("", max_length=2500)
    context: str = Field("", max_length=200)          # section title, helps the model
    profiles: list[str] = Field(default_factory=lambda: list(DEFAULT), max_length=6)


def adapt_one(text: str, context: str, pid: str, llm) -> dict:
    p = PROFILES[pid]
    b = Block(kind="paragraph", text=text)
    doc = Document(title=context or "Απόσπασμα", source_name="compare", source_type="text",
                   sections=[Section(title=context or "Απόσπασμα", blocks=[b])])
    Adapter(llm).adapt(doc, p)
    status = b.adapt_status or ("presentation" if not p.rewrite else "skipped")
    out = {"profile": p.id, "name": p.name, "short": p.short, "status": status, "note": b.adapt_note,
           "style": p.style, "text": text, "items": []}
    if status in ("ai", "rules"):
        out["text"] = b.adapted_text or ""
        out["items"] = list(b.adapted_items)
    sec = doc.sections[0]
    if sec.summary:
        out["summary"] = list(sec.summary)
    if sec.glossary:
        out["glossary"] = [{"term": t, "explain": e} for t, e in sec.glossary]
    return out


def build_router(get_llm: Callable[[], object]) -> APIRouter:
    r = APIRouter()

    @r.post("/api/adapt/compare")
    def compare(body: CompareIn, request: Request):
        """{text, context?, profiles?} -> {original, ai: bool, results: [{profile, name, status: ai|rules|kept|
        skipped|presentation, text, items, note, style, summary?, glossary?}]} in the order asked."""
        if is_extension_origin(request.headers.get("origin", "")):
            raise HTTPException(403, "Not allowed from the connector")
        text = body.text.strip()
        if len(text) < 20:
            raise HTTPException(400, "Διάλεξε ένα μεγαλύτερο κομμάτι κειμένου (τουλάχιστον μια πρόταση).")
        pids = [p for p in dict.fromkeys(body.profiles) if p in PROFILES] or list(DEFAULT)
        llm = get_llm()
        with ThreadPoolExecutor(max_workers=len(pids)) as pool:
            results = list(pool.map(lambda pid: adapt_one(text, body.context.strip(), pid, llm), pids))
        return {"original": text, "ai": llm is not None, "results": results}

    return r
