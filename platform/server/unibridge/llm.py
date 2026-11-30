"""Talking to the local language model (Ollama). Standard library only, so nothing extra to install.

Everything runs on the user's own computer: lecture material never leaves the machine.
Answers are cached on disk (SQLite), so re-running a document, or a second student choosing the same
profile, is instant.
"""
from __future__ import annotations

import hashlib
import json
import logging
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

log = logging.getLogger("unibridge.llm")


class LLMUnavailable(RuntimeError):
    pass


class Cache:
    def __init__(self, path: Path):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.execute("CREATE TABLE IF NOT EXISTS answers (key TEXT PRIMARY KEY, value TEXT, at REAL)")
        self._db.commit()

    @staticmethod
    def key(*parts: str) -> str:
        return hashlib.sha256("\x1f".join(parts).encode()).hexdigest()

    def get(self, key: str) -> str | None:
        with self._lock:
            row = self._db.execute("SELECT value FROM answers WHERE key=?", (key,)).fetchone()
        return row[0] if row else None

    def put(self, key: str, value: str) -> None:
        with self._lock:
            self._db.execute("INSERT OR REPLACE INTO answers VALUES (?,?,?)", (key, value, time.time()))
            self._db.commit()

    def clear(self) -> int:
        """Forget every stored answer (the student's «delete all my data»)."""
        with self._lock:
            n = self._db.execute("DELETE FROM answers").rowcount
            self._db.commit()
            self._db.execute("VACUUM")
            return n


class OllamaClient:
    def __init__(self, url: str, model: str, timeout: float = 120.0, cache: Cache | None = None,
                 vision_model: str = ""):
        self.url, self.model, self.timeout, self.cache, self.vision_model = url, model, timeout, cache, vision_model
        self._ok_until = 0.0
        # Ollama queues/parallelises requests itself (OLLAMA_NUM_PARALLEL); we just cap how many we send.
        self._sem = threading.BoundedSemaphore(4)

    # -- health
    def available(self) -> bool:
        if time.time() < self._ok_until:
            return True
        try:
            with urllib.request.urlopen(f"{self.url}/api/tags", timeout=2) as r:
                tags = json.load(r)
        except Exception:
            return False
        names = {m.get("name", "") for m in tags.get("models", [])} | {m.get("model", "") for m in tags.get("models", [])}
        if not any(n == self.model or n.split(":")[0] == self.model.split(":")[0] for n in names):
            log.warning("Ollama is running but model %s is not pulled (have: %s)", self.model, sorted(names))
            return False
        self._ok_until = time.time() + 30
        return True

    NUM_CTX = 8192
    KEEP_ALIVE = "30m"

    def warm(self) -> float | None:
        """Load the model into memory now (at start), with the SAME context size chat() uses, so the first student
        request doesn't wait for it. A cold load after a reboot measured 67 s and made «Δες το όπως κάθε φοιτητής»
        time out; warm it is ~1 s. Returns seconds taken, or None if Ollama/the model is not there."""
        if not self.available():
            return None
        body = {"model": self.model, "prompt": "", "keep_alive": self.KEEP_ALIVE, "options": {"num_ctx": self.NUM_CTX}}
        req = urllib.request.Request(f"{self.url}/api/generate", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        t = time.time()
        try:
            with urllib.request.urlopen(req, timeout=max(self.timeout, 300)) as r:
                r.read()
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            log.warning("could not warm the local model: %s", e)
            return None
        log.info("local model ready in %.1f s", time.time() - t)
        return time.time() - t

    def has_vision(self) -> bool:
        return bool(self.vision_model) and self.available()

    # -- calls
    def chat(self, system: str, user: str, *, as_json: bool = False, temperature: float = 0.2,
             images: list[str] | None = None, model: str | None = None, tag: str = "") -> str:
        model = model or self.model
        key = Cache.key(model, tag, system, user, str(as_json), str(temperature), *(images or []))
        if self.cache and (hit := self.cache.get(key)) is not None:
            return hit
        msg = {"role": "user", "content": user}
        if images:
            msg["images"] = images
        body = {
            "model": model, "stream": False,
            "messages": [{"role": "system", "content": system}, msg],
            "options": {"temperature": temperature, "num_ctx": self.NUM_CTX},
            "keep_alive": self.KEEP_ALIVE,
        }
        if as_json:
            body["format"] = "json"
        req = urllib.request.Request(f"{self.url}/api/chat", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with self._sem:
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    data = json.load(r)
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                self._ok_until = 0
                raise LLMUnavailable(str(e)) from e
        text = (data.get("message") or {}).get("content", "").strip()
        if self.cache and text:
            self.cache.put(key, text)
        return text
