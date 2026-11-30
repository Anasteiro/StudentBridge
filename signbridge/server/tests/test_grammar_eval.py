"""Data-independent unit tests for SA8 grammar test set & evaluator."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT / "tools" / "eval"), str(ROOT / "server")):
    if p not in sys.path:
        sys.path.insert(0, p)

import grammar_eval as GE  # noqa: E402
import matcher  # noqa: E402


def test_kendall_tau_exact_values():
    assert GE.kendall_tau(["Α", "Β", "Γ"], ["Α", "Β", "Γ"]) == 1.0
    assert GE.kendall_tau(["Γ", "Β", "Α"], ["Α", "Β", "Γ"]) == -1.0
    # 1 swap out of 3 pairs -> (2 - 1) / 3 = 1/3
    assert abs(GE.kendall_tau(["Α", "Γ", "Β"], ["Α", "Β", "Γ"]) - (1.0 / 3.0)) < 1e-6
    assert GE.kendall_tau(["Α"], ["Α"]) is None
    assert GE.kendall_tau(["Χ", "Ψ"], ["Α", "Β"]) is None


def test_score_nmm_checks_brow_and_head():
    ok = GE.score_nmm({"brow": "raised", "head": "none"}, {"brow": "raised", "head": "none"})
    assert ok["nmm_ok"] and ok["brow_ok"] and ok["head_ok"]
    bad_b = GE.score_nmm({"brow": "neutral", "head": "shake"}, {"brow": "raised", "head": "shake"})
    assert not bad_b["nmm_ok"] and not bad_b["brow_ok"] and bad_b["head_ok"]
    bad_h = GE.score_nmm({"brow": "neutral", "head": "none"}, {"brow": "neutral", "head": "shake"})
    assert not bad_h["nmm_ok"] and not bad_h["head_ok"]


def test_grammar_set_integrity_honesty_and_no_test_split_leak():
    data = json.loads(GE.DEFAULT_SET.read_text(encoding="utf-8"))
    sents = data["sentences"]
    assert len(sents) >= 145
    cats = {s["category"] for s in sents}
    for req in GE.REQUIRED_CATEGORIES:
        assert req in cats, f"missing required SA8 category: {req}"
        assert sum(1 for s in sents if s["category"] == req) >= 15

    # Hard Rule 3: every unreviewed rule stays explicitly marked [RULE] unreviewed
    for s in sents:
        assert s.get("text") and s.get("expected_gloss")
        assert s.get("nmm_source") == "[RULE] unreviewed"
        assert s.get("gloss_source") in ("gsl_dataset_pairs", "[RULE] unreviewed")
        if s["gloss_source"] != "gsl_dataset_pairs":
            assert s.get("reviewed_by_deaf_signer") is False

    # Never leak frozen gsl_pairs.json test split into SA8 tuning set
    gsl_p = ROOT / "server" / "data" / "gsl_pairs.json"
    if gsl_p.exists():
        test_texts = {
            p["text"].strip().lower()
            for p in json.loads(gsl_p.read_text(encoding="utf-8"))["pairs"]
            if p.get("split") == "test"
        }
        leaks = [s["text"] for s in sents if s["text"].strip().lower().rstrip(".;?!") in test_texts]
        assert leaks == [], f"SA8 set leaked frozen test split sentences: {leaks}"


def test_evaluate_grammar_set_runs_without_private_data(tmp_path):
    lib_p = tmp_path / "library.json"
    lib_p.write_text(
        json.dumps({
            "signs": [
                {"id": "where", "gloss": "ΠΟΥ", "words": ["πού", "που"]},
                {"id": "book", "gloss": "ΒΙΒΛΙΟ", "words": ["βιβλίο"]},
                {"id": "no", "gloss": "ΟΧΙ", "words": ["δεν", "όχι"]},
                {"id": "go", "gloss": "ΠΗΓΑΙΝΩ", "words": ["πηγαίνω"]},
                {"id": "tomorrow", "gloss": "ΑΥΡΙΟ", "words": ["αύριο"]},
            ]
        }, ensure_ascii=False),
        encoding="utf-8",
    )
    lib = matcher.SignLibrary(lib_p)
    mini_items = [
        {
            "id": "t1", "category": "question_content", "text": "Πού πηγαίνω;",
            "expected_gloss": ["ΠΗΓΑΙΝΩ", "ΠΟΥ"], "expected_nmm": {"brow": "neutral", "head": "forward"},
            "gloss_source": "[RULE] unreviewed", "nmm_source": "[RULE] unreviewed",
        },
        {
            "id": "t2", "category": "negation", "text": "Δεν πηγαίνω.",
            "expected_gloss": ["ΠΗΓΑΙΝΩ", "ΟΧΙ"], "expected_nmm": {"brow": "neutral", "head": "shake"},
            "gloss_source": "[RULE] unreviewed", "nmm_source": "[RULE] unreviewed",
        },
    ]
    res = GE.evaluate_grammar_set(lib, mini_items)
    assert res["overall"]["count"] == 2
    assert res["overall"]["precision"] == 1.0
    assert res["overall"]["recall"] == 1.0
    assert res["overall"]["kendall_tau_mean"] == 1.0
    assert res["overall"]["nmm_acc"] == 1.0
