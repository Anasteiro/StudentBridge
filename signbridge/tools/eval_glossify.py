"""How well do we turn Greek sentences into the signs a Deaf signer would use?

Scored against the sentence <-> gloss pairs of the GSL Dataset (server/data/gsl_pairs.json,
built by tools/gsl_pairs.py). Two systems are compared on the same sentences:

    matcher   the word matcher alone (what runs today)
    llm       matcher + local language model (server/glossify.py), if Ollama answers

For every sentence the reference glosses are compared with the signs we would perform:

    ceiling     reference glosses that exist in OUR library at all - no system can do better
    found       reference glosses we performed  (as a share of the ceiling)
    wrong       signs we performed that are NOT in the reference - the number that must stay ~0
    spelled     share of signing time spent fingerspelling
    time        signing time against the time it takes to say the sentence

    python tools/eval_glossify.py                 dev split, both systems
    python tools/eval_glossify.py --split test    the reported number: run it ONCE, at the end
    python tools/eval_glossify.py --only matcher  without the model

Every sentence where the two systems differ is written to glossify_review.txt with an empty box
for a person to mark which one is right - the numbers alone cannot judge a synonym.
"""
import argparse
import collections
import json
import os
import re
import sys
import time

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

PAIRS = os.path.join(ROOT, "server", "data", "gsl_pairs.json")


def base(g):
    """ΕΓΩ(1) / ΓΙΑΤΡΟΣ(2) / ΕΓΩ(10 -> ΕΓΩ / ΓΙΑΤΡΟΣ: the number only tells variants of one sign apart."""
    return re.sub(r"\(\d*\)?$", "", g.strip()).replace("_", " ").upper()


# Our library and the dataset name some of the same signs differently. Only differences of FORM of one
# word are listed (verb ending, gender, number, a digit for its numeral) - never two different words
# that happen to mean something close, which would hide exactly the mistakes this tool is for.
SAME_SIGN = {
    "ΒΟΗΘΑΩ": "ΒΟΗΘΩ", "ΚΑΛΟΣ": "ΚΑΛΟ", "ΜΕΡΑ": "ΗΜΕΡΑ", "ΕΒΔΟΜΑΔΑ": "ΕΒΔΟΜΑΔΕΣ",
    "ΣΥΝΕΧΙΖΩ": "ΣΥΝΕΧΕΙΑ", "ΕΝΑ": "1", "ΔΥΟ": "2", "ΤΡΙΑ": "3", "ΠΕΝΤΕ": "5", "ΔΕΚΑ": "10",
}
# A directional verb is one sign moved between two people (ΕΓΩ_ΔΙΝΩ_ΕΣΕΝΑ is ΔΙΝΩ from me to you).
PRONOUNS = {"ΕΓΩ", "ΕΣΥ", "ΕΜΕΝΑ", "ΕΣΕΝΑ", "ΑΥΤΗ", "ΑΥΤΟΣ", "ΑΥΤΟΝ", "ΜΕΝΑ", "ΣΕ"}


def ref_key(g):
    """A reference gloss as the sign it is: ΕΓΩ_ΔΙΝΩ_ΕΣΕΝΑ -> ΔΙΝΩ, ΚΛΕΒΩ(2) ΕΜΕΝΑ -> ΚΛΕΒΩ."""
    parts = [re.sub(r"\(\d*\)?$", "", x) for x in base(g).split()]
    core = [x for x in parts if x not in PRONOUNS]
    return core[0] if len(core) == 1 and len(parts) > 1 else " ".join(parts)


def our_key(g):
    b = base(g)
    return SAME_SIGN.get(b, b)


def performed(tokens):
    return [our_key(t["gloss"]) for t in tokens if t["type"] == "sign"]


def score(lib, pairs, mode):
    glossify.SETTINGS["mode"] = mode
    ours = {our_key(e["gloss"]) for e in lib.entries.values()}
    tot = collections.Counter()
    rows = []
    t0 = time.monotonic()
    for p in pairs:
        ref = [ref_key(g) for g in re.findall(r"\S+(?: (?:ΕΜΕΝΑ|ΕΣΕΝΑ))?", p["gloss"])]
        toks = lib.match(p["text"])
        got = performed(toks)
        reach = collections.Counter(g for g in ref if g in ours)
        hit = collections.Counter(got) & reach
        wrong = collections.Counter(got) - collections.Counter(ref)
        by_llm = collections.Counter(our_key(t["gloss"]) for t in toks if t.get("via") == "llm")
        ms = collections.Counter()
        for t in toks:
            v, how = benchmark.token_ms(t)
            ms[how] += v
        tot["ref"] += len(ref)
        tot["reach"] += sum(reach.values())
        tot["found"] += sum(hit.values())
        tot["signs"] += len(got)
        tot["wrong"] += sum(wrong.values())
        tot["ms"] += sum(ms.values())
        tot["spell_ms"] += ms["spelled"]
        tot["speech_ms"] += len(re.findall(r"\w+", p["text"])) * 60000 / benchmark.WPM
        tot["llm"] += sum(by_llm.values())
        tot["llm_extra"] += sum((by_llm & wrong).values())
        rows.append((p, got, sorted(wrong.elements())))
    tot["secs"] = time.monotonic() - t0
    return tot, rows


def report(name, t, n):
    pct = lambda a, b: f"{100 * a / b:5.1f}%" if b else "  -  "
    print(f"\n== {name} ({n} sentences) ==")
    print(f"  ceiling   {t['reach']}/{t['ref']} reference glosses exist in our library ({pct(t['reach'], t['ref'])})")
    print(f"  found     {t['found']}/{t['reach']} of those performed ({pct(t['found'], t['reach'])})")
    print(f"  extra     {t['wrong']} of {t['signs']} signs performed are not in the reference ({pct(t['wrong'], t['signs'])})"
          " - extra is not always wrong (the signer may have left it out), see the review file")
    print(f"  spelled   {pct(t['spell_ms'], t['ms'])} of signing time")
    print(f"  time      {t['ms'] / max(1, t['speech_ms']):.2f}x the time it takes to say it")
    if t["llm"]:
        print(f"  model     {t['llm']} signs found by the language model, {t['llm_extra']} of them not in the reference;"
              f" {t['secs']:.0f} s in total")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["train", "dev", "test", "all"])
    ap.add_argument("--only", choices=["matcher", "llm"])
    ap.add_argument("--review", default="glossify_review.txt")
    a = ap.parse_args()
    data = json.load(open(PAIRS, encoding="utf-8"))["pairs"]
    pairs = [p for p in data if a.split == "all" or p["split"] == a.split]
    if a.split == "test":
        print("TEST split: this is the number to report. Do not tune anything on it afterwards.")
    lib = matcher.SignLibrary()
    res = {}
    if a.only != "llm":
        res["matcher"] = score(lib, pairs, "off")
        report("matcher alone", res["matcher"][0], len(pairs))
    if a.only != "matcher":
        glossify.STATE["down_until"] = 0.0
        glossify.SETTINGS["timeout"] = max(glossify.SETTINGS["timeout"], 30.0)  # measuring quality, not speed
        res["llm"] = score(lib, pairs, "auto")
        if glossify.STATE["ok"] is False and not glossify.STATE["calls"]:
            print(f"\nThe language model did not answer ({glossify.STATE['last_error']}).")
            print("Start Ollama and pull the model first - see README, section 'Local LLM'.")
            return
        report("matcher + language model", res["llm"][0], len(pairs))
        print(f"  answers   {glossify.STATE['calls']} from the model, {glossify.STATE['fallbacks']} fell back to the matcher")
        for why, n in sorted(glossify.STATE["errors"].items(), key=lambda x: -x[1]):
            print(f"            {n:4}  {why}")
    if len(res) == 2:
        diff = [(p, g0, w0, g1, w1) for (p, g0, w0), (_, g1, w1) in zip(res["matcher"][1], res["llm"][1]) if g0 != g1]
        with open(a.review, "w", encoding="utf-8") as f:
            f.write("Mark the better line with x. Reference = what a Deaf signer actually signed.\n\n")
            for p, g0, w0, g1, w1 in diff:
                f.write(f"{p['text']}\n   reference: {p['gloss']}\n"
                        f"   [   ] matcher: {' '.join(g0) or '(spelled)'}\n"
                        f"   [   ] model:   {' '.join(g1) or '(spelled)'}"
                        f"{'   <- not in reference: ' + ', '.join(w1) if w1 else ''}\n\n")
        print(f"\n{len(diff)} sentences differ -> {a.review}")


if __name__ == "__main__":
    main()
