"""Builds server/data/gsl_pairs.json: Greek sentence <-> GSL gloss sequence pairs, split for evaluation.

Source: the GSL Dataset (Adaloglou et al., NTUA/CERTH; Zenodo record 3941811, CC BY 4.0), file
annotations.csv from its supplementary.zip - one line per video:  <video>|<greek text>|<glosses>.
The same file is mirrored in github.com/iliasprc/slrzoo (files/GSL_continuous/annotations.csv).

    python tools/gsl_pairs.py path/to/annotations.csv

The ten thousand videos repeat about four hundred distinct pairs, so they are de-duplicated. The
split keeps every sentence and every gloss sequence inside ONE part (train, dev or test): a test
sentence the prompt has already seen as an example would measure memory, not understanding.

  train  examples the language model is shown (few-shot)
  dev    what prompts and thresholds are tuned on
  test   read once, at the end, for the number that is reported
"""
import collections
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "server", "data", "gsl_pairs.json")


def read(path):
    pairs = collections.Counter()
    domain = {}
    for line in open(path, encoding="utf-8-sig"):
        parts = line.rstrip("\n").split("|")
        if len(parts) < 3 or not parts[1].strip() or not parts[2].strip():
            continue
        text, gloss = " ".join(parts[1].split()), " ".join(parts[2].split())
        pairs[(text, gloss)] += 1
        domain.setdefault((text, gloss), parts[0].split("_")[0].rstrip("0123456789"))
    return pairs, domain


def split(pairs):
    """Union-find over sentences and gloss sequences, then a stable hash per group: 70/15/15."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for text, gloss in pairs:
        a, b = find(("t", text)), find(("g", gloss))
        if a != b:
            parent[a] = b
    out = {}
    for text, gloss in pairs:
        root = find(("g", gloss))
        h = int(hashlib.sha1(repr(root).encode("utf-8")).hexdigest(), 16) % 100
        out[(text, gloss)] = "train" if h < 70 else "dev" if h < 85 else "test"
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    pairs, domain = read(sys.argv[1])
    parts = split(pairs)
    items = [{"text": t, "gloss": g, "split": parts[(t, g)], "domain": domain[(t, g)], "videos": n}
             for (t, g), n in sorted(pairs.items())]
    data = {
        "_source": "GSL Dataset, Adaloglou et al. (NTUA / CERTH), Zenodo 3941811, CC BY 4.0 - annotations.csv",
        "_note": "split keeps each sentence and each gloss sequence in one part; read 'test' once.",
        "pairs": items,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)
    c = collections.Counter(p["split"] for p in items)
    print(f"{len(items)} pairs -> {OUT}  ({dict(c)})")


if __name__ == "__main__":
    main()
