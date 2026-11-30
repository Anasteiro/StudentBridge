"""SA8 / R2-4: Greek -> GSL grammar test set evaluator.

Scores SignBridge's output on `grammar_set.json` (~150 sentences across 8 ΕΝΓ grammar phenomena):
  - gloss order agreement: Kendall's tau on matched glosses ([-1, +1] and normalized [0, 1])
  - sign accuracy: bag-of-glosses precision, recall, F1 (ignoring sense indices like ΕΓΩ(1))
  - NMM accuracy: eyebrow (`raised`/`neutral`) and head (`shake`/`forward`/`nod`/`none`) match vs expected

Honesty rule (principle 3, docs/PRINCIPLES.md):
  - Corpus sentences pulled from `server/data/gsl_pairs.json` (train/dev only; NEVER test split) carry
    `gloss_source: "gsl_dataset_pairs"`, while their NMM labels remain `[RULE] unreviewed`.
  - Authored sentences carry `gloss_source: "[RULE] unreviewed"` and `nmm_source: "[RULE] unreviewed"`
    until reviewed by a Deaf ΕΝΓ signer.

Usage (from signbridge/):
  python tools/eval/grammar_eval.py [--set tools/eval/grammar_set.json] [--rules off] [--out report.json]
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import re
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "server"
if str(SERVER) not in sys.path:
    sys.path.insert(0, str(SERVER))

DEFAULT_SET = HERE / "grammar_set.json"
REQUIRED_CATEGORIES = (
    "topic_comment",
    "question_polar",
    "question_content",
    "negation",
    "numbers_dates_time",
    "plurals_repetition",
    "classifiers_locations",
    "conditionals_time_first",
)


def norm_gloss(g: str) -> str:
    return re.sub(r"\(.*?\)", "", (g or "")).replace("_", " ").strip().upper()


def kendall_tau(pred: list[str], ref: list[str]) -> float | None:
    """Kendall's tau rank correlation over the common matched glosses in `pred` and `ref`.

    Returns None if fewer than 2 distinct matched glosses exist in common.
    +1.0 = identical relative order; -1.0 = exact reverse order.
    """
    # Map each matched gloss (handling duplicates sequentially) to its position in ref and pred
    ref_pos: dict[str, list[int]] = collections.defaultdict(list)
    for i, g in enumerate(ref):
        ref_pos[g].append(i)
    pred_pos: dict[str, list[int]] = collections.defaultdict(list)
    for j, g in enumerate(pred):
        pred_pos[g].append(j)

    pairs: list[tuple[int, int]] = []
    for g, r_idxs in ref_pos.items():
        p_idxs = pred_pos.get(g)
        if not p_idxs:
            continue
        for ri, pi in zip(r_idxs, p_idxs):
            pairs.append((ri, pi))

    n = len(pairs)
    if n < 2:
        return None
    pairs.sort(key=lambda x: x[0])
    conc = disc = 0
    for i in range(n):
        for j in range(i + 1, n):
            if pairs[i][1] < pairs[j][1]:
                conc += 1
            elif pairs[i][1] > pairs[j][1]:
                disc += 1
    denom = conc + disc
    if denom == 0:
        return None
    return (conc - disc) / denom


def extract_nmm_summary(tokens: list[dict]) -> dict:
    """Summarize non-manual markers across a sentence's emitted tokens."""
    brows = [float((t.get("nm") or {}).get("brow") or 0.0) for t in tokens]
    heads = [(t.get("nm") or {}).get("head") for t in tokens if (t.get("nm") or {}).get("head")]
    max_brow = max(brows, default=0.0)
    brow_label = "raised" if max_brow >= 0.2 else "neutral"
    head_label = "none"
    if "shake" in heads:
        head_label = "shake"
    elif "forward" in heads:
        head_label = "forward"
    elif "nod" in heads:
        head_label = "nod"
    elif heads:
        head_label = str(heads[0])
    return {
        "brow": brow_label,
        "head": head_label,
        "max_brow": round(max_brow, 3),
        "heads": sorted(set(heads)),
    }


def score_nmm(pred_nmm: dict, expected_nmm: dict) -> dict:
    """Compare predicted NMM summary against expected `{brow, head}`."""
    exp_b = expected_nmm.get("brow", "neutral")
    exp_h = expected_nmm.get("head", "none")
    brow_ok = (exp_b == "any") or (pred_nmm.get("brow") == exp_b)
    head_ok = (exp_h == "any") or (pred_nmm.get("head") == exp_h)
    return {
        "brow_ok": brow_ok,
        "head_ok": head_ok,
        "nmm_ok": bool(brow_ok and head_ok),
    }


def evaluate_sentence(lib, item: dict) -> dict:
    """Evaluate one grammar test item with `lib` and return gloss/order/NMM metrics."""
    text = item["text"]
    ref = [norm_gloss(g) for g in item["expected_gloss"] if norm_gloss(g)]
    toks = lib.match(text)
    pred_signs = [norm_gloss(t.get("gloss", "")) for t in toks if t.get("type") == "sign" and t.get("gloss")]

    c_common = collections.Counter(pred_signs) & collections.Counter(ref)
    tp = sum(c_common.values())
    prec = tp / len(pred_signs) if pred_signs else (1.0 if not ref else 0.0)
    rec = tp / len(ref) if ref else (1.0 if not pred_signs else 0.0)
    f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0

    tau = kendall_tau(pred_signs, ref)
    pred_nmm = extract_nmm_summary(toks)
    nmm_res = score_nmm(pred_nmm, item.get("expected_nmm") or {})

    return {
        "id": item["id"],
        "category": item["category"],
        "text": text,
        "ref": ref,
        "pred": pred_signs,
        "tp": tp,
        "n_pred": len(pred_signs),
        "n_ref": len(ref),
        "precision": round(prec, 4),
        "recall": round(rec, 4),
        "f1": round(f1, 4),
        "kendall_tau": round(tau, 4) if tau is not None else None,
        "pred_nmm": pred_nmm,
        "expected_nmm": item.get("expected_nmm") or {},
        **nmm_res,
        "gloss_source": item.get("gloss_source", "[RULE] unreviewed"),
        "nmm_source": item.get("nmm_source", "[RULE] unreviewed"),
    }


def evaluate_grammar_set(lib, items: list[dict]) -> dict:
    """Evaluate a full grammar test set and compute overall + per-category summaries."""
    rows = [evaluate_sentence(lib, it) for it in items]

    def _agg(sub: list[dict]) -> dict:
        tp = sum(r["tp"] for r in sub)
        n_pred = sum(r["n_pred"] for r in sub)
        n_ref = sum(r["n_ref"] for r in sub)
        prec = tp / max(n_pred, 1)
        rec = tp / max(n_ref, 1)
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        taus = [r["kendall_tau"] for r in sub if r["kendall_tau"] is not None]
        nmm_ok = sum(1 for r in sub if r["nmm_ok"])
        brow_ok = sum(1 for r in sub if r["brow_ok"])
        head_ok = sum(1 for r in sub if r["head_ok"])
        return {
            "count": len(sub),
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "sign_f1": round(f1, 4),
            "kendall_tau_n": len(taus),
            "kendall_tau_mean": round(statistics.mean(taus), 4) if taus else None,
            "kendall_tau_perfect_pct": round(100.0 * sum(1 for t in taus if t >= 0.999) / len(taus), 1) if taus else None,
            "nmm_acc": round(nmm_ok / max(len(sub), 1), 4),
            "brow_acc": round(brow_ok / max(len(sub), 1), 4),
            "head_acc": round(head_ok / max(len(sub), 1), 4),
        }

    by_cat = {}
    cats = sorted({r["category"] for r in rows})
    for cat in cats:
        by_cat[cat] = _agg([r for r in rows if r["category"] == cat])

    by_source = {}
    for src in sorted({r["gloss_source"] for r in rows}):
        by_source[src] = _agg([r for r in rows if r["gloss_source"] == src])

    return {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "overall": _agg(rows),
        "by_category": by_cat,
        "by_gloss_source": by_source,
        "rows": rows,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SA8 Greek -> ΕΝΓ grammar test set evaluator.")
    ap.add_argument("--set", dest="set_path", default=str(DEFAULT_SET))
    ap.add_argument("--library", default=str(SERVER / "signs" / "library.json"))
    ap.add_argument("--rules", default="", help="Override GSL_RULES env (e.g. 'off')")
    ap.add_argument("--llm", action="store_true", help="Allow local LLM (default off for reproducibility)")
    ap.add_argument("--out", default="", help="Optional JSON output path")
    a = ap.parse_args(argv)

    if not a.llm:
        os.environ["LLM"] = "off"
    if a.rules:
        os.environ["GSL_RULES"] = a.rules

    import gslplan  # noqa: E402
    import matcher  # noqa: E402

    data = json.loads(Path(a.set_path).read_text(encoding="utf-8"))
    items = data["sentences"]
    lib = matcher.SignLibrary(Path(a.library))
    res = evaluate_grammar_set(lib, items)
    res["rules"] = ",".join(sorted(gslplan.enabled_rules())) or "off"
    res["library_signs"] = len(lib.entries)

    ov = res["overall"]
    print(
        f"SA8 Grammar Eval (n={ov['count']}, rules={res['rules']}): "
        f"sign_F1={ov['sign_f1']:.3f} (P={ov['precision']:.3f}, R={ov['recall']:.3f}) | "
        f"Kendall_tau={ov['kendall_tau_mean']} (n={ov['kendall_tau_n']}, perfect={ov['kendall_tau_perfect_pct']}%) | "
        f"NMM={ov['nmm_acc']*100:.1f}% (brow={ov['brow_acc']*100:.1f}%, head={ov['head_acc']*100:.1f}%)"
    )
    for cat, st in res["by_category"].items():
        print(
            f"  {cat:24s} n={st['count']:2d}  F1={st['sign_f1']:.3f} (P={st['precision']:.3f} R={st['recall']:.3f})  "
            f"tau={str(st['kendall_tau_mean']):>6s}  NMM={st['nmm_acc']*100:5.1f}%"
        )
    if a.out:
        out_p = Path(a.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
