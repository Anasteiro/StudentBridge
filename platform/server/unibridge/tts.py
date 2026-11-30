"""Offline Greek speech with Piper (rhasspy/piper, voice el_GR-rapunzelina, trained on CC0 data).

Piper runs as a SEPARATE local process (its own small web server on 127.0.0.1), started on first use and kept
alive so the voice stays loaded. Keeping it a separate program also keeps licences clean: Piper is GPL-3.0 and
is installed by the user (setup_voice), not shipped inside UniBridge.

Used for:
  * read-aloud in the browser when the computer has no Greek voice (common on Windows),
  * «Λήψη ήχου»: the adapted material as one MP3 file (lameenc) or WAV if lameenc is missing.
"""
from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import logging
import subprocess
import sys
import threading
import time
import urllib.request
import wave
from pathlib import Path
from typing import Callable

from . import greek

log = logging.getLogger("unibridge.tts")
DEFAULT_VOICE = "el_GR-rapunzelina-medium"


class TTS:
    def __init__(self, voices_dir: Path, cache_dir: Path, voice: str = DEFAULT_VOICE, port: int = 8105,
                 base_url: str | None = None):
        self.voices_dir, self.cache_dir, self.voice, self.port = voices_dir, cache_dir, voice, port
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._base = base_url               # tests inject a fake server here
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()

    # ------------------------------------------------------------------ availability
    @property
    def model(self) -> Path:
        return self.voices_dir / f"{self.voice}.onnx"

    def available(self) -> bool:
        if self._base:
            return True
        return importlib.util.find_spec("piper") is not None and self.model.exists() \
            and importlib.util.find_spec("flask") is not None

    def _url(self) -> str:
        if self._base:
            return self._base
        with self._lock:
            if self._proc is None or self._proc.poll() is not None:
                log.info("starting Piper voice server")
                self._proc = subprocess.Popen(
                    [sys.executable, "-m", "piper.http_server", "-m", str(self.model), "--host", "127.0.0.1",
                     "--port", str(self.port), "--data-dir", str(self.voices_dir)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                url = f"http://127.0.0.1:{self.port}"
                for _ in range(60):          # loading the voice takes a few seconds the first time
                    try:
                        urllib.request.urlopen(url + "/voices", timeout=1).read()
                        break
                    except Exception:
                        time.sleep(0.5)
            return f"http://127.0.0.1:{self.port}"

    def close(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()

    # ------------------------------------------------------------------ speech
    def wav(self, text: str, rate: float = 1.0) -> bytes:
        text = " ".join(text.split())[:2000]
        rate = min(2.0, max(0.5, rate))
        key = hashlib.sha256(f"{self.voice}|{rate:.2f}|{text}".encode()).hexdigest()
        f = self.cache_dir / f"{key}.wav"
        if f.exists():
            return f.read_bytes()
        body = json.dumps({"text": text, "length_scale": round(1 / rate, 3)}).encode()
        req = urllib.request.Request(self._url() + "/synthesize", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        f.write_bytes(data)
        return data

    def document_audio(self, texts: list[str], progress: Callable[[int, int], None] | None = None,
                       should_stop: Callable[[], bool] = lambda: False) -> tuple[bytes, str]:
        """All texts, sentence by sentence, joined with short pauses. Returns (bytes, 'mp3' or 'wav')."""
        sentences = [s for t in texts for s in greek.split_sentences(t)]
        frames, params = [], None
        for i, s in enumerate(sentences):
            if should_stop():
                break
            with wave.open(io.BytesIO(self.wav(s))) as w:
                if params is None:
                    params = w.getparams()
                frames.append(w.readframes(w.getnframes()))
                frames.append(b"\x00" * int(w.getframerate() * 0.4) * w.getsampwidth() * w.getnchannels())
            if progress:
                progress(i + 1, len(sentences))
        if params is None:
            return b"", "wav"
        pcm = b"".join(frames)
        try:
            import lameenc
            enc = lameenc.Encoder()
            enc.set_bit_rate(64)
            enc.set_in_sample_rate(params.framerate)
            enc.set_channels(params.nchannels)
            enc.set_quality(5)
            return enc.encode(pcm) + enc.flush(), "mp3"
        except Exception:
            out = io.BytesIO()
            with wave.open(out, "wb") as w:
                w.setparams(params)
                w.writeframes(pcm)
            return out.getvalue(), "wav"


def document_texts(doc) -> list[str]:
    """What a listener should hear: titles, key points, the adapted (or original) text, picture descriptions."""
    out = [doc.title]
    for sec in doc.sections:
        out.append(sec.title)
        if sec.summary:
            out.append("Με μια ματιά. " + " ".join(sec.summary))
        for b in sec.blocks:
            if b.literal or b.kind in ("table",):
                continue
            if b.kind == "image":
                if b.alt and b.alt_status in ("author", "draft"):
                    out.append("Εικόνα: " + b.alt)
                continue
            if b.adapted_items:
                out.extend(b.adapted_items)
            elif b.adapted_text:
                out.append(b.adapted_text)
            elif b.kind == "list":
                out.extend(i.lstrip("– ") for i in b.items)
            elif b.kind != "notes":
                out.append(b.text)
        for t, d in sec.glossary:
            out.append(f"{t}: {d}")
    return [t for t in out if t and t.strip()]
