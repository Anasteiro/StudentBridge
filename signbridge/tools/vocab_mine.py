"""Finds the words that cost SignBridge the most, by reading real Greek.

Why this exists
---------------
Vocabulary work was being prioritised by guesswork. Every word the library misses gets spelled out
letter by letter, and spelling is slow, so a missing word has a real and measurable price in
seconds. This reads whatever Greek you point it at - lecture subtitles, transcripts, a folder of
them - and ranks the missing words by the price we pay for them:

    cost = how often it appears  x  how long the character spends spelling it

That ordering is not the same as plain frequency. A short word we miss ten times costs less than a
long one we miss six times, and the long one should be recorded first. The output is a worklist:
record or import these, in this order, and the demo gets faster by this many seconds.

Words are grouped by their dictionary form, so the different forms of one word count together:
"πίνακα" and "πίνακας" are one entry worth 89 occurrences, not two worth 37 and 31.

Run it from the project folder:

    python tools/vocab_mine.py lecture.srt
    python tools/vocab_mine.py subs/ --top 200 --out worklist.json
    python tools/vocab_mine.py --youtube https://www.youtube.com/playlist?list=...

--youtube takes a video, a playlist or a channel and reads its Greek subtitles. Subtitles rather
than audio on purpose: the question here is which words come up and how often, and subtitles give
hours of that in seconds, where transcribing the same hours would take most of a night.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "server"))

import benchmark  # noqa: E402  (same folder)
import matcher  # noqa: E402

READABLE = {".txt", ".srt", ".vtt", ".md"}


def sources(paths):
    """Every readable file under the paths given, as (name, text, seconds-of-speech-or-None)."""
    for p in paths:
        files = []
        if os.path.isdir(p):
            for base, _, names in os.walk(p):
                files += [os.path.join(base, n) for n in sorted(names)
                          if os.path.splitext(n)[1].lower() in READABLE]
        else:
            files = [p]
        for f in files:
            if os.path.splitext(f)[1].lower() in (".srt", ".vtt"):
                text, span = benchmark.read_srt(f)
            else:
                text, span = open(f, encoding="utf-8-sig", errors="replace").read(), None
            if text.strip():
                yield os.path.basename(f), text, span


def mine(paths, top=200):
    lib = matcher.SignLibrary()
    seen = Counter()            # stem -> times it came up
    forms = defaultdict(Counter)  # stem -> the spellings it appeared as
    cost = Counter()            # stem -> seconds spent spelling it
    files, words, spelled = 0, 0, 0
    for name, text, _span in sources(paths):
        files += 1
        for t in lib.match(text):
            words += 1
            ms, kind = benchmark.token_ms(t)
            if kind == "signed":
                continue
            spelled += 1
            raw = str(t.get("word", ""))
            key = benchmark.group_key(raw)
            seen[key] += 1
            forms[key][raw.lower()] += 1
            cost[key] += ms / 1000.0
    ranked = [{
        "stem": k,
        "written": forms[k].most_common(1)[0][0],
        "times": seen[k],
        "seconds_spelling": round(c, 1),
    } for k, c in cost.most_common(top)]
    return {
        "files": files, "tokens": words, "not_signed": spelled,
        "not_signed_pct": round(100 * spelled / words, 1) if words else 0.0,
        "seconds_spelling_total": round(sum(cost.values()), 1),
        "worklist": ranked,
    }


def main():
    p = argparse.ArgumentParser(description="Rank the missing words by what they cost us.")
    p.add_argument("paths", nargs="*", help="text or subtitle files, or folders of them")
    p.add_argument("--youtube", help="a YouTube video, playlist or channel: reads its Greek subtitles")
    p.add_argument("--lang", default="el", help="subtitle language to ask for (default el)")
    p.add_argument("--keep", help="keep the downloaded subtitles in this folder")
    p.add_argument("--top", type=int, default=200)
    p.add_argument("--out", help="write the worklist to this JSON file")
    a = p.parse_args()

    paths = list(a.paths)
    tmp = None
    if a.youtube:
        dest = a.keep or (tmp := __import__("tempfile").mkdtemp())
        os.makedirs(dest, exist_ok=True)
        paths += benchmark.youtube_subs(a.youtube, dest, a.lang)
    if not paths:
        p.error("give some files or folders, or --youtube")
    try:
        r = mine(paths, a.top)
    finally:
        if tmp:
            __import__("shutil").rmtree(tmp, ignore_errors=True)
    print(f"\nread {r['files']} file(s), {r['tokens']} tokens")
    print(f"{r['not_signed']} of them ({r['not_signed_pct']}%) are not signed")
    print(f"the character spends {r['seconds_spelling_total']}s on them\n")
    print(f"{'rank':>4}  {'times':>5}  {'secs':>6}  word")
    for i, w in enumerate(r["worklist"][:40], 1):
        print(f"{i:>4}  {w['times']:>5}  {w['seconds_spelling']:>6}  {w['written']}")
    if len(r["worklist"]) > 40:
        print(f"      ... {len(r['worklist']) - 40} more")
    got = sum(w["seconds_spelling"] for w in r["worklist"][:100])
    if r["seconds_spelling_total"]:
        print(f"\nrecording the top 100 would remove {got:.0f}s of "
              f"{r['seconds_spelling_total']:.0f}s of spelling "
              f"({100 * got / r['seconds_spelling_total']:.0f}%)")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
        print(f"worklist written to {a.out}")


if __name__ == "__main__":
    main()
