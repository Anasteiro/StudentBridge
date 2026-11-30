"""Where the old matcher and the new one DISAGREE - the only words a human needs to judge.

Why this exists: the first measurement of the new matcher was made on the same lecture that was used
to find its faults, so it proves nothing about any other text. This tool lists only the words where
the old rule (strip a suffix, floor 3) and the current matcher give different answers, so a Greek
speaker can read them in minutes and decide who was right. Run it on text NOT used to tune anything.

    python tools/compare_matchers.py --youtube LINK        (downloads, transcribes with Whisper)
    python tools/compare_matchers.py --srt subs.srt
    python tools/compare_matchers.py --file text.txt
"""
import argparse
import os
import re
import sys
import tempfile
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import lemma  # noqa: E402
import matcher  # noqa: E402
import benchmark  # noqa: E402

N = matcher.normalize


def old_sign(lib, raw):
    """The rule as it was before Phase 2: exact word, else the suffix guess with a floor of 3."""
    w = N(raw)
    return lib.words.get(w) or lib.stems.get(matcher.stem(w, 3))


def new_sign(lib, raw):
    out = lib.match_words(raw)
    return out[0] if out and out[0].get("type") == "sign" else None


def compare(lib, text):
    """Rows of (times, word, old gloss or None, new gloss or None), only where they differ."""
    seen = Counter()
    for raw in re.findall(r"[^\W\d_]+", text, re.UNICODE):
        w = N(raw)
        if w and w not in matcher.STOP_NORM:
            seen[raw.lower()] += 1
    rows, total_signed_old, total_signed_new = [], 0, 0
    for raw, n in seen.items():
        o, nw = old_sign(lib, raw), new_sign(lib, raw)
        og = o["gloss"] if o else None
        ng = nw.get("gloss") if nw else None
        total_signed_old += n if og else 0
        total_signed_new += n if ng else 0
        if og != ng:
            rows.append((n, raw, og, ng))
    rows.sort(key=lambda r: -r[0])
    return rows, total_signed_old, total_signed_new


def kind(og, ng):
    if og and not ng:
        return "LOST   old signed it, new spells it"
    if ng and not og:
        return "GAINED new signs it, old spelled it"
    return "CHANGED different sign"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--youtube")
    p.add_argument("--srt")
    p.add_argument("--file")
    p.add_argument("--out", default="disagreements.txt")
    a = p.parse_args()
    if a.youtube:
        with tempfile.TemporaryDirectory() as tmp:
            path, title = benchmark.youtube_audio(a.youtube, tmp)
            text, _ = benchmark.read_audio(path)
    elif a.srt:
        text, _ = benchmark.read_srt(a.srt)
        title = os.path.basename(a.srt)
    elif a.file:
        text, title = open(a.file, encoding="utf-8-sig", errors="replace").read(), os.path.basename(a.file)
    else:
        p.error("give --youtube, --srt or --file")

    rows, so, sn = compare(matcher.SignLibrary(), text)
    lines = [f"Old vs new matcher on: {title}", "",
             f"signs performed:  old {so}   new {sn}",
             f"words where they disagree: {len(rows)} ({sum(r[0] for r in rows)} occurrences)", "",
             "For each line write  OLD  or  NEW  - whichever gave the right sign (or  -  if neither).", ""]
    for n, raw, og, ng in rows:
        lines.append(f"[   ]  {n:3d}x  {raw:<16} old: {og or '(spell)':<16} new: {ng or '(spell)':<16} {kind(og, ng)}")
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    print("\n".join(lines[:4]))
    print()
    for l in lines[6:36]:
        print(l)
    if len(rows) > 30:
        print(f"  ... and {len(rows) - 30} more in {a.out}")
    print(f"\n  full list written to {a.out}")


if __name__ == "__main__":
    main()
