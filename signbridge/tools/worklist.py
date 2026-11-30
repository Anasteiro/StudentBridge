"""Which signs to add next, and where each one can come from.

Reads what the character really had to translate - the live recordings in transcripts/live_*.srt
(and any transcripts/*.txt) - and ranks every word it could NOT sign by the signing time it cost
(fingerspelling is slow, so a long frequent word costs most). For each one it says where the sign
can come from, best first:

    LIBRARY    we already have the sign, only its recording is missing
    DICTA?     a Dicta-Sign sign whose name starts the same way: watch the video to confirm
    DICTA      the Dicta-Sign GSL lexicon has it: a video of a Deaf signer (link printed) - the
               feeder can turn it into motion, or copy it from the video yourself
    GSL        the GSL Dataset vocabulary has it (videos in the NTUA/CERTH dataset)
    -          nowhere we know: record it yourself, copying an official dictionary video

    python tools/worklist.py                  -> worklist_signs.txt
    python tools/worklist.py --top 60 --srt FILE
"""
import argparse
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)

import matcher  # noqa: E402
import lemma  # noqa: E402
import benchmark  # noqa: E402
import catchup  # noqa: E402

META = os.path.join(ROOT, "server", "signs", "meta", "dictasign_gsl.json")
PAIRS = os.path.join(ROOT, "server", "data", "gsl_pairs.json")


def texts(srts, txts):
    out = []
    for f in srts:
        out += [c[2] for c in catchup.from_srt(f)]
    for f in txts:
        out += [s for s in re.split(r"[.;!?\n]+", open(f, encoding="utf-8", errors="replace").read()) if s.strip()]
    return out


def gloss_key(g):
    return matcher.normalize(re.sub(r"\(.*?\)|\d+$", "", g).replace("_", " ").strip())


def sources():
    dicta, gsl = {}, set()
    try:
        for cid, c in json.load(open(META, encoding="utf-8")).items():
            dicta.setdefault(gloss_key(c["gloss"]), (c["gloss"], c.get("video", "")))
    except (OSError, ValueError):
        pass
    try:
        for p in json.load(open(PAIRS, encoding="utf-8"))["pairs"]:
            gsl |= {gloss_key(g) for g in p["gloss"].split()}
    except (OSError, ValueError):
        pass
    return dicta, gsl


def rank(lib, sentences):
    cost, forms, example = collections.Counter(), collections.defaultdict(collections.Counter), {}
    unrecorded = {}
    for s in sentences:
        names = {w.lower() for i, w in enumerate(re.findall(r"\w+", s)) if i and w[:1].isupper()}
        for t in lib.match(s):
            w = t.get("word", "")
            if not w or " " in w or not re.fullmatch(r"[α-ωάέήίόύώϊϋΐΰς]+", w.lower()) or w.lower() in names:
                continue                       # numbers, English, names: captioned or spelled, never signed
            ms, how = benchmark.token_ms(t)
            if how == "signed":
                continue
            k = benchmark.group_key(w)
            cost[k] += ms
            forms[k][w.lower()] += 1
            example.setdefault(k, s.strip())
            if t["type"] == "sign":
                unrecorded[k] = t["gloss"]
    return cost, forms, example, unrecorded


def where(k, forms, unrecorded, dicta, gsl):
    if k in unrecorded:
        return "LIBRARY", unrecorded[k], ""
    keys = [k] + [matcher.normalize(x) for f in forms for x in lemma.lemmas(f)] + list(forms)
    for key in keys:
        if key in dicta:
            return "DICTA", *dicta[key]
    for key in keys:
        if key in gsl:
            return "GSL", key.upper(), ""
    # A looser match, for a person to confirm on the video: the first 6+ letters agree
    # (προγραμματισμός ~ ΠΡΟΓΡΑΜΜΑ). Never used by the matcher - only a lead for the worklist.
    for g, hit in dicta.items():
        if len(k) >= 6 and len(g) >= 6 and g[:6] == k[:6]:
            return "DICTA?", *hit
    return "-", "", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--srt", action="append", default=[])
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--out", default="worklist_signs.txt")
    a = ap.parse_args()
    srts = a.srt or sorted(glob.glob(os.path.join(ROOT, "transcripts", "live_*.srt")))
    txts = [] if a.srt else sorted(glob.glob(os.path.join(ROOT, "transcripts", "*.txt")))
    if not srts and not txts:
        sys.exit("Nothing to read: translate a lecture live first (transcripts/live_*.srt).")
    lib = matcher.SignLibrary()
    dicta, gsl = sources()
    cost, forms, example, unrecorded = rank(lib, texts(srts, txts))
    total = sum(cost.values()) or 1
    lines = [f"Signs to add, by the signing time they would save ({len(srts)} recordings, {len(txts)} texts).",
             "LIBRARY = only the recording is missing   DICTA = Dicta-Sign has a video (DICTA? = check the video)   GSL = GSL Dataset has it",
             "-       = record it yourself, copying an official dictionary video\n"]
    run = 0.0
    tally = collections.Counter()
    for n, (k, ms) in enumerate(cost.most_common(a.top), 1):
        run += ms
        src, gloss, video = where(k, forms[k], unrecorded, dicta, gsl)
        tally[src] += 1
        top_forms = ", ".join(w for w, _ in forms[k].most_common(4))
        lines.append(f"{n:3}. {top_forms:40} {ms / 1000:6.1f} s  {src:8} {gloss}")
        if video:
            lines.append(f"       video: {video}")
        lines.append(f"       e.g. «{example[k][:100]}»")
    lines.append(f"\nThese {min(a.top, len(cost))} words are {100 * run / total:.0f}% of all time spent spelling. "
                 f"Sources: {dict(tally)}")
    open(a.out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\n-> {a.out}")


if __name__ == "__main__":
    main()
