"""Level 1 of the language-model plan: ask the model ONCE, offline, and let a person approve.

Collects the words we fingerspell most often in real text, asks the local model (glossify.py,
same rules) whether one of our signs means the same thing, and writes the answers as a list of
boxes to tick. Ticked lines are then added to library.json as new trigger words of that sign -
after that the matcher finds them by itself, no model needed at run time, nothing to go wrong
in the demo.

    python tools/propose_signs.py                      ask -> proposals.txt
    python tools/propose_signs.py --apply proposals.txt   add the ticked lines to the library

Text read by default: transcripts/*.txt (from collect.bat) and the training sentences of the
GSL pairs. Give --text FILE (any number of times) to use other text.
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
# Windows writes to a file in cp1252 when output is redirected (catchup.bat > file): no Greek. Force UTF-8.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)

import matcher  # noqa: E402
import glossify  # noqa: E402
import benchmark  # noqa: E402

BOX = re.compile(r"^\[\s*([xXχΧ✓v]?)\s*\]\s+(\S+(?: \S+)*?)\s+->\s+(\S+)")


def sentences(paths):
    out = []
    for p in paths:
        with open(p, encoding="utf-8", errors="replace") as f:
            out += [s.strip() for s in re.split(r"[.;!?\n·]+", f.read()) if len(s.split()) >= 2]
    if not paths:
        data = json.load(open(glossify.PAIRS_FILE, encoding="utf-8"))["pairs"]
        out += [p["text"] for p in data if p["split"] == "train"]
    return out


def spelled_words(lib, sents, top):
    """The most frequent fingerspelled words, grouped by dictionary form, each with one example sentence."""
    count, forms, where = collections.Counter(), collections.defaultdict(collections.Counter), {}
    for s in sents:
        toks = lib.match_words(s)
        cand = set(glossify.candidates(s, toks))
        for i, t in enumerate(toks):
            if i in cand:
                k = benchmark.group_key(t["word"])
                count[k] += 1
                forms[k][t["word"]] += 1
                where.setdefault(k, s)
    return [(k, n, [w for w, _ in forms[k].most_common()], where[k]) for k, n in count.most_common(top)]


def propose(lib, items, out):
    glossify.SETTINGS["mode"] = "auto"
    glossify.SETTINGS["timeout"] = 60
    lines, found = [], 0
    for i, (k, n, forms, example) in enumerate(items, 1):
        w = forms[0]
        got = glossify.ask(lib, example, [w])
        if got is None and glossify.STATE["ok"] is False and not glossify.STATE["calls"]:
            sys.exit(f"The language model did not answer ({glossify.STATE['last_error']}).\n"
                     "Start Ollama and pull the model first - see README, section 'Local LLM'.")
        sign = (got or {}).get(0)
        print(f"  {i:3}/{len(items)}  {w:20} -> {sign if sign and sign != glossify.SKIP else '-'}", flush=True)
        if sign and sign != glossify.SKIP:
            found += 1
            lines.append(f"[   ] {' '.join(forms[:6])} -> {sign}    ({n} times)  e.g. «{example[:90]}»")
    with open(out, "w", encoding="utf-8") as f:
        f.write("Put an x in the box ONLY if the sign means EXACTLY the same as the word.\n"
                "Similar is not enough: a wrong sign is worse than spelling. Then run:\n"
                f"    python tools/propose_signs.py --apply {os.path.basename(out)}\n\n")
        f.write("\n".join(lines) + "\n")
    print(f"\n{found} proposals out of {len(items)} words -> {out}")


def apply(lib_path, proposals):
    data = json.load(open(lib_path, encoding="utf-8"))
    by_gloss = {}
    for e in data["signs"]:
        by_gloss.setdefault(e["gloss"], e)
    added = 0
    for line in open(proposals, encoding="utf-8"):
        m = BOX.match(line.strip())
        if not m or not m.group(1):
            continue
        e = by_gloss.get(m.group(3))
        if not e:
            print(f"  skipped, no sign {m.group(3)}: {line.strip()[:60]}")
            continue
        have = {matcher.normalize(w) for w in e["words"]}
        for w in m.group(2).split():
            if matcher.normalize(w) not in have:
                e["words"].append(w)
                have.add(matcher.normalize(w))
                added += 1
    json.dump(data, open(lib_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{added} words added to {lib_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", action="append", default=[])
    ap.add_argument("--top", type=int, default=150)
    ap.add_argument("--out", default="proposals.txt")
    ap.add_argument("--apply")
    a = ap.parse_args()
    lib = matcher.SignLibrary()
    if a.apply:
        return apply(str(lib.path), a.apply)
    paths = a.text or sorted(glob.glob(os.path.join(ROOT, "transcripts", "*.txt")))
    items = spelled_words(lib, sentences(paths), a.top)
    print(f"{len(items)} most frequent fingerspelled words from {len(paths) or 'the GSL training'} "
          f"{'files' if paths else 'sentences'}; asking {glossify.SETTINGS['model']} ...\n")
    propose(lib, items, a.out)


if __name__ == "__main__":
    main()
