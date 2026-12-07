"""Smoke unit test for T8 canonical featurizer and KernelRidgeRecogniser."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

TOOLS = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from gsl_recogniser import KernelRidgeRecogniser, featurize, norm_gloss  # noqa: E402


def test_norm_gloss_strips_accents():
    assert norm_gloss("γεια") == "ΓΕΙΑ"
    assert norm_gloss("Απλά") == "ΑΠΛΑ"
    assert norm_gloss("  1000 ") == "1000"


def test_kernel_ridge_separates_distinct_signs():
    rng = np.random.default_rng(7)
    classes = ["SIGN_A", "SIGN_B", "SIGN_C"]
    x_list, y_list = [], []
    # 3 distinct synthetic wrist + palm patterns with 5 noisy replicates each
    centers = [
        (np.array([0.4, 0.3, 0.2]), np.array([1.0, 0.0, 0.0])),
        (np.array([-0.4, 0.1, 0.4]), np.array([0.0, 1.0, 0.0])),
        (np.array([0.0, -0.3, 0.5]), np.array([0.0, 0.0, 1.0])),
    ]
    for ci, (w, pf) in enumerate(centers):
        for _ in range(5):
            seq = np.zeros((16, 112), dtype=np.float32)
            seq[:, 0:3] = w + rng.normal(0, 0.03, (16, 3))
            seq[:, 3] = 1.0
            seq[:, 8:11] = pf
            seq[:, 11:14] = np.array([0.0, 1.0, 0.0])
            seq[:, 59] = 1.0
            x_list.append(seq)
            y_list.append(ci)

    X = featurize(np.stack(x_list, axis=0))
    y = np.array(y_list, dtype=np.int64)
    # Leave 1 out per class (last replicate of each)
    tr = [i for i in range(15) if i % 5 != 4]
    te = [i for i in range(15) if i % 5 == 4]

    clf = KernelRidgeRecogniser().fit(X[tr], y[tr], classes)
    scores, sims = clf.score_samples(X[te])
    preds = np.argmax(scores, axis=1)
    assert np.array_equal(preds, y[te])
    assert np.all(np.diag(sims[:, y[te]]) > 0.5)
