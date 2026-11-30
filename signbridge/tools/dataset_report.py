"""What is inside a big sign-video dataset, and how much of it we can actually use - in one small file.

    python tools/dataset_report.py "D:\\dataset"         -> dataset_report.txt (+ .json)

Reads the folder exactly the way the feeder does (same scan, same naming rules), then compares every
label with this library:

    ΛΕΙΠΕΙ    a sign we know but have no recording for  <- the most valuable videos in the dataset
    ΕΧΟΥΜΕ    a sign we already perform (a dataset take could still be better)
    ΝΕΟ       a word we have no sign for at all

The report is a few kilobytes: send THAT, never the dataset itself.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))

import feeder  # noqa: E402
import matcher  # noqa: E402

NAMES = {0: "ΛΕΙΠΕΙ", 1: "ΕΧΟΥΜΕ", 2: "ΝΕΟ"}


def report(path, mode="auto", top=400):
    lib = matcher.SignLibrary()
    feeder.setup(matcher.POSES_DIR, lib)
    scan = feeder.scan(path, mode=mode)
    by_label = {}
    for v in scan["videos"]:
        by_label.setdefault(v["label"], {"n": 0, "rank": v.get("rank", 2), "signers": set()})
        by_label[v["label"]]["n"] += 1
        if v.get("signer"):
            by_label[v["label"]]["signers"].add(v["signer"])
    groups = {0: [], 1: [], 2: []}
    for lab, d in by_label.items():
        groups[d["rank"]].append((lab, d["n"], len(d["signers"])))
    for g in groups.values():
        g.sort(key=lambda x: (-x[1], x[0]))
    # Which of OUR unrecorded signs this dataset can fill: a label counts through any of that sign's
    # words, its gloss or its id (the same way the feeder decides which sign a take belongs to).
    missing_here, by_name = [], {}
    for e in lib.entries.values():
        if e.get("pose") or e.get("clip"):
            continue
        missing_here.append(e["gloss"])
        for w in list(e.get("words") or []) + [e.get("gloss", ""), e.get("id", "")]:
            if w:
                by_name.setdefault(matcher.normalize(str(w).replace("_", " ")), e["gloss"])
    missing_here = sorted(set(missing_here))
    covered = sorted({by_name[k] for lab, _, _ in groups[0]
                      for k in [matcher.normalize(str(lab).replace("_", " "))] if k in by_name})
    L = [f"ΑΝΑΦΟΡΑ DATASET: {scan['root']}", "",
         f"  βίντεο            {len(scan['videos'])}",
         f"  λέξεις (labels)   {scan['labels']}",
         f"  σημαίνοντες       {scan['signers']}",
         f"  βίντεο ανά λέξη   έως {scan['per_label_max']}",
         f"  ήδη περασμένα     {scan['already_done']}",
         "",
         f"  ΛΕΙΠΕΙ  {len(groups[0])} λέξεις = νοήματα που ξέρουμε αλλά ΔΕΝ έχουμε κίνηση  <- πρώτη προτεραιότητα",
         f"  ΕΧΟΥΜΕ  {len(groups[1])} λέξεις = τα έχουμε ήδη (ίσως καλύτερη λήψη)",
         f"  ΝΕΟ     {len(groups[2])} λέξεις = δεν έχουμε καθόλου νόημα",
         ""]
    if scan.get("lemma"):
        L.append(f"  πίνακας ονομάτων: {scan['lemma']}")
    if scan.get("unmapped_folders"):
        L.append(f"  ⚠ {scan['unmapped_folders']} φάκελοι με νούμερο χωρίς όνομα (π.χ. {', '.join(scan['unmapped_examples'][:5])})")
    if scan.get("other_files"):
        L.append(f"  άλλα αρχεία: {scan['other_files']}")
    for rank in (0, 1, 2):
        g = groups[rank]
        L += ["", f"=== {NAMES[rank]} ({len(g)}) ===" + ("  [δείχνω τα πρώτα %d]" % top if len(g) > top else "")]
        L += ["  " + ", ".join(f"{lab}({n})" for lab, n, _ in g[:top])]
    L += ["", f"=== ΝΟΗΜΑΤΑ ΜΑΣ ΧΩΡΙΣ ΚΙΝΗΣΗ: {len(missing_here)} συνολικά, {len(covered)} υπάρχουν σε αυτό το dataset ===",
          "  καλύπτονται: " + (", ".join(covered) or "-"),
          "  ΔΕΝ καλύπτονται: " + (", ".join(g for g in missing_here if g not in covered)[:4000] or "-")]
    return "\n".join(L) + "\n", {"root": scan["root"], "videos": len(scan["videos"]), "labels": scan["labels"],
                                 "signers": scan["signers"], "groups": {NAMES[k]: v for k, v in groups.items()},
                                 "covered": covered}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--mode", default="auto", choices=["auto", "folder", "file"])
    ap.add_argument("--top", type=int, default=400)
    ap.add_argument("--out", default="dataset_report.txt")
    a = ap.parse_args()
    text, data = report(a.path.strip('"'), a.mode, a.top)
    open(a.out, "w", encoding="utf-8").write(text)
    with open(os.path.splitext(a.out)[0] + ".json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=0)
    print(text)
    print(f"-> {a.out}  (στείλε ΑΥΤΟ το αρχείο, όχι το dataset)")


if __name__ == "__main__":
    main()
