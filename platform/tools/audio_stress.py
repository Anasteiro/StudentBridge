"""SA7: the same real lecture clip made harder in controlled ways, each streamed through live mode (live_check.py).
Conditions are generated from a local 16 kHz mono WAV (never committed): quieter (−12/−24 dB), white noise at SNR
20/10/5 dB, hum (50 Hz + harmonics), a synthetic room echo, and "far microphone" (−18 dB + echo + noise SNR 15).
    python platform/tools/audio_stress.py --wav .worktrees/audio/clip.wav --lesson ID --start 1230 [--only quiet24,snr5]
Writes the variants next to the clip (…__<cond>.wav) and prints one table row per condition.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import live_check as L  # noqa: E402

SR = 16000
rng = np.random.default_rng(24)


def rms(x):
    return float(np.sqrt(np.mean(x ** 2)) + 1e-12)


def at_snr(x, noise, snr_db):
    return x + noise * (rms(x) / rms(noise)) / (10 ** (snr_db / 20))


def echo(x, rt=0.45):
    n = int(rt * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / (SR * rt / 6.9))
    ir[0] = 1.0
    y = np.convolve(x, ir / np.sqrt(np.sum(ir ** 2)))[: len(x)]
    return y * (rms(x) / rms(y))


def hum(n):
    t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * t) / k for k, f in enumerate((50, 100, 150, 200), 1))


CONDITIONS = {
    "clean": lambda x: x,
    "quiet12": lambda x: x * 10 ** (-12 / 20),
    "quiet24": lambda x: x * 10 ** (-24 / 20),
    "snr20": lambda x: at_snr(x, rng.standard_normal(len(x)), 20),
    "snr10": lambda x: at_snr(x, rng.standard_normal(len(x)), 10),
    "snr5": lambda x: at_snr(x, rng.standard_normal(len(x)), 5),
    "hum": lambda x: at_snr(x, hum(len(x)), 10),
    "echo": lambda x: echo(x),
    "farmic": lambda x: at_snr(echo(x) * 10 ** (-18 / 20), rng.standard_normal(len(x)), 15),
}


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav", required=True)
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--only", default="")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    src = Path(a.wav)
    with wave.open(str(src), "rb") as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float64) / 32768
    ref = None
    vocab = ", ".join(L.lesson_terms(a.lesson))
    names = [n for n in CONDITIONS if not a.only or n in a.only.split(",")]
    print("| condition | word error | delay median / worst | signed / spelled / captions | key term «διανυσ» |")
    print("|---|---|---|---|---|")
    for name in names:
        p = src.with_name(f"{src.stem}__{name}.wav")
        write(p, CONDITIONS[name](x.copy()))
        res = asyncio.run(L.stream(str(p), vocab=vocab))
        ref = ref or L.reference_from_lesson(a.lesson, a.start, res["audio_s"])
        hyp = " ".join(f["text"] for f in res["finals"])
        d = [f["delay_s"] for f in res["finals"] if f["audio_end_s"]]
        kinds = {}
        for f in res["finals"]:
            for t in f["tokens"]:
                kinds[t.get("type")] = kinds.get(t.get("type"), 0) + 1
        tot = sum(kinds.values()) or 1
        wer = L.wer(L.words(ref), L.words(hyp))
        diany = sum(1 for w in L.words(hyp) if w.startswith("διανυσ"))
        dm = f"{np.median(d):.1f} / {max(d):.1f} s" if d else "–"
        print(f"| {name} | {wer:.1%} | {dm} | {kinds.get('sign',0)/tot:.0%} / {kinds.get('spell',0)/tot:.0%} / "
              f"{kinds.get('caption',0)/tot:.0%} | {diany} |", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
