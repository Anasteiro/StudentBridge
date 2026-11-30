"""The review page's API: list signs by status, inspect one, approve / reject / flag a version.

All writes go through lexicon.review (the single writer). Only this PC can reach these routes (phone.LanLockdown).
Approval here is TECHNICAL approval by the owner. It never marks a sign as linguistically verified.
"""
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

import lexicon

router = APIRouter(prefix="/api/lexicon")
_cfg = {"signs_dir": None, "library": None}
_repair_cache: dict[str, tuple[int, dict | None]] = {}


def setup(signs_dir, library):
    _cfg["signs_dir"], _cfg["library"] = Path(signs_dir), library
    _repair_cache.clear()


def _repaired_info(signs_dir: Path | None, file_rel: str | None) -> dict | None:
    """Return the pose's `repaired` metadata dict if present, cached by file mtime."""
    if not signs_dir or not file_rel or not str(file_rel).startswith("poses/"):
        return None
    p = Path(signs_dir) / file_rel
    try:
        st = p.stat()
    except OSError:
        return None
    key = str(p)
    hit = _repair_cache.get(key)
    if hit and hit[0] == st.st_mtime_ns:
        return hit[1]
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        rep = data.get("repaired")
        val = rep if isinstance(rep, dict) and rep else None
    except (OSError, ValueError):
        val = None
    _repair_cache[key] = (st.st_mtime_ns, val)
    return val


def _lex():
    lx, warning = lexicon.load_for_playback(_cfg["signs_dir"])
    if lx is None:
        raise HTTPException(409, warning or "The quality gate is not set up yet: run server\\migrate.bat once.")
    return lx


def _fact(p, key):
    f = (p or {}).get(key) or {}
    return f.get("value")


def _row(sid, rec, entry, signs_dir=None):
    versions = rec.get("versions", [])
    act = next((v for v in versions if v["version"] == rec.get("active_version")), None)
    newest = max(versions, key=lambda v: v["version"]) if versions else None
    show = act or newest
    q = (show or {}).get("quality") or {}
    rep = _repaired_info(signs_dir, (show or {}).get("file"))
    return {
        "id": sid, "gloss": (entry or {}).get("gloss"), "pack": (entry or {}).get("pack"),
        "status": lexicon.sign_status(rec), "active_version": rec.get("active_version"),
        "versions": len(versions), "pending": sum(v["status"] == "pending" for v in versions),
        "source_kind": _fact((show or {}).get("provenance"), "source_kind"),
        "licence": _fact((show or {}).get("provenance"), "licence"),
        "doubtful": bool((q.get("doubtful") or {}).get("value")) if isinstance(q.get("doubtful"), dict) else bool(q.get("doubtful")),
        "repaired": rep,
        "linguistic": "unverified" if not any(v.get("linguistic") == "signer_verified" for v in versions) else "signer_verified",
    }


@router.get("/summary")
def summary():
    lx, warning = lexicon.load_for_playback(_cfg["signs_dir"])
    if lx is None:
        return {"present": False, "warning": warning}
    return {"present": True, "warning": warning, "revision": lx["revision"], "summary": lexicon.summary(lx),
            "licences": lx.get("licences", {})}


@router.get("/signs")
def signs(status: str = "", q: str = "", source: str = "", doubtful: bool = False, repaired: bool = False,
          limit: int = 200, offset: int = 0):
    lx = _lex()
    entries = getattr(_cfg["library"], "entries", {}) or {}
    signs_dir = _cfg["signs_dir"]
    rows = [_row(sid, rec, entries.get(sid), signs_dir) for sid, rec in lx["signs"].items()]
    if status:
        rows = [r for r in rows if r["status"] == status or (status == "has_pending" and r["pending"])]
    if source:
        rows = [r for r in rows if (r["source_kind"] or "unknown") == source]
    if doubtful:
        rows = [r for r in rows if r["doubtful"]]
    if repaired:
        rows = [r for r in rows if r.get("repaired")]
    if q:
        k = lexicon_norm(q)
        rows = [r for r in rows if k in lexicon_norm(r["id"]) or k in lexicon_norm(r["gloss"] or "")
                or any(k in lexicon_norm(w) for w in (entries.get(r["id"]) or {}).get("words", []))]
    order = {"pending": 0, "needs_correction": 1, "unreviewed": 2, "approved": 3, "rejected": 4, "no_recording": 5}
    # Mechanically repaired poses surface first so they are never hidden from Deaf signer review.
    rows.sort(key=lambda r: (not bool(r.get("repaired")), order.get(r["status"], 9), not r["doubtful"], r["gloss"] or r["id"]))
    return {"total": len(rows), "rows": rows[max(0, offset): max(0, offset) + max(1, min(limit, 2000))]}


def lexicon_norm(s):
    import matcher
    return matcher.normalize(str(s or ""))


@router.get("/sign/{sign_id}")
def sign(sign_id: str):
    lx = _lex()
    rec = lx["signs"].get(sign_id)
    if rec is None:
        raise HTTPException(404, "No such sign in the lexicon.")
    entry = (getattr(_cfg["library"], "entries", {}) or {}).get(sign_id) or {}
    signs_dir = _cfg["signs_dir"]
    out = dict(rec)
    out["versions"] = [dict(v, url="/" + v["file"], repaired=_repaired_info(signs_dir, v.get("file")))
                       for v in rec.get("versions", [])]
    active_v = next((v for v in out["versions"] if v["version"] == rec.get("active_version")), None)
    newest_v = max(out["versions"], key=lambda v: v["version"]) if out["versions"] else None
    out.update(id=sign_id, gloss=entry.get("gloss"), words=entry.get("words", []), pack=entry.get("pack"),
               status=lexicon.sign_status(rec), plays=lexicon.active_file(rec),
               repaired=(active_v or newest_v or {}).get("repaired"),
               linguistic_note="Technical approval only. No qualified GSL signer has verified this sign.")
    return out


class ReviewIn(BaseModel):
    version: int
    action: str
    note: str = ""


@router.post("/sign/{sign_id}/review")
def review(sign_id: str, body: ReviewIn):
    try:
        rec = lexicon.review(_cfg["signs_dir"], sign_id, body.version, body.action, note=body.note[:500], by="owner")
    except lexicon.LexiconError as e:
        raise HTTPException(400, str(e))
    if _cfg["library"] is not None:
        _cfg["library"].reload()
    return {"ok": True, "status": lexicon.sign_status(rec), "active_version": rec.get("active_version"),
            "plays": lexicon.active_file(rec)}


@router.get("/check")
def check():
    entries = getattr(_cfg["library"], "entries", {}) or {}
    issues = lexicon.check(_cfg["signs_dir"], set(entries))
    return {"errors": sum(i["level"] == "error" for i in issues), "warnings": sum(i["level"] == "warning" for i in issues),
            "issues": issues[:500]}
