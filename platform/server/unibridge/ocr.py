"""Text from scanned PDFs, on this computer only (principle 2, docs/PRINCIPLES.md).

On Windows the operating system's own recogniser (Windows.Media.Ocr, Greek included) reads the page images through
ocr_windows.ps1: no download, no network. Elsewhere `available()` is False and ClearNotes says so in plain Greek.
Lines are regrouped into paragraphs from their positions, so the reading profiles get real blocks, not one wall.
"""
from __future__ import annotations

import io
import json
import logging
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

log = logging.getLogger(__name__)
SCRIPT = Path(__file__).with_name("ocr_windows.ps1")
MAX_PAGES = 200


def available() -> bool:
    if os.environ.get("SB_OCR", "on").lower() == "off" or sys.platform != "win32":
        return False
    return SCRIPT.exists() and shutil.which("powershell") is not None


def page_images(data: bytes, max_pages: int = MAX_PAGES) -> list[tuple[int, bytes, str]]:
    """(page number, image bytes, extension) of the biggest picture on each page: the scan itself, not a logo."""
    from pypdf import PdfReader
    out = []
    for i, page in enumerate(PdfReader(io.BytesIO(data)).pages[:max_pages]):
        best = None
        try:
            for im in page.images:
                size = len(im.data)
                if size > 20_000 and (best is None or size > len(best.data)):
                    best = im
        except Exception as e:                       # an unreadable image must not stop the other pages
            log.warning("page %d: image not readable: %s", i + 1, e)
        if best is not None:
            ext = Path(best.name).suffix.lower()
            if ext not in (".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".gif"):
                buf = io.BytesIO()
                best.image.save(buf, format="PNG")       # e.g. raw/flate bitmaps: hand Windows a PNG
                out.append((i + 1, buf.getvalue(), ".png"))
            else:
                out.append((i + 1, best.data, ext))
    return out


def paragraphs(lines: list[dict]) -> list[str]:
    """OCR lines (text, x, y, height) -> paragraphs: a gap clearly taller than a line, or a new indented line, breaks."""
    lines = [l for l in lines if str(l.get("t", "")).strip()]
    if not lines:
        return []
    lines.sort(key=lambda l: (l["y"], l["x"]))
    h = statistics.median([float(l.get("h") or 1) for l in lines]) or 1
    left = statistics.median([float(l["x"]) for l in lines])
    paras, cur, prev = [], [], None
    for l in lines:
        t = str(l["t"]).strip()
        if prev is not None:
            gap = float(l["y"]) - float(prev["y"]) - float(prev.get("h") or h)
            indented = float(l["x"]) - left > 2.5 * h
            if gap > 0.9 * h or (indented and cur):
                paras.append(cur)
                cur = []
        if cur and cur[-1].endswith("-") and t[:1].islower():
            cur[-1] = cur[-1][:-1] + t                # word hyphenated across lines
        else:
            cur.append(t)
        prev = l
    if cur:
        paras.append(cur)
    return [" ".join(p) for p in paras]


def ocr_pdf(data: bytes, lang: str = "el", timeout: int = 900) -> list[tuple[int, list[str]]]:
    """[(page number, [paragraph, ...])] for a scanned PDF. Raises on failure (the caller keeps the plain result)."""
    imgs = page_images(data)
    if not imgs:
        return []
    with tempfile.TemporaryDirectory(prefix="sbocr-") as tmp:
        for n, blob, ext in imgs:
            Path(tmp, f"p{n:04d}{ext}").write_bytes(blob)
        out = Path(tmp, "ocr.json")
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
        subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File",
                        str(SCRIPT), "-Dir", tmp, "-Out", str(out), "-Lang", lang],
                       check=True, capture_output=True, timeout=timeout, creationflags=flags)
        pages = json.loads(out.read_text(encoding="utf-8-sig") or "[]")
    result = []
    for p in pages:
        if p.get("name", "") == "ocr.json":
            continue
        try:
            n = int(Path(p["name"]).stem[1:])
        except ValueError:
            continue
        result.append((n, paragraphs(p.get("lines") or [])))
    return sorted(result)


def looks_like_text(paras: list[str], min_words: int = 20, min_clean: float = 0.65) -> bool:
    """Whether OCR found real writing. Handwriting read by a print recogniser gives fragments like «ε.Α)Ο3» and
    «νοΩα» (mixed alphabets, digits and punctuation inside words): such output must never reach a student."""
    import re
    words = [w.strip(".,;:·!?«»\"'()[]") for p in paras for w in p.split()]
    words = [w for w in words if w]
    if len(words) < min_words:
        return False
    greek = re.compile(r"^[α-ωάέήίόύώϊϋΐΰς]+$", re.I)
    latin = re.compile(r"^[a-z]+$", re.I)
    clean = sum(1 for w in words if len(w) >= 2 and (greek.match(w) or latin.match(w))
                and not (w[1:] != w[1:].lower() and w[1:] != w[1:].upper()))
    return clean / len(words) >= min_clean
