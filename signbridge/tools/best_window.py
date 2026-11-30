"""Which 30-60 seconds of a lecture make the best live demo?

Reads a live recording (transcripts/live_*.srt, written by the server while it translated) and tries
every window of 30 to 60 seconds that starts at the beginning of a piece of speech. Each window is
replayed ON ITS OWN, from an empty queue - exactly what happens in the demo when you press play at
that moment - with the same catch-up rule the player uses (tools/catchup.py).

A window scores well when most words become real signs, few become captions, none are skipped,
and the character stays close to the speaker.

    python tools/best_window.py                   the newest live recording
    python tools/best_window.py --srt FILE --top 5

The times printed count from the moment the translation was switched on in that recording. If the
video was already playing at, say, 2:10 when it was switched on, add 2:10 to find the spot.
"""
import argparse
import glob
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Windows writes to a file in cp1252 when output is redirected (catchup.bat > file): no Greek. Force UTF-8.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)

import matcher  # noqa: E402
import lemma  # noqa: E402
import catchup as cu  # noqa: E402

GREEK = __import__("re").compile(r"[Α-Ωα-ωΆ-Ώά-ώϊϋΐΰς]+")


def clean_share(lib, text):
    """Share of the words a Greek dictionary knows: Whisper's mishearings ("πρωτογενναίο", "σήμερο")
    and students' names are not in it, so a window of chatter or bad recognition scores low."""
    words = GREEK.findall(text)
    if not words:
        return 0.0
    ok = sum(1 for w in words if matcher.normalize(w) in matcher.STOP_NORM or matcher.normalize(w) in lib.words
             or (lemma.lemmas(w) and not w[:1].isupper()))
    return ok / len(words)


def clock(ms):
    s = int(ms // 1000)
    return f"{s // 60}:{s % 60:02}"


def score_window(lib, cues):
    t0 = cues[0][0]
    shifted = [(s - t0, e - t0, x) for s, e, x in cues]
    out = cu.simulate(cu.segments(lib, shifted, asr_delay=0), cu.NewRule())
    words = lambda kind: sum(len(t["word"].split()) for k, t, _ in out if (k in ("caption", "catchup_caption") if kind == "caption" else k == kind))
    total = sum(len(t["word"].split()) for _, t, _ in out) or 1
    share = {k: words(k) / total for k in ("signed", "spelled", "caption", "dropped")}
    delays = [d / 1000 for k, _, d in out if d is not None] or [0]
    share["clean"] = clean_share(lib, " ".join(c[2] for c in cues))
    # signs are the point; a skipped word is the worst outcome, then a caption, then slow spelling;
    # and a window the audience cannot follow (misheard words, names, chatter) is no demo at all
    score = share["signed"] - 2 * share["dropped"] - 0.5 * share["caption"] - 0.2 * share["spelled"] \
        - 0.02 * max(0, statistics.median(delays) - 5) - 2 * (1 - share["clean"])
    return score, share, statistics.median(delays), max(delays), total


def best(lib, cues, top=3, shortest=30000, longest=60000):
    found = []
    for i, (start, _, _) in enumerate(cues):
        for j in range(i, len(cues)):
            length = cues[j][1] - start
            if length > longest:
                break
            if length >= shortest:
                found.append((score_window(lib, cues[i:j + 1]), i, j))
    found.sort(key=lambda f: -f[0][0])
    picked = []
    for f in found:                                   # no two overlapping windows in the list
        s, e = cues[f[1]][0], cues[f[2]][1]
        if all(e <= cues[p[1]][0] or s >= cues[p[2]][1] for p in picked):
            picked.append(f)
        if len(picked) == top:
            break
    return picked


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--srt")
    ap.add_argument("--top", type=int, default=3)
    a = ap.parse_args()
    path = a.srt
    if not path:
        live = sorted(glob.glob(os.path.join(ROOT, "transcripts", "live_*.srt")), key=os.path.getmtime)
        if not live:
            sys.exit("No transcripts/live_*.srt yet: translate a lecture live with the extension first.")
        path = live[-1]
    lib = matcher.SignLibrary()
    cues = cu.from_srt(path)
    print(f"{os.path.basename(path)}: best demo windows (times from when the translation was switched on)\n")
    for n, ((score, share, med, worst, total), i, j) in enumerate(best(lib, cues, a.top), 1):
        start, end = cues[i][0], cues[j][1]
        print(f"#{n}  {clock(start)} - {clock(end)}  ({(end - start) / 1000:.0f} s, {total} words)")
        print(f"    signed {100 * share['signed']:.0f}%  spelled {100 * share['spelled']:.0f}%  "
              f"caption {100 * share['caption']:.0f}%  skipped {100 * share['dropped']:.0f}%   "
              f"delay {med:.1f} s (worst {worst:.1f} s)   clean text {100 * share['clean']:.0f}%")
        text = " ".join(c[2] for c in cues[i:j + 1])
        print(f"    «{text[:300]}{'…' if len(text) > 300 else ''}»\n")


if __name__ == "__main__":
    main()
