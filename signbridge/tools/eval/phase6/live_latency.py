"""Phase 6: how long after a speaker stops a phrase does the character get it? Measured, not estimated.

It streams a recording to a running SignBridge server over /ws/live at real speed (as a microphone
would), and for every final phrase computes

    latency = time the final arrived  -  time that phrase's audio ended in the stream

The server reports where each phrase ended (`audio_end_s`), so this is speech-end to "text + GSL plan
ready on the client". It does NOT include the character's own queue (the time signs wait behind
earlier signs); that depends on how fast the speaker talks and is reported by tools/benchmark.py.

Run it with the server already running (start.bat), from the project folder:

    server\\.venv\\Scripts\\python.exe tools\\eval\\phase6\\live_latency.py lecture.mp3
    ... --seconds 300            only the first 5 minutes
    ... --out baselines\\latency_mypc.json

Reports median and p95 with the number of phrases. Nothing here says anything about translation quality.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import platform
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "server"))

SR = 16000
CHUNK = 0.1  # seconds of audio per message, like the browser
IDLE = 15    # stop after this long with no reply once all audio is sent


def pct(xs, q):
    xs = sorted(xs)
    if not xs:
        return None
    k = (len(xs) - 1) * q
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


async def run(audio, url, origin):
    import numpy as np
    import websockets

    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    step = int(CHUNK * SR) * 2
    rows, partials = [], 0
    async with websockets.connect(url, origin=origin, max_size=None) as ws:
        hello = json.loads(await ws.recv())
        if hello.get("text") != "ready":
            raise SystemExit(f"server said {hello}")
        t0 = time.monotonic()

        async def send():
            for i in range(0, len(pcm), step):
                # a microphone can only send a chunk once it has been recorded: wait for its END first
                await asyncio.sleep(max(0.0, t0 + (i + step) / (2 * SR) - time.monotonic()))
                await ws.send(pcm[i:i + step])
            await ws.send(b"\0\0" * SR * 2)  # 2 s of silence so the last phrase is closed

        sender = asyncio.create_task(send())
        idle_since = None
        while True:
            try:
                m = json.loads(await asyncio.wait_for(ws.recv(), timeout=1.0))
            except asyncio.TimeoutError:
                if sender.done():
                    idle_since = idle_since or time.monotonic()
                    if time.monotonic() - idle_since > IDLE:
                        break
                continue
            now = time.monotonic() - t0
            if m["type"] == "partial" and m.get("text"):
                partials += 1
            if m["type"] == "final":
                seg = m["segment"]
                end = seg.get("audio_end_s")
                if end is None:
                    continue
                rows.append({"text": seg["text"], "audio_end_s": round(end, 2), "arrived_s": round(now, 2),
                             "latency_s": round(now - end, 3), "plan_ms": seg.get("plan_ms"),
                             "error": seg.get("error")})
                idle_since = None
        sender.cancel()
    return rows, partials


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--server", default="http://localhost:8000")
    ap.add_argument("--seconds", type=float, default=0, help="only the first N seconds (0 = all)")
    ap.add_argument("--out")
    a = ap.parse_args()
    import speech

    audio = speech.load_audio(a.audio)
    if a.seconds:
        audio = audio[: int(a.seconds * SR)]
    url = a.server.rstrip("/").replace("http", "ws", 1) + "/ws/live"
    print(f"Streaming {len(audio) / SR:.0f} s of audio in real time to {url} ...")
    rows, partials = asyncio.run(run(audio, url, a.server.rstrip("/")))
    lat = [r["latency_s"] for r in rows]
    res = {
        "audio": Path(a.audio).name, "audio_s": round(len(audio) / SR, 1), "phrases": len(rows),
        "partials": partials, "median_s": round(statistics.median(lat), 2) if lat else None,
        "p95_s": round(pct(lat, 0.95), 2) if lat else None, "max_s": round(max(lat), 2) if lat else None,
        "plan_ms_median": round(statistics.median([r["plan_ms"] for r in rows if r["plan_ms"] is not None]), 1) if rows else None,
        "failed_plans": sum(bool(r["error"]) for r in rows),
        "machine": platform.platform(), "processor": platform.processor(),
        "measures": "speech end -> final text and GSL plan on the client; excludes the character's sign queue",
    }
    print(json.dumps(res, ensure_ascii=False, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps({"summary": res, "phrases": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Saved", a.out)


if __name__ == "__main__":
    main()
