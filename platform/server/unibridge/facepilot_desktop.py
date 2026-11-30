"""«Κατέβασε το FacePilot»: the Windows app built on this computer (facepilot/desktop/build.bat), offered from
127.0.0.1. Nothing is fetched from or sent to the internet; if no build exists, the page says how to make one.

    GET /api/facepilot/desktop           → {available, version, file, mb, built, sha256, unsigned: true}
    GET /api/facepilot/desktop/download  → the zip (attachment), 404 if none
"""
from __future__ import annotations

import hashlib
import re
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

ZIP = re.compile(r"^FacePilot-win64-(\d+\.\d+\.\d+)\.zip$")


def _vkey(v: str) -> tuple:
    return tuple(int(x) for x in v.split("."))


def latest(dist: Path) -> tuple[Path, str] | None:
    if not dist.is_dir():
        return None
    found = [(p, m.group(1)) for p in dist.iterdir() if p.is_file() and (m := ZIP.match(p.name))]
    return max(found, key=lambda x: _vkey(x[1])) if found else None


def build_router(dist: Path) -> APIRouter:
    r = APIRouter()
    sums: dict[tuple, str] = {}

    @r.get("/api/facepilot/desktop")
    def info():
        got = latest(dist)
        if not got:
            return {"available": False, "how": "facepilot\\desktop\\build.bat"}
        p, v = got
        st = p.stat()
        key = (p.name, st.st_size, st.st_mtime_ns)
        if key not in sums:
            h = hashlib.sha256()
            with p.open("rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
            sums[key] = h.hexdigest()
        return {"available": True, "version": v, "file": p.name, "mb": round(st.st_size / 1e6, 1),
                "built": time.strftime("%Y-%m-%d", time.localtime(st.st_mtime)), "sha256": sums[key],
                "unsigned": True, "platform": "Windows 10/11, 64-bit"}

    @r.get("/api/facepilot/desktop/download")
    def download():
        got = latest(dist)
        if not got:
            raise HTTPException(404, "Δεν υπάρχει ακόμα έκδοση για λήψη. Τρέξε facepilot\\desktop\\build.bat.")
        return FileResponse(got[0], filename=got[0].name, media_type="application/zip")

    return r
