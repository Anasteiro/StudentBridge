"""Phase 5 technical evaluation: SignBridge's Greek -> sign output against the GSL Dataset's reference glosses.

    python tools/eval/phase5/gloss_eval.py --split dev [--library server/signs/library.json] [--out file.json]

Measures what CAN be measured automatically. It is NOT a measure of GSL translation quality: the references
are one dataset (public-service dialogues, few signers), and only a Deaf signer can judge understandability.
  precision / recall   our signs vs the reference gloss bag (sense indices like ΕΓΩ(1) ignored)
  coverage             reference glosses that exist in our library at all
  spelled              share of our tokens that are fingerspelled
  wh_final             in reference questions with a wh-sign, how often our LAST sign is the wh-sign
  order                of the glosses we got right, the share in the reference's relative order
                       (longest common subsequence / matched glosses); 1.0 = same order
  neg_post             in reference sentences with ΟΧΙ after the verb... too few in the corpus (5): not reported
Rules can be switched: GSL_RULES=off (Greek order) or GSL_RULES=wh_final,neg_post (see server/gslplan.py).
Tune on dev. Read test ONCE, at the end of Phase 5.
"""
import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "server"))
WH = {"ΠΟΥ", "ΠΩΣ", "ΤΙ", "ΠΟΤΕ", "ΓΙΑΤΙ", "ΠΟΙΟΣ", "ΠΟΣΟ", "ΠΟΣΑ", "ΠΟΙΟ", "ΠΟΙΑ"}


def norm(g):
    return re.sub(r"\(.*?\)", "", g).replace("_", " ").strip()


def lcs(a, b):
    m = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            m[i + 1][j + 1] = m[i][j] + 1 if x == y else max(m[i][j + 1], m[i + 1][j])
    return m[-1][-1]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev", choices=["train", "dev", "test"])
    ap.add_argument("--library", default=str(ROOT / "server" / "signs" / "library.json"))
    ap.add_argument("--llm", action="store_true", help="let the local language model take part (default off: reproducible)")
    ap.add_argument("--out")
    a = ap.parse_args()
    if not a.llm:
        os.environ["LLM"] = "off"
    import matcher
    lib = matcher.SignLibrary(Path(a.library))
    pairs = [p for p in json.loads((ROOT / "server/data/gsl_pairs.json").read_text(encoding="utf-8"))["pairs"]
             if p["split"] == a.split]
    known = {norm(e["gloss"]) for e in lib.entries.values()}
    tp = n_out = n_ref = in_lib = spelled = tokens = wh_n = wh_final = 0
    ord_hit = ord_n = 0
    rows = []
    for p in pairs:
        ref = [norm(g) for g in p["gloss"].split()]
        toks = lib.match(p["text"])
        out = [norm(t["gloss"]) for t in toks if t.get("type") == "sign"]
        tokens += len(toks)
        spelled += sum(t.get("type") == "spell" for t in toks)
        c = collections.Counter(out) & collections.Counter(ref)
        if sum(c.values()) >= 2:
            common = set(c)
            a_, b_ = [g for g in out if g in common], [g for g in ref if g in common]
            ord_hit += lcs(a_, b_); ord_n += min(len(a_), len(b_))
        tp += sum(c.values()); n_out += len(out); n_ref += len(ref); in_lib += sum(r in known for r in ref)
        if any(r in WH for r in ref):
            wh_n += 1
            wh_final += bool(out) and out[-1] in WH
        rows.append({"text": p["text"], "ref": p["gloss"], "out": " ".join(out)})
    res = {"split": a.split, "sentences": len(pairs), "library_signs": len(lib.entries), "llm": a.llm,
           "precision": round(tp / max(n_out, 1), 3), "recall": round(tp / max(n_ref, 1), 3),
           "coverage": round(in_lib / max(n_ref, 1), 3), "spelled": round(spelled / max(tokens, 1), 3),
           "wh_questions": wh_n, "wh_final": wh_final, "order": round(ord_hit / max(ord_n, 1), 3),
           "rules": ",".join(sorted(__import__("gslplan").enabled_rules())) or "off"}
    print(json.dumps(res, ensure_ascii=False))
    if a.out:
        Path(a.out).write_text(json.dumps({"summary": res, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
