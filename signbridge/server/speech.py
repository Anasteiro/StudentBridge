"""Speech recognition for SignBridge: picks the best engine available, decodes audio,
transcribes files and live streams.

Engines, best first:
  * groq  - Whisper large-v3 hosted by Groq (free API key, needs internet). Most accurate on
            any laptop; audio is sent to Groq.
  * local GPU - Whisper large-v3 on an NVIDIA card (e.g. RTX 3060), fully offline.
  * local CPU - Whisper small, offline but clearly less accurate for Greek.

Settings live in server/settings.txt (KEY=value lines), e.g. GROQ_API_KEY=gsk_...

Live mode follows WhisperLive / whisper_streaming: the browser streams raw 16 kHz PCM over a
WebSocket, a voice detector finds phrases, and each finished phrase is transcribed once.
"""
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

import numpy as np

from matcher import normalize

SR = 16000
ROOT = Path(__file__).resolve().parent
SETTINGS = ROOT / "settings.txt"

# Phrases Whisper sometimes invents on silence in Greek videos.
HALLUCINATIONS = ("υποτιτλ", "παρακολουθησατε", "authorwave", "subtitles", "εγγραφειτε",
                  "ευχαριστω πολυ για την παρακολουθηση")
# Context given to Whisper: it spells these words correctly more often.
BASE_PROMPT = "Καλημέρα σε όλους. Ξεκινάμε το σημερινό μάθημα στο πανεπιστήμιο."


def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)


def load_settings():
    """settings.txt -> environment (real environment variables win).

    settings.txt is the user's own (their Groq key goes there), so it is never shipped: the first run
    makes it from settings.example.txt, and an update never overwrites it."""
    if not SETTINGS.exists():
        try:
            shutil.copyfile(SETTINGS.with_name("settings.example.txt"), SETTINGS)
        except OSError:
            return
    for line in SETTINGS.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            if v.strip():
                os.environ.setdefault(k.strip(), v.strip())


load_settings()
GROQ_KEY = os.environ.get("GROQ_API_KEY", "").strip()
ENGINE_PREF = os.environ.get("ENGINE", "auto").lower()       # auto / groq / local
DEVICE_PREF = os.environ.get("WHISPER_DEVICE", "auto").lower()  # auto / cuda / cpu
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
USE_VAD = os.environ.get("SIGNBRIDGE_VAD", "1") != "0"
THREADS = int(os.environ.get("WHISPER_THREADS", str(min(8, os.cpu_count() or 4))))
VOCAB = os.environ.get("VOCABULARY", "")  # course words, comma separated
GROQ_MODEL = os.environ.get("GROQ_MODEL", "whisper-large-v3")

# Filled in by init_engine()
ENGINE = None      # "groq" or "local"
DEVICE = None      # "cuda" or "cpu"
MODEL_NAME = None
BEAM = 1

_model = None
_load_lock = threading.Lock()
_init_lock = threading.Lock()
run_lock = threading.Lock()  # one local transcription at a time


# ---------------------------------------------------------------- GPU setup
def add_cuda_dlls():
    """On Windows the NVIDIA libraries come as pip packages (nvidia-cublas-cu12,
    nvidia-cudnn-cu12): make their DLL folders visible to CTranslate2."""
    if os.name != "nt":
        return
    for site in sys.path:
        for d in glob.glob(os.path.join(site, "nvidia", "*", "bin")):
            try:
                os.add_dll_directory(d)
            except OSError:
                pass
            if d not in os.environ.get("PATH", ""):
                os.environ["PATH"] = d + os.pathsep + os.environ.get("PATH", "")


GPU_CHECK = """
import sys, numpy as np
sys.path.insert(0, {root!r})
import speech
speech.add_cuda_dlls()
from faster_whisper import WhisperModel
m = WhisperModel({model!r}, device="cuda", compute_type="float16")
list(m.transcribe(np.zeros(16000, dtype=np.float32), language="el")[0])
print("GPU OK")
"""


def gpu_works(model):
    """Tests the GPU in a separate process: a missing NVIDIA library can crash the whole
    program on Windows instead of raising an error, so we never risk it in the server."""
    if DEVICE_PREF == "cpu":
        return False
    add_cuda_dlls()
    try:
        import ctranslate2
        if ctranslate2.get_cuda_device_count() == 0:
            return False
    except Exception:
        return False
    marker = ROOT / f".gpu_ok_{model}"
    if marker.exists():
        return True
    log(f"NVIDIA GPU found. Downloading the '{model}' model the first time (~3 GB, with a progress bar below).")
    log("You can stop with Ctrl+C and start again later: the download continues where it stopped.")
    try:
        from faster_whisper.utils import download_model
        download_model(model)  # shows a progress bar; resumes if interrupted
    except Exception as e:
        log(f"Could not download '{model}' ({e!r}): using the CPU for now.")
        return False
    log("Download finished. Testing the graphics card...")
    code = GPU_CHECK.format(root=str(ROOT), model=model)
    try:
        r = subprocess.run([sys.executable, "-c", code], timeout=1800, capture_output=True, text=True)
    except subprocess.TimeoutExpired:
        log("GPU test timed out: using the CPU.")
        return False
    if r.returncode == 0 and "GPU OK" in r.stdout:
        marker.write_text("ok")
        log("GPU works.")
        return True
    tail = (r.stderr or r.stdout or "").strip().splitlines()[-3:]
    log("GPU test failed, using the CPU instead: " + " | ".join(tail))
    return False


def init_engine():
    global ENGINE, DEVICE, MODEL_NAME, BEAM
    with _init_lock:
        if ENGINE:
            return
        want_model = os.environ.get("WHISPER_MODEL")
        gpu_model = want_model or "large-v3"
        DEVICE = "cuda" if gpu_works(gpu_model) else "cpu"
        MODEL_NAME = want_model or ("large-v3" if DEVICE == "cuda" else "small")
        BEAM = int(os.environ.get("WHISPER_BEAM", "5" if DEVICE == "cuda" else "1"))
        ENGINE = "groq" if GROQ_KEY and ENGINE_PREF in ("auto", "groq") else "local"
        log(f"Speech engine: {describe()}")


def describe():
    local = f"{MODEL_NAME} on {'GPU' if DEVICE == 'cuda' else 'CPU'}"
    if ENGINE == "groq":
        return f"Groq {GROQ_MODEL} (cloud; local fallback: {local})"
    return f"local Whisper {local}"


def get_model():
    global _model
    init_engine()
    with _load_lock:
        if _model is None:
            from faster_whisper import WhisperModel
            log(f"Loading Whisper '{MODEL_NAME}' on {DEVICE} (first time it downloads)...")
            t = time.time()
            if DEVICE == "cuda":
                # int8_float16: half the GPU memory of float16 (2.1 vs 4.0 GB for large-v3), word error no worse
                # (22.4 % vs 23.9 % on the dense K03 clip, MEASUREMENTS.md): leaves room for Krikri and avoids the
                # out-of-memory fail-fast crash seen. WHISPER_COMPUTE=float16 restores the old setting.
                _model = WhisperModel(MODEL_NAME, device="cuda", compute_type=os.environ.get("WHISPER_COMPUTE", "int8_float16"))
            else:
                _model = WhisperModel(MODEL_NAME, device="cpu", compute_type="int8", cpu_threads=THREADS)
            log(f"Model ready in {time.time() - t:.1f} s.")
    return _model


def model_loaded():
    return _model is not None


def clean_vocab(text: str, limit: int = 400) -> str:
    """A lecture's terms from the client: words only (letters, digits, - and spaces, comma-separated), capped, so a
    client can't push arbitrary instructions or a huge prompt into the recogniser."""
    words = [re.sub(r"[^\w\- ]", "", w, flags=re.UNICODE).strip() for w in (text or "").split(",")]
    out = ", ".join(w for w in words if w)
    return out[:limit].rsplit(",", 1)[0] if len(out) > limit else out


def prompt_text(previous="", vocab_extra=""):
    terms = ", ".join(t for t in (vocab_extra, VOCAB) if t)
    vocab = f" Όροι: {terms}." if terms else ""
    return (BASE_PROMPT + vocab + " " + previous)[-600:]


# ---------------------------------------------------------------- audio
def load_audio(path):
    """Decode any audio/video file to 16 kHz mono float32 samples.

    Done here instead of inside faster-whisper, whose decoder breaks with newer PyAV
    versions ("unexpected keyword argument 'metadata_errors'").
    """
    import av

    resampler = av.audio.resampler.AudioResampler(format="s16", layout="mono", rate=SR)
    parts = []
    with av.open(str(path)) as container:
        if not container.streams.audio:
            raise ValueError("The file has no audio track.")
        for frame in container.decode(audio=0):
            frame.pts = None
            parts += [f.to_ndarray().reshape(-1) for f in resampler.resample(frame)]
        parts += [f.to_ndarray().reshape(-1) for f in resampler.resample(None)]
    if not parts:
        return np.zeros(0, dtype=np.float32)
    return np.concatenate(parts).astype(np.float32) / 32768.0


def to_wav(audio):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    return buf.getvalue()


def speech_regions(audio, pause_ms=500):
    from faster_whisper.vad import VadOptions, get_speech_timestamps
    audio = np.asarray(audio, dtype=np.float32)
    return get_speech_timestamps(audio, VadOptions(threshold=0.4, min_silence_duration_ms=pause_ms, speech_pad_ms=150))


class Seg:
    def __init__(self, start, end, text, no_speech_prob=0.0, avg_logprob=0.0):
        self.start, self.end, self.text = start, end, text
        self.no_speech_prob, self.avg_logprob = no_speech_prob, avg_logprob


def is_noise(seg):
    text = normalize(seg.text.strip())
    if not text or any(h in text for h in HALLUCINATIONS):
        return True
    return seg.no_speech_prob > 0.6 and seg.avg_logprob < -1.0


class NoiseGate:
    """Live mode must not sign words nobody said. Whisper turns room noise into stock phrases («Σας ευχαριστώ»,
    «Αμήν»: measured on a real lecture with platform/tools/live_check.py). The gate is RELATIVE to the room's
    noise floor (20th percentile of 50 ms frames over the last 30 s), so a quiet speaker in a quiet room still passes:
      * a phrase whose loudest 50 ms is less than SPEECH_MARGIN_DB above the floor is not sent to Whisper at all;
      * a phrase that comes back as a stock phrase is kept only if it was clearly spoken (STOCK_MARGIN_DB)."""
    FRAME = SR // 20
    SPEECH_MARGIN_DB = 12.0
    STOCK_MARGIN_DB = 25.0
    STOCK = {"σασ ευχαριστω", "ευχαριστω", "ευχαριστω πολυ", "ευχαριστουμε", "αμην", "μουσικη"}

    def __init__(self, window_s: float = 30.0):
        from collections import deque
        self.frames = deque(maxlen=int(window_s * SR / self.FRAME))

    @classmethod
    def _frame_db(cls, x) -> np.ndarray:
        x = np.asarray(x, dtype=np.float32)
        n = len(x) // cls.FRAME
        if n == 0:
            rms = np.array([np.sqrt(np.mean(x ** 2))]) if len(x) else np.array([0.0])
        else:
            rms = np.sqrt(np.mean(x[: n * cls.FRAME].reshape(n, cls.FRAME) ** 2, axis=1))
        return 20 * np.log10(np.maximum(rms, 1e-7))

    def observe(self, x) -> None:
        self.frames.extend(self._frame_db(x).tolist())

    def floor_db(self) -> float:
        return float(np.percentile(self.frames, 20)) if self.frames else -60.0

    @classmethod
    def peak_db(cls, x) -> float:
        """Sustained peak: the 3rd-loudest 50 ms frame. Speech stays loud for several frames; a cough, a door or a
        clap is one or two (a single -16 dB burst let «Αμήν» through with the plain maximum)."""
        f = np.sort(cls._frame_db(x))
        return float(f[-3] if len(f) >= 3 else f[-1])

    def is_speech(self, x) -> bool:
        return self.peak_db(x) >= self.floor_db() + self.SPEECH_MARGIN_DB

    def drop_text(self, text: str, x) -> bool:
        t = " ".join(normalize(text).replace(".", " ").replace("!", " ").split())
        return t in self.STOCK and self.peak_db(x) < self.floor_db() + self.STOCK_MARGIN_DB


# ---------------------------------------------------------------- Groq (cloud)
class CloudError(Exception):
    pass


def groq_transcribe(audio, prompt=""):
    """Up to ~10 minutes of audio -> list of Seg, via Groq's Whisper large-v3."""
    import requests

    for attempt in range(3):
        r = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {GROQ_KEY}"},
            files={"file": ("audio.wav", to_wav(audio), "audio/wav")},
            data={"model": GROQ_MODEL, "language": "el", "temperature": "0",
                  "response_format": "verbose_json", "prompt": prompt[-400:]},
            timeout=120,
        )
        if r.status_code == 429 and attempt < 2:  # rate limit: wait and retry
            wait = min(20.0, float(r.headers.get("retry-after", "3") or 3))
            log(f"Groq rate limit, waiting {wait:.0f} s...")
            time.sleep(wait)
            continue
        if r.status_code != 200:
            raise CloudError(f"Groq error {r.status_code}: {r.text[:200]}")
        data = r.json()
        segs = data.get("segments") or [{"start": 0, "end": len(audio) / SR, "text": data.get("text", "")}]
        return [Seg(s["start"], s["end"], s["text"], s.get("no_speech_prob", 0.0), s.get("avg_logprob", 0.0))
                for s in segs]
    raise CloudError("Groq rate limit")


def cloud_chunks(audio, max_s=600):
    """Split long audio at pauses into pieces Groq accepts (25 MB limit on the free plan)."""
    regions = speech_regions(audio)
    chunks, start, end = [], None, None
    for r in regions:
        if start is None:
            start = r["start"]
        elif r["end"] - start > max_s * SR:
            chunks.append((start, end))
            start = r["start"]
        end = r["end"]
    if start is not None:
        chunks.append((start, end))
    out = []
    for a, b in chunks:  # a single region longer than the limit: cut it hard
        while b - a > max_s * SR:
            out.append((a, a + max_s * SR))
            a += max_s * SR
        out.append((a, b))
    return out


# ---------------------------------------------------------------- files
def _local_segments(audio):
    model = get_model()
    opts = dict(language="el", beam_size=BEAM, condition_on_previous_text=False,
                repetition_penalty=1.1, initial_prompt=prompt_text())
    if DEVICE == "cpu":
        opts["temperature"] = [0.0, 0.2, 0.4]  # fewer slow retries on a laptop CPU
    try:
        segs, _ = model.transcribe(audio, vad_filter=USE_VAD, vad_parameters={"threshold": 0.35}, **opts)
        for s in segs:
            yield s
    except Exception as e:  # the voice detector (onnxruntime) can fail on some PCs
        if not USE_VAD:
            raise
        log(f"VAD failed, transcribing without it: {e!r}")
        segs, _ = model.transcribe(audio, vad_filter=False, **opts)
        yield from segs


def _cloud_segments(audio, on_progress):
    previous = ""
    pieces = cloud_chunks(audio)
    for i, (a, b) in enumerate(pieces):
        for s in groq_transcribe(audio[a:b], prompt_text(previous)):
            s.start += a / SR
            s.end += a / SR
            previous = (previous + " " + s.text)[-300:]
            yield s
        if on_progress:
            on_progress((i + 1) / len(pieces))


def transcribe_audio(audio, on_segment=None, on_progress=None):
    """Whole recording -> list of (start, end, text). Calls on_segment as each one is ready."""
    init_engine()
    duration = len(audio) / SR
    out = []
    t = time.time()
    log(f"Transcribing {duration:.0f} s of audio with {describe()}...")

    def consume(segs, offset=0.0):
        for s in segs:
            if on_progress and ENGINE == "local":
                on_progress(min(1.0, s.end / max(duration, 0.1)))
            if is_noise(s):
                continue
            item = (round(s.start + offset, 2), round(s.end + offset, 2), s.text.strip())
            out.append(item)
            log(f"  {item[0]:7.1f}s  {item[2]}")
            if on_segment:
                on_segment(*item)

    offset = 0.0
    if ENGINE == "groq":
        try:
            consume(_cloud_segments(audio, on_progress))
            log(f"Done: {len(out)} segments in {time.time() - t:.1f} s.")
            return out
        except Exception as e:
            offset = out[-1][1] if out else 0.0
            log(f"Cloud transcription failed ({e}); continuing on this PC from {offset:.0f} s.")
    with run_lock:
        consume(_local_segments(audio[int(offset * SR):]), offset)
    log(f"Done: {len(out)} segments in {time.time() - t:.1f} s.")
    return out


# ---------------------------------------------------------------- live
KEEP_MARGIN = 0.15   # Whisper's word times run early at the join: a word of the phrase ends clearly after the cut


def keep_after(segs, cut: float, previous: str = "") -> str:
    """Text of the words that end clearly after `cut` seconds (the left context is cut back off). A first word that
    only repeats the end of the previous phrase is dropped too."""
    out = []
    for s in segs:
        if is_noise(s):
            continue
        for w in (s.words or []):
            if w.end > cut + KEEP_MARGIN:
                out.append(w.word)
    fold = lambda x: re.sub(r"[^\w]", "", x.lower())
    prev = [fold(x) for x in previous.split()[-2:]]
    while out and prev and fold(out[0]) and fold(out[0]) in prev:
        out.pop(0)
    return "".join(out).strip()


def agreed_prefix(a: str, b: str) -> str:
    """LocalAgreement-2 (Macháček et al. 2023, ufal/whisper_streaming, MIT): the words two consecutive
    hypotheses share from the start are unlikely to change. Only captions use this; signs wait for the final."""
    out = []
    for x, y in zip(a.split(), b.split()):
        if x != y:
            break
        out.append(x)
    return " ".join(out)


class LiveSession:
    """Streaming recogniser for one WebSocket client.

    1. The voice detector (Silero VAD, very fast) finds where speech is in the buffer.
    2. Speech followed by a short pause is a finished phrase: transcribed once (with the best
       engine), sent as "final".
    3. Speech still going on is transcribed locally as a "partial" caption (only when that is
       fast: GPU or local engine).
    Temperature 0 only: Whisper's default retries on unclear audio took 15-20 s per step on a CPU.
    """

    MIN_NEW = 0.8       # seconds of new audio before looking again
    PAUSE = 0.6         # silence after speech that ends a phrase
    MAX_PHRASE = 8.0    # commit even without a pause after this long
    # Left context (experiment, OFF by default): when a phrase starts right after the previous one, the audio just
    # before it is put in front of it and the context's words are cut back off (word timestamps). Measured on two K03
    # clips against an offline beam-5 pass (research/tools/live_sim.py): disagreement 24.6 -> 16.9 % on one, but
    # 22.5 -> 25.1 % on the other (Whisper's word times run early at the join and the phrase's own first word is lost);
    # 22.8 -> 23.8 % overall. SB_LEFT_CONTEXT=1.0 turns it on for further tests. Local engine only.
    LEFT_CONTEXT = float(os.environ.get("SB_LEFT_CONTEXT", "0"))

    @staticmethod
    def partials_need_model():
        init_engine()
        return ENGINE == "local" or DEVICE == "cuda"

    def __init__(self, vocab: str = ""):
        init_engine()
        self.vocab = clean_vocab(vocab)   # the lecture's own terms (platform: /api/lessons/{id}/terms)
        self.buf = np.zeros(0, dtype=np.float32)
        self.new = 0
        self.previous = ""
        self.partials = ENGINE == "local" or DEVICE == "cuda"
        self.offset = 0         # samples already cut from the front of buf (stream position of buf[0])
        self.last_partial = ""  # LocalAgreement-2: words two partials in a row agree on are "stable"
        self.stable = ""
        self.last_end_s = None  # stream time (s) where the last final phrase ended - for latency
        self.gate = NoiseGate()  # never sign what room noise made Whisper invent (see NoiseGate)
        self.tail = np.zeros(0, dtype=np.float32)   # the last LEFT_CONTEXT seconds of audio already committed
        self.tail_end = None                        # stream position (samples) where that audio ends

    def add(self, pcm16: bytes):
        x = np.frombuffer(pcm16, dtype=np.int16).astype(np.float32) / 32768.0
        self.gate.observe(x)
        self.buf = np.concatenate([self.buf, x])
        self.new += len(x)

    def ready(self):
        return self.new >= self.MIN_NEW * SR

    def _local(self, audio, ctx=None):
        if not run_lock.acquire(timeout=0.2):  # a file/YouTube job is using the model
            return None
        try:
            if ctx is not None and len(ctx):
                cut = len(ctx) / SR
                segs, _ = get_model().transcribe(
                    np.concatenate([ctx, audio]), language="el", beam_size=BEAM, temperature=0.0, vad_filter=False,
                    condition_on_previous_text=False, word_timestamps=True,
                    repetition_penalty=1.1, initial_prompt=prompt_text(self.previous, self.vocab),
                )
                return keep_after(segs, cut, self.previous)
            segs, _ = get_model().transcribe(
                audio, language="el", beam_size=BEAM, temperature=0.0, vad_filter=False,
                condition_on_previous_text=False, without_timestamps=True,
                repetition_penalty=1.1, initial_prompt=prompt_text(self.previous, self.vocab),
            )
            return " ".join(s.text.strip() for s in segs if not is_noise(s)).strip()
        finally:
            run_lock.release()

    def _context(self, start):
        """Audio to put before a phrase starting at buf[start], or None (no recent speech right before it)."""
        L = int(self.LEFT_CONTEXT * SR)
        if L <= 0 or self.tail_end is None or ENGINE == "groq":
            return None
        gap = self.offset + start - self.tail_end           # samples between the last committed audio and this phrase
        if gap >= L:
            return None
        return np.concatenate([self.tail, self.buf[:start]])[-L:]

    def _final(self, audio, ctx=None):
        if ctx is not None:
            return self._local(audio, ctx)
        if ENGINE == "groq":
            try:
                segs = groq_transcribe(audio, prompt_text(self.previous, self.vocab))
                return " ".join(s.text.strip() for s in segs if not is_noise(s)).strip()
            except Exception as e:
                log(f"Groq failed for this phrase ({e}); using the local model.")
        return self._local(audio)

    def step(self):
        """Returns (final_texts, partial_text, busy). Runs in a worker thread."""
        self.new = 0
        n = len(self.buf)
        speech = speech_regions(self.buf, int(self.PAUSE * 1000) - 100)
        if not speech:
            self.offset += max(0, len(self.buf) - SR // 2)
            self.buf = self.buf[-SR // 2:]  # keep only the last 0.5 s
            return [], "", False
        pause = int(self.PAUSE * SR)
        done = [c for c in speech if c["end"] <= n - pause]
        ongoing = speech[len(done):]
        start = speech[0]["start"]
        if not done and ongoing and n - start > self.MAX_PHRASE * SR:
            done, ongoing = speech, []  # very long phrase without a pause: commit it
        if done:
            end = done[-1]["end"]
            t = time.time()
            phrase = self.buf[start:end]
            if not self.gate.is_speech(phrase):        # room noise: not even sent to Whisper
                text = ""
            else:
                text = self._final(phrase, self._context(start))
                if text and self.gate.drop_text(text, phrase):
                    log(f"live: dropped «{text}» (stock phrase from quiet audio)")
                    text = ""
            if text is None:
                return [], "", True
            self.last_end_s = (self.offset + end) / SR
            keep = int(max(self.LEFT_CONTEXT, 0) * SR)
            self.tail = np.concatenate([self.tail, self.buf[:end]])[-keep:] if keep else self.tail[:0]
            self.tail_end = self.offset + end
            self.offset += end
            self.buf = self.buf[end:]
            self.last_partial = self.stable = ""
            if not text:
                return [], "", False
            self.previous = (self.previous + " " + text)[-300:]
            log(f"live ({(end - start) / SR:.1f} s audio, {time.time() - t:.1f} s): {text}")
            return [text], "", False
        if self.partials and n - ongoing[0]["start"] > 0.5 * SR and self.gate.is_speech(self.buf[ongoing[0]["start"]:]):
            partial = self._local(self.buf[ongoing[0]["start"]:])
            if partial:
                self.stable = agreed_prefix(self.last_partial, partial)
                self.last_partial = partial
            return [], partial or "", partial is None
        return [], "", False
