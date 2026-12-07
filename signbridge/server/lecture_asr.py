"""Captions for a whole recorded lecture (Uniflix), made on this computer with the local Whisper model.

The platform asks for one lecture; we read its audio from the university's video server (https, *.uoa.gr only,
SPEC §10), turn it into timed Greek captions and keep them in memory until the platform takes them.
The cloud speech option of speech.py is never used here: a whole lecture's audio does not leave the computer.
"""
from __future__ import annotations

import os
import re
import threading
import time
import urllib.parse
import uuid

import numpy as np

SR = 16000
HOSTS = [h.strip().lower() for h in os.environ.get("SB_MEDIA_HOSTS", "uoa.gr").split(",") if h.strip()]
MAX_SECONDS = 4 * 3600
JOBS: dict[str, dict] = {}
_lock = threading.Lock()
_one_at_a_time = threading.Semaphore(1)


def allowed(url: str) -> bool:
    u = urllib.parse.urlsplit(url or "")
    host = (u.hostname or "").lower()
    return u.scheme == "https" and any(host == h or host.endswith("." + h) for h in HOSTS)


def vtt_time(t: float) -> str:
    t = max(0.0, t)
    return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"


# Whisper artifacts seen on a real 1 h Greek lecture: stray foreign-script syllables glued to Greek words
# ("Noです", "разных", "διαινισμάτ들"), speaker-change marks ("Γραμμική Άλγεβρα >>:"), and the hint prompt echoed
# back during silence (the course title at 0:08, then 10 minutes of nothing). Greek and Latin are always kept.
_FOREIGN_SCRIPT = re.compile(r"[\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u3040-\u30FF\u3400-\u9FFF\uAC00-\uD7AF]+")
_LETTERS = re.compile(r"[^\w]+")


def clean_caption_text(text: str) -> str:
    t = _FOREIGN_SCRIPT.sub("", text or "")
    t = re.sub(r">{2,}\s*:?", " ", t)
    return re.sub(r"\s+", " ", t).strip(" -:")


def _squash(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").lower())
    return _LETTERS.sub("", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def clean_captions(items: list[dict], prompt: str = "", quiet_after: float = 30.0) -> list[dict]:
    """[{start, end, text}] -> the same without the artifacts above. A caption that only repeats words of the
    prompt and is followed by `quiet_after` seconds of silence (or nothing) is the prompt echoed, not speech."""
    out = []
    p = _squash(prompt)
    for i, c in enumerate(items):
        text = clean_caption_text(c.get("text", ""))
        if not re.search(r"[^\W\d_]", text):
            continue
        nxt = items[i + 1]["start"] if i + 1 < len(items) else None
        quiet = nxt is None or nxt - c["end"] >= quiet_after
        if p and quiet and len(_squash(text)) >= 5 and _squash(text) in p:
            continue
        out.append({**c, "text": text})
    return out


def to_vtt(segments: list[dict]) -> str:
    out = ["WEBVTT", "", "NOTE Αυτόματοι υπότιτλοι (Whisper, σε αυτόν τον υπολογιστή). Μπορεί να έχουν λάθη.", ""]
    for s in segments:
        text = re.sub(r"\s+", " ", s["text"]).strip()
        if text:
            out += [f"{vtt_time(s['start'])} --> {vtt_time(s['end'])}", text, ""]
    return "\n".join(out)


def _decode(url: str, job: dict) -> np.ndarray:
    """Audio only, 16 kHz mono, straight from the network stream (the video picture is never decoded)."""
    import av
    resampler = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=SR)
    parts, got = [], 0
    with av.open(url, options={"user_agent": "StudentBridge/1.0 (local captions)", "rw_timeout": "30000000"},
                 timeout=30) as c:
        if not c.streams.audio:
            raise ValueError("Το βίντεο δεν έχει ήχο.")
        dur = float(c.duration / 1_000_000) if c.duration else 0.0
        job["duration"] = dur
        for frame in c.decode(audio=0):
            if job.get("cancel"):
                raise InterruptedError
            frame.pts = None
            for f in resampler.resample(frame):
                a = f.to_ndarray().reshape(-1)
                parts.append(a)
                got += len(a)
            if got > MAX_SECONDS * SR:
                break
            if dur:
                job["progress"] = round(0.25 * min(1.0, got / SR / dur), 3)
        parts += [f.to_ndarray().reshape(-1) for f in resampler.resample(None)]
    if not parts:
        raise ValueError("Δεν βρέθηκε ήχος.")
    return np.concatenate(parts).astype(np.float32) / 32768.0


def _run(job: dict, prompt: str) -> None:
    import speech
    with _one_at_a_time:
        try:
            job.update(state="audio", label="Λήψη του ήχου της διάλεξης…")
            audio = _decode(job["url"], job)
            total = len(audio) / SR
            job.update(state="speech", label="Αναγνώριση ομιλίας…", duration=total)
            model = speech.get_model()
            segs, _info = model.transcribe(audio, language="el", beam_size=speech.BEAM, vad_filter=True,
                                           initial_prompt=prompt[:400] or None, condition_on_previous_text=False)
            out = []
            for s in segs:
                if job.get("cancel"):
                    raise InterruptedError
                if getattr(s, "no_speech_prob", 0) > 0.8 and getattr(s, "avg_logprob", 0) < -1.0:
                    continue
                raw_item = {"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text}
                out.append(raw_item)
                cleaned = clean_caption_text(s.text)
                if re.search(r"[^\W\d_]", cleaned):
                    # Publish progressive cues as each Whisper segment finishes so playback can sign immediately.
                    cues = list(job.get("cues") or ())
                    cues.append({"start": raw_item["start"], "end": raw_item["end"], "text": cleaned})
                    job["cues"] = cues
                job["progress"] = round(0.25 + 0.75 * min(1.0, s.end / max(total, 1)), 3)
            out = clean_captions(out, prompt)
            job.update(state="done", progress=1.0, label="", vtt=to_vtt(out), cues=out, segments=len(out),
                       model=f"{speech.MODEL_NAME} ({'GPU' if speech.DEVICE == 'cuda' else 'CPU'})",
                       seconds=round(time.time() - job["started"], 1))
        except InterruptedError:
            job.update(state="cancelled", label="Σταμάτησε.")
        except Exception as e:  # report, never crash the server
            job.update(state="error", label=f"Δεν έγιναν υπότιτλοι: {str(e)[:200]}")


def start(url: str, prompt: str = "") -> dict:
    if not allowed(url):
        raise ValueError("Μόνο βίντεο του Πανεπιστημίου (https, uoa.gr).")
    with _lock:
        for j in JOBS.values():
            if j["url"] == url and j["state"] in ("queued", "audio", "speech", "done"):
                return j
        jid = uuid.uuid4().hex[:12]
        job = {"id": jid, "url": url, "state": "queued", "progress": 0.0, "label": "Σε αναμονή…",
               "started": time.time(), "duration": 0.0, "cues": []}
        JOBS[jid] = job
        if len(JOBS) > 50:  # forget the oldest finished jobs
            for k in [k for k, v in JOBS.items() if v["state"] in ("done", "error", "cancelled")][:10]:
                JOBS.pop(k, None)
    threading.Thread(target=_run, args=(job, prompt), daemon=True).start()
    return job


def public(job: dict) -> dict:
    out = {k: v for k, v in job.items() if k not in ("cancel",)}
    if "cues" in out:
        out["cues"] = list(out["cues"])
    return out
