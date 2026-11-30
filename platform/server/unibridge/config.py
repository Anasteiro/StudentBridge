"""Settings: read from server/settings.txt (copied from settings.example.txt by setup). KEY=value lines."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parent.parent
ROOT = SERVER_DIR.parent


@dataclass
class Settings:
    llm: str = "auto"                     # auto = use Ollama if it answers; off = never
    llm_model: str = "hf.co/ilsp/Llama-Krikri-8B-Instruct-GGUF"
    llm_url: str = "http://127.0.0.1:11434"
    llm_timeout: float = 120.0            # seconds per request; a slow laptop needs time
    vision_model: str = ""                # e.g. qwen2.5vl:7b - picture descriptions; empty = off
    pdf_reader: str = "auto"              # auto = Docling if installed; off = simple reader only
    docling_ocr: bool = False             # OCR for scanned PDFs (slow; needs Docling)
    llm_parallel: int = 2                 # paragraphs sent to the model at the same time
    tts_voice: str = "el_GR-rapunzelina-medium"
    voices_dir: Path = SERVER_DIR / "voices"
    port: int = 8100
    max_upload_mb: int = 60
    data_dir: Path = SERVER_DIR / "data"


def load(path: Path | None = None) -> Settings:
    s = Settings()
    path = path or Path(os.environ.get("UNIBRIDGE_SETTINGS", SERVER_DIR / "settings.txt"))
    values: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            values[k.strip().upper()] = v.strip()
    for k, v in os.environ.items():           # environment overrides the file (handy for tests)
        if k.startswith("UNIBRIDGE_"):
            values[k[len("UNIBRIDGE_"):]] = v

    def get(key, cast, default):
        raw = values.get(key)
        if raw is None or raw == "":
            return default
        try:
            return cast(raw)
        except ValueError:
            return default

    s.llm = get("LLM", str.lower, s.llm)
    s.llm_model = get("LLM_MODEL", str, s.llm_model)
    s.llm_url = get("LLM_URL", str, s.llm_url).rstrip("/")
    s.llm_timeout = get("LLM_TIMEOUT", float, s.llm_timeout)
    s.vision_model = get("VISION_MODEL", str, s.vision_model)
    s.pdf_reader = get("PDF_READER", str.lower, s.pdf_reader)
    s.docling_ocr = get("DOCLING_OCR", lambda x: x.lower() in ("1", "on", "yes", "true"), s.docling_ocr)
    s.llm_parallel = max(1, min(6, get("LLM_PARALLEL", int, s.llm_parallel)))
    s.tts_voice = get("TTS_VOICE", str, s.tts_voice)
    if values.get("VOICES_DIR"):
        s.voices_dir = Path(values["VOICES_DIR"])
    s.port = get("PORT", int, s.port)
    s.max_upload_mb = get("MAX_UPLOAD_MB", int, s.max_upload_mb)
    if values.get("DATA_DIR"):
        s.data_dir = Path(values["DATA_DIR"])
    s.data_dir.mkdir(parents=True, exist_ok=True)
    return s
