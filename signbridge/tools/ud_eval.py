"""Score the matcher against human-annotated Greek lemmas - no one's judgement, including mine.

Data: the two Greek Universal Dependencies treebanks (GDT, GUD; ILSP/Athena and others), not shipped
here. Get them once with:
    git clone --depth 1 https://github.com/UniversalDependencies/UD_Greek-GDT
    git clone --depth 1 https://github.com/UniversalDependencies/UD_Greek-GUD
then:
    python tools/ud_eval.py UD_Greek-GDT/el_gdt-ud-test.conllu UD_Greek-GUD/el_gud-ud-test.conllu

A sign counts as CORRECT for a word when the sign lists a word with the same annotated lemma. "Missed"
means a fitting sign existed and the word was spelled instead. Tune only on the train/dev files and
read the test files last: a number measured on the data you tuned on proves nothing.
"""
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "server"))
import matcher  # noqa: E402

N = matcher.normalize


def read(paths):
    toks = []
    for p in paths:
        for line in open(p, encoding="utf-8"):
            if not line.strip() or line.startswith("#"):
                continue
            c = line.rstrip("\n").split("\t")
            if len(c) < 4 or "-" in c[0] or "." in c[0] or c[3] in ("PUNCT", "NUM", "SYM", "X"):
                continue
            toks.append((c[1], c[2]))
    return toks


def score(toks, resolve, lib):
    form_lemma = defaultdict(Counter)
    for f, l in toks:
        form_lemma[N(f)][N(l)] += 1
    gold_of = {f: c.most_common(1)[0][0] for f, c in form_lemma.items()}
    signs_for = defaultdict(set)
    for e in lib.entries.values():
        for w in e.get("words", []):
            p = w.replace("_", " ").split()
            if len(p) == 1:
                for key in (N(p[0]), gold_of.get(N(p[0]), N(p[0]))):
                    signs_for[key].add(e["id"])
    st, wrong = Counter(), Counter()
    for f, l in toks:
        w = N(f)
        if not w or w in matcher.STOP_NORM:
            continue
        gold = signs_for.get(N(l), set()) | signs_for.get(w, set())
        e = resolve(f)
        if e and e["id"] in gold:
            st["correct"] += 1
        elif e:
            st["wrong"] += 1
            wrong[(f.lower(), e["gloss"])] += 1
        elif gold:
            st["missed"] += 1
    return st, wrong


def main():
    lib = matcher.SignLibrary()
    toks = read(sys.argv[1:])

    def current(f):
        o = lib.match_words(f)
        return o[0] if o and o[0].get("type") == "sign" else None

    def before_phase2(f):
        w = N(f)
        return lib.words.get(w) or lib.stems.get(matcher.stem(w, 3))

    print(f"{len(toks)} annotated words")
    for name, r in (("before Phase 2", before_phase2), ("current", current)):
        st, wrong = score(toks, r, lib)
        t = max(st["correct"] + st["wrong"], 1)
        print(f"  {name:<15} correct {st['correct']:6d}  wrong {st['wrong']:5d} ({100*st['wrong']/t:.1f}%)  missed {st['missed']:5d}")
    print("  most frequent remaining wrong:", ", ".join(f"{a}->{b} x{n}" for (a, b), n in wrong.most_common(8)))


if __name__ == "__main__":
    main()
