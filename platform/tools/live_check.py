"""Live mode, measured: streams a WAV file into SignBridge /ws/live in real time (like a microphone, 100 ms chunks),
and reports caption delay, word error against a reference transcript, and what the signer does with each sentence.
127.0.0.1 only. The audio file is local and never committed (lecture audio is CC BY-NC-ND, for this student only).

    python platform/tools/live_check.py --wav .worktrees/audio/clip.wav --lesson 3d5f616fa174 --start 600
        reference = that lesson's caption cues from --start for the clip's length (the offline large-v3 captions)
    python platform/tools/live_check.py --wav clip.wav --ref ref.txt
Needs the `websockets` package (SignBridge's venv has it).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
import statistics
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
import wave

SIGN_WS = "ws://127.0.0.1:8000/ws/live"
PLATFORM = "http://127.0.0.1:8100"
ORIGIN = "http://127.0.0.1:8100"


def words(text: str) -> list[str]:
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(ch for ch in t if unicodedata.category(ch) != "Mn")            # accents folded
    return re.findall(r"[\w]+", t.replace("ς", "σ"))


def wer(ref: list[str], hyp: list[str]) -> float:
    """Word error rate (Levenshtein over words) / len(ref)."""
    if not ref:
        return 0.0 if not hyp else 1.0
    prev = list(range(len(hyp) + 1))
    for i, r in enumerate(ref, 1):
        cur = [i] + [0] * len(hyp)
        for j, h in enumerate(hyp, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (r != h))
        prev = cur
    return prev[-1] / len(ref)


def lesson_terms(lesson: str) -> list[str]:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(f"{PLATFORM}/api/lessons/{lesson}/terms", headers={"Origin": ORIGIN})
    return json.loads(opener.open(req, timeout=120).read())["terms"]


def reference_from_lesson(lesson: str, start: float, dur: float) -> str:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(f"{PLATFORM}/api/lessons/{lesson}/content", headers={"Origin": ORIGIN})
    cues = json.loads(opener.open(req, timeout=120).read())["cues"]
    return " ".join(c["text"] for c in cues if c["start"] >= start - 0.5 and c["end"] <= start + dur + 0.5)


async def stream(path: str, chunk_s: float = 0.1, vocab: str = "") -> dict:
    import websockets
    w = wave.open(path, "rb")
    assert w.getframerate() == 16000 and w.getnchannels() == 1 and w.getsampwidth() == 2, "need 16 kHz mono 16-bit"
    n = int(16000 * chunk_s)
    finals, sent_at = [], {}
    url = SIGN_WS + ("?vocab=" + urllib.parse.quote(vocab) if vocab else "")
    async with websockets.connect(url, origin=ORIGIN, max_size=None) as ws:
        hello = json.loads(await asyncio.wait_for(ws.recv(), 300))
        t0 = time.perf_counter()

        async def reader():
            while True:
                m = json.loads(await ws.recv())
                if m.get("type") == "final":
                    seg = m["segment"]
                    now = time.perf_counter() - t0
                    pos = seg.get("audio_end_s") or 0.0
                    finals.append({"text": seg.get("text", ""), "received_s": now, "audio_end_s": pos,
                                   "delay_s": now - pos, "tokens": seg.get("tokens") or [],
                                   "plan_ms": seg.get("plan_ms")})

        rd = asyncio.create_task(reader())
        i = 0
        while True:
            data = w.readframes(n)
            if not data:
                break
            await ws.send(data)
            i += 1
            await asyncio.sleep(max(0.0, i * chunk_s - (time.perf_counter() - t0)))   # real time, no drift
        for _ in range(int(2.0 / chunk_s)):                                          # 2 s of silence to flush
            await ws.send(b"\x00\x00" * n)
            await asyncio.sleep(chunk_s)
        await asyncio.sleep(8)
        rd.cancel()
    return {"hello": hello, "finals": finals, "audio_s": w.getnframes() / 16000}


def report(res: dict, ref_text: str | None) -> str:
    f = res["finals"]
    delays = [x["delay_s"] for x in f if x["audio_end_s"]]
    hyp = " ".join(x["text"] for x in f)
    kinds: dict[str, int] = {}
    for x in f:
        for t in x["tokens"]:
            kinds[t.get("type", "?")] = kinds.get(t.get("type", "?"), 0) + 1
    tot = sum(kinds.values()) or 1
    lines = [f"audio {res['audio_s']:.0f} s · {len(f)} final segments · {len(words(hyp))} words heard"]
    if delays:
        q = statistics.quantiles(delays, n=10) if len(delays) >= 10 else delays
        lines.append(f"caption delay after the speech: median {statistics.median(delays):.2f} s, "
                     f"p90 {(q[-1] if len(delays) >= 10 else max(delays)):.2f} s, worst {max(delays):.2f} s")
    if ref_text:
        lines.append(f"word error vs reference: {wer(words(ref_text), words(hyp)):.1%} "
                     f"({len(words(ref_text))} reference words)")
    lines.append("signer tokens: " + ", ".join(f"{k} {v} ({v / tot:.0%})" for k, v in sorted(kinds.items())))
    pm = [x["plan_ms"] for x in f if x.get("plan_ms") is not None]
    if pm:
        lines.append(f"sign planning per segment: median {statistics.median(pm):.0f} ms")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", required=True)
    ap.add_argument("--lesson")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--ref")
    ap.add_argument("--json")
    ap.add_argument("--terms", action="store_true", help="give live mode the lesson's key terms (needs --lesson)")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    vocab = ", ".join(lesson_terms(a.lesson)) if a.terms and a.lesson else ""
    if vocab:
        print("terms:", vocab[:120] + ("..." if len(vocab) > 120 else ""))
    res = asyncio.run(stream(a.wav, vocab=vocab))
    ref = open(a.ref, encoding="utf-8").read() if a.ref else (
        reference_from_lesson(a.lesson, a.start, res["audio_s"]) if a.lesson else None)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(report(res, ref))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump({**res, "reference": ref}, fh, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
