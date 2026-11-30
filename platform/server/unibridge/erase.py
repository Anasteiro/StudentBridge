"""«Διαγραφή όλων των δεδομένων μου»: everything this student keeps in StudentBridge, gone, on request.

What is erased: every course and file in the library (synced from eClass, uploaded, auto captions), the study spaces,
the profile (needs, reading profile, theme...), the local AI answer cache, notes/Uniflix/speech caches, the usage
and feedback logs, and the ClearNotes jobs still in memory. What is kept: the institution's LTI configuration
(not personal) and the program itself. The browser's own storage is cleared by the page that asks.
"""
from __future__ import annotations

import shutil
from pathlib import Path

CACHE_DIRS = ("blocks_cache", "uniflix_cache", "tts")
LOG_FILES = ("insights.jsonl", "feedback.jsonl")
CONFIRM = "ΔΙΑΓΡΑΦΗ"


def erase_all(lib, lessons, profile, llm_cache, data_dir: Path, jobs: dict | None = None) -> dict:
    data_dir = Path(data_dir)
    out = {"courses": 0, "lessons": 0, "answers": 0, "caches": 0, "logs": 0, "jobs": 0}
    for c in list(lib.courses()):
        if lib.delete_course(c["id"]):
            out["courses"] += 1
    files = getattr(lib, "files", None)                     # anything left on disk (orphans) goes too
    if files and Path(files).exists():
        for child in Path(files).iterdir():
            shutil.rmtree(child, ignore_errors=True) if child.is_dir() else child.unlink(missing_ok=True)
    out["lessons"] = lessons.clear()
    profile.reset()
    if llm_cache is not None:
        out["answers"] = llm_cache.clear()
    for d in CACHE_DIRS:
        if (data_dir / d).exists():
            shutil.rmtree(data_dir / d, ignore_errors=True)
            out["caches"] += 1
    for f in LOG_FILES:
        if (data_dir / f).exists():
            (data_dir / f).unlink()
            out["logs"] += 1
    if jobs is not None:
        out["jobs"] = len(jobs)
        jobs.clear()
    return out
