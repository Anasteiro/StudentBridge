"""Replay a recording through SignBridge's LiveSession exactly as the live socket would feed it, and compare the live
finals with an offline transcription of the whole file (same model, full context, beam search).

    python live_sim.py <signbridge/server dir> <wav> [<wav> ...] [--chunk 0.1] [--json out.json]

What the number means: the share of words where live recognition disagrees with offline recognition of the same audio.
It isolates errors that streaming itself adds (phrase boundaries, missing context). It is NOT the true word error rate:
no human transcript exists for these recordings, and the offline pass makes its own mistakes.
Environment switches are read by speech.py (e.g. SB_LEFT_CONTEXT=0 for the old behaviour).
"""
import argparse
import json
import re
import sys
import time
import unicodedata
from pathlib import Path


def norm_words(text):
    t = unicodedata.normalize("NFD", text.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("ς", "σ")
    return re.findall(r"[\wά-ώ]+", t)


def wer(ref, hyp):
    d = list(range(len(hyp) + 1))
    for i in range(1, len(ref) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(hyp) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (ref[i - 1] != hyp[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(hyp)] / max(1, len(ref))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("server"); ap.add_argument("wavs", nargs="+")
    ap.add_argument("--chunk", type=float, default=0.1); ap.add_argument("--json", default="")
    ap.add_argument("--offline-cache", default="")
    ap.add_argument("--vocab", default="", help="the lecture's terms, comma separated (what /ws/live?vocab= gets)")
    a = ap.parse_args()
    sys.path.insert(0, a.server)
    import numpy as np
    import speech
    cache = json.loads(Path(a.offline_cache).read_text(encoding="utf-8")) if a.offline_cache and Path(a.offline_cache).exists() else {}
    rows = []
    for wav in a.wavs:
        audio = speech.load_audio(wav)
        if wav not in cache:
            # reference: the strongest offline pass this model allows (beam 5, voice detection, running context)
            segs, _ = speech.get_model().transcribe(audio, language="el", beam_size=5, vad_filter=True,
                                                    condition_on_previous_text=True, initial_prompt=speech.prompt_text("", a.vocab))
            cache[wav] = " ".join(s.text.strip() for s in segs if not speech.is_noise(s))
        ref = cache[wav]
        sess = speech.LiveSession(a.vocab)
        finals, t0 = [], time.time()
        step = int(a.chunk * speech.SR)
        pcm = (np.clip(audio, -1, 1) * 32767).astype(np.int16)
        for i in range(0, len(pcm), step):
            sess.add(pcm[i:i + step].tobytes())
            if sess.ready():
                f, _, _ = sess.step()
                finals += f
        sess.add(np.zeros(2 * speech.SR, dtype=np.int16).tobytes())       # end of the talk: a pause commits the rest
        for _ in range(3):
            f, _, _ = sess.step()
            finals += f
        hyp = " ".join(finals)
        r = {"wav": Path(wav).name, "disagree": round(wer(norm_words(ref), norm_words(hyp)), 4),
             "ref_words": len(norm_words(ref)), "live_words": len(norm_words(hyp)), "phrases": len(finals),
             "secs": round(time.time() - t0, 1)}
        rows.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
        if a.json:
            Path(a.json).write_text(json.dumps({"rows": rows, "finals": finals}, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.offline_cache:
        Path(a.offline_cache).write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
