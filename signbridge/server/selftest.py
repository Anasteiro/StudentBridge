"""Checks each part of the speech pipeline separately and times it.

If something freezes, the last line printed shows exactly which step.
Run with selftest.bat (Windows), selftest.command (Mac) or:  python selftest.py
"""
import platform
from pathlib import Path
import shutil
import sys
import threading
import time

LIMIT = 180  # seconds before a step is reported as stuck


def step(name, fn, limit=LIMIT):
    print(f"\n>> {name} ...", flush=True)
    result = {}

    def run():
        try:
            result["value"] = fn()
        except Exception as e:  # report and continue with the next step
            result["error"] = f"{type(e).__name__}: {e}"

    t = time.time()
    th = threading.Thread(target=run, daemon=True)
    th.start()
    th.join(limit)
    took = time.time() - t
    if th.is_alive():
        print(f"   STUCK: still running after {limit} s. Copy this screen into an issue.", flush=True)
        input("Press Enter to exit.")
        sys.exit(1)
    if "error" in result:
        print(f"   FAILED after {took:.1f} s: {result['error']}", flush=True)
        return None
    v = result.get("value")
    shown = "" if v is None or hasattr(v, "shape") else f": {v}"
    print(f"   OK in {took:.1f} s{shown}", flush=True)
    return result.get("value")


def versions():
    out = [f"Python {platform.python_version()} on {platform.platform()}"]
    for mod in ("numpy", "av", "ctranslate2", "onnxruntime", "faster_whisper", "requests", "yt_dlp", "fastapi", "uvicorn", "websockets"):
        try:
            m = __import__(mod)
            v = getattr(m, "__version__", None) or getattr(getattr(m, "version", None), "__version__", "?")
            out.append(f"{mod} {v}")
        except Exception as e:
            out.append(f"{mod} MISSING ({type(e).__name__})")
    return "\n   " + "\n   ".join(out)


def make_test_file():
    import av
    import numpy as np
    path = "selftest_tone.wav"
    t = np.arange(16000 * 2) / 16000
    x = (np.sin(2 * np.pi * 300 * t) * 0.2 * 32767).astype(np.int16)
    with av.open(path, "w", format="wav") as c:
        st = c.add_stream("pcm_s16le", rate=16000)
        st.layout = "mono"
        fr = av.AudioFrame.from_ndarray(x.reshape(1, -1), format="s16", layout="mono")
        fr.sample_rate = 16000
        for p in st.encode(fr):
            c.mux(p)
        for p in st.encode(None):
            c.mux(p)
    return path


if __name__ == "__main__":
    print("SignBridge self-test. Each step prints OK, FAILED or STUCK.", flush=True)
    step("1. Library versions", versions)
    import speech  # noqa: E402  (after the version check, so a broken import is visible above)
    path = step("2. Write a test sound file", make_test_file)
    audio = step("3. Decode it with PyAV", lambda: speech.load_audio(path)) if path else None
    if audio is not None:
        print(f"   ({len(audio) / 16000:.1f} s of audio)")
    print("   (The first time this downloads ~3 GB for your graphics card. A progress bar appears; wait for it.)")
    step("4a. Choose speech engine (tests the GPU the first time)", lambda: (speech.init_engine(), speech.describe())[1], limit=3600)
    step("4b. Load the local Whisper model", lambda: (speech.get_model(), speech.MODEL_NAME)[1], limit=1800)
    if speech.ENGINE == "groq":
        step("4c. Groq cloud recognition", lambda: [s.text for s in speech.groq_transcribe(speech.np.zeros(16000 * 2, dtype=speech.np.float32))] or "reachable")
    import numpy as np  # noqa: E402
    sample = np.random.default_rng(0).normal(0, 0.05, 16000 * 5).astype(np.float32)
    m = speech.get_model() if speech.model_loaded() else None
    if m:
        step("5. Transcribe 5 s WITHOUT voice detection",
             lambda: [s.text for s in m.transcribe(sample, language="el", beam_size=1, vad_filter=False)[0]])
        step("6. Transcribe 5 s WITH voice detection (onnxruntime)",
             lambda: [s.text for s in m.transcribe(sample, language="el", beam_size=1, vad_filter=True)[0]])
        step("7. Live streaming logic", lambda: (lambda s: (s.add((sample * 32767).astype(np.int16).tobytes()), s.step())[1])(speech.LiveSession()))
    step("8a. NVIDIA GPUs visible", lambda: (speech.add_cuda_dlls(), __import__("ctranslate2").get_cuda_device_count())[1])
    step("8b. JavaScript runtime for YouTube", lambda: shutil.which("deno") or shutil.which("node") or "NONE: install Deno for YouTube")
    def phone_check():
        import segno  # noqa: F401
        import phone
        ips = phone.lan_ips()
        phone.ensure_cert(ips)
        return "certificate ready; network addresses: " + (", ".join(ips) or "none found (is Wi-Fi on?)")
    step("9. Phone-as-camera (certificate + QR)", phone_check)
    def hand_model():
        import models
        models.ensure_background()
        t0 = time.time()
        while models.STATE["hand"] == "downloading" and time.time() - t0 < 900:
            time.sleep(1)
        if models.STATE["hand"] != "ready":
            raise RuntimeError(f"hand model {models.STATE['hand']}: {models.STATE['error']} (the app still works with MediaPipe only)")
        ort = Path(__file__).resolve().parent.parent / "web" / "vendor" / "ort"
        miss = [n for n in ("ort-wasm-simd-threaded.jsep.mjs", "ort-wasm-simd-threaded.jsep.wasm") if not (ort / n).exists()]
        if miss:
            raise RuntimeError(f"missing browser runtime files: {miss}")
        return f"ready, {models.HAND.stat().st_size / 1e6:.0f} MB"
    step("10. Better hand-tracking model (downloaded once, runs in the browser)", hand_model, limit=1000)

    def feeder_tests():
        import io
        import unittest
        buf = io.StringIO()
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent / "tests"))
        res = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
        if not res.wasSuccessful():
            raise RuntimeError(f"{len(res.failures) + len(res.errors)} of {res.testsRun} failed:\n" + buf.getvalue()[-3000:])
        return f"{res.testsRun} tests passed" + (f" ({len(res.skipped)} skipped)" if res.skipped else "")
    step("11. Dataset feeder (fake GSLL + GSL data, full flow)", feeder_tests, limit=600)
    print("\nSelf-test finished. If anything failed, copy this screen into an issue.", flush=True)
    input("Press Enter to exit.")
