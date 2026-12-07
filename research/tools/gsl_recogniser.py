"""Isolated GSL pose-based recogniser trained on C:\\signdata\\gsl_iso features (T8).

Evaluates:
  1. Rep-split generalisation (rep1..4,6 train -> rep5 held-out test).
  2. Signer-split generalisation (signer1..6 train -> signer7 held-out test).
  3. Cross-domain audit of overlapping library.json signs in signbridge/server/signs/poses/.

Uses pure NumPy (Standardized Kernel Ridge + Cosine Prototype / 1-NN ensemble).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import unicodedata
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parent
SIGNS_DIR = ROOT / "signbridge" / "server" / "signs"

for _p in (str(HERE),):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from gsl_iso_track import clip_to_features  # noqa: E402


def norm_gloss(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s).strip())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return s.upper()


def featurize(X16: np.ndarray) -> np.ndarray:
    """Turn (N, 16, 112) canonical feature sequences into fixed discriminative descriptors."""
    # Downsample 16 -> 8 bins by 2-frame average to cut noise while keeping temporal shape
    X8 = X16.reshape(len(X16), 8, 2, 112).mean(axis=2)  # (N, 8, 112)

    # Block indices inside 112-dim frame:
    # rw(0:3), rw_act(3), lw(4:7), lw_act(7),
    # rh_palm(8:14), rh_dirs(14:59), rh_act(59),
    # lh_palm(60:66), lh_dirs(66:111), lh_act(111)
    # Weight wrists and palms so 90 finger dims don't drown trajectory/location cues.
    w = np.ones(112, dtype=np.float32)
    w[0:3] = 3.0
    w[4:7] = 3.0
    w[3] = 2.0
    w[7] = 2.0
    w[8:14] = 1.6
    w[60:66] = 1.6
    w[59] = 1.2
    w[111] = 1.2
    w[14:59] = 0.7
    w[66:111] = 0.7

    Xw = X8 * w[None, None, :]
    traj = Xw.reshape(len(X16), -1)  # 8 * 112 = 896

    # Temporal velocities across the 8 bins (wrists + palms + active flags)
    vel_idx = list(range(0, 14)) + list(range(59, 66)) + [111]
    vel = np.diff(Xw[:, :, vel_idx], axis=1).reshape(len(X16), -1) * 1.5  # 7 * 22 = 154

    # Summary statistics over all 16 frames
    mean_f = (X16 * w[None, None, :]).mean(axis=1)  # 112
    std_f = (X16[:, :, [0, 1, 2, 4, 5, 6, 8, 9, 10, 11, 12, 13, 60, 61, 62, 63, 64, 65]]).std(axis=1) * 2.0  # 18
    rng_w = (X16[:, :, [0, 1, 2, 4, 5, 6]].max(axis=1) - X16[:, :, [0, 1, 2, 4, 5, 6]].min(axis=1)) * 2.0  # 6

    feat = np.concatenate([traj, vel, mean_f, std_f, rng_w], axis=1).astype(np.float64)
    return feat


def l2_rows(A: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(A, axis=1, keepdims=True)
    return A / np.maximum(norms, 1e-8)


class KernelRidgeRecogniser:
    """RBF + Linear Kernel Ridge Classifier + Cosine Prototype ensemble."""

    def __init__(self, lam: float = 0.08, gamma: float | None = None, linear_w: float = 0.25, proto_w: float = 0.25):
        self.lam = lam
        self.gamma = gamma
        self.linear_w = linear_w
        self.proto_w = proto_w

    def fit(self, X: np.ndarray, y: np.ndarray, classes: list[str]):
        self.classes = classes
        self.mu = X.mean(axis=0, keepdims=True)
        self.sd = np.maximum(X.std(axis=0, keepdims=True), 1e-4)
        Xs = (X - self.mu) / self.sd
        self.X_norm = l2_rows(Xs)

        n = len(Xs)
        c = len(classes)
        Y = np.zeros((n, c), dtype=np.float64)
        Y[np.arange(n), y] = 1.0

        # RBF kernel over L2-normalized standardized features (= squared chord distance 2 - 2*dot)
        dots = self.X_norm @ self.X_norm.T
        sq_dist = np.maximum(0.0, 2.0 - 2.0 * dots)
        if self.gamma is None:
            med = float(np.median(sq_dist[np.triu_indices(n, k=1)])) if n > 1 else 1.0
            self.gamma_ = 1.0 / max(med, 1e-4)
        else:
            self.gamma_ = float(self.gamma)

        K = (1.0 - self.linear_w) * np.exp(-self.gamma_ * sq_dist) + self.linear_w * dots
        K[np.diag_indices(n)] += self.lam
        self.alpha = np.linalg.solve(K, Y)

        # Class centroids in L2-normalized feature space
        protos = np.zeros((c, self.X_norm.shape[1]), dtype=np.float64)
        for ci in range(c):
            idx = np.flatnonzero(y == ci)
            if len(idx):
                protos[ci] = self.X_norm[idx].mean(axis=0)
        self.protos = l2_rows(protos)
        return self

    def score_samples(self, X: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        Xs = (X - self.mu) / self.sd
        Xn = l2_rows(Xs)
        dots = Xn @ self.X_norm.T
        sq_dist = np.maximum(0.0, 2.0 - 2.0 * dots)
        K_test = (1.0 - self.linear_w) * np.exp(-self.gamma_ * sq_dist) + self.linear_w * dots
        krr_scores = K_test @ self.alpha
        proto_sims = Xn @ self.protos.T
        combined = krr_scores + self.proto_w * proto_sims
        return combined, proto_sims


def eval_split(feat: np.ndarray, meta: list[dict], split_name: str, test_pred) -> dict:
    train_idx = [i for i, m in enumerate(meta) if m["canon_frames"] >= 2 and not test_pred(m)]
    test_idx = [i for i, m in enumerate(meta) if m["canon_frames"] >= 2 and test_pred(m)]

    train_glosses = sorted({meta[i]["gloss"] for i in train_idx})
    g2c = {g: ci for ci, g in enumerate(train_glosses)}
    test_idx = [i for i in test_idx if meta[i]["gloss"] in g2c]

    y_tr = np.array([g2c[meta[i]["gloss"]] for i in train_idx], dtype=np.int64)
    y_te = np.array([g2c[meta[i]["gloss"]] for i in test_idx], dtype=np.int64)

    clf = KernelRidgeRecogniser()
    clf.fit(feat[train_idx], y_tr, train_glosses)
    scores, proto_sims = clf.score_samples(feat[test_idx])

    order = np.argsort(-scores, axis=1)
    top1 = float(np.mean(order[:, 0] == y_te))
    top5 = float(np.mean([y_te[k] in order[k, :5] for k in range(len(y_te))]))
    top10 = float(np.mean([y_te[k] in order[k, :10] for k in range(len(y_te))]))

    proto_order = np.argsort(-proto_sims, axis=1)
    proto_top1 = float(np.mean(proto_order[:, 0] == y_te))

    return {
        "split": split_name,
        "classes": len(train_glosses),
        "train_n": len(train_idx),
        "test_n": len(test_idx),
        "top1": round(top1, 4),
        "top5": round(top5, 4),
        "top10": round(top10, 4),
        "proto_top1": round(proto_top1, 4),
    }


def audit_library(feat_all: np.ndarray, meta: list[dict], out_csv: Path) -> dict:
    valid_idx = [i for i, m in enumerate(meta) if m["canon_frames"] >= 2]
    all_glosses = sorted({meta[i]["gloss"] for i in valid_idx})
    g2c = {g: ci for ci, g in enumerate(all_glosses)}
    norm2gloss = {}
    for g in all_glosses:
        norm2gloss.setdefault(norm_gloss(g), g)

    y_all = np.array([g2c[meta[i]["gloss"]] for i in valid_idx], dtype=np.int64)
    clf = KernelRidgeRecogniser()
    clf.fit(feat_all[valid_idx], y_all, all_glosses)

    lib = json.loads((SIGNS_DIR / "library.json").read_text(encoding="utf-8"))["signs"]
    matched = []
    lib_mats = []
    for s in lib:
        sid = s["id"]
        cands = [s.get("gloss") or ""] + list(s.get("words") or [])
        gsl_match = None
        for c in cands:
            nc = norm_gloss(c)
            if nc in norm2gloss:
                gsl_match = norm2gloss[nc]
                break
        if not gsl_match:
            continue
        p = SIGNS_DIR / "poses" / f"{sid}.json"
        if not p.exists():
            continue
        clip = json.loads(p.read_text(encoding="utf-8"))
        _, x16, stats = clip_to_features(clip)
        if stats["canon_frames"] < 2:
            continue
        matched.append({
            "id": sid,
            "lib_gloss": s.get("gloss", ""),
            "pack": s.get("pack", ""),
            "source": clip.get("source", ""),
            "target_gsl_gloss": gsl_match,
            "target_idx": g2c[gsl_match],
            "canon_frames": stats["canon_frames"],
        })
        lib_mats.append(x16)

    if not lib_mats:
        return {"matched": 0}

    X_lib = featurize(np.stack(lib_mats, axis=0))
    scores, proto_sims = clf.score_samples(X_lib)
    order = np.argsort(-scores, axis=1)

    rows = []
    ranks = []
    for k, rec in enumerate(matched):
        ti = rec["target_idx"]
        rank = int(np.flatnonzero(order[k] == ti)[0]) + 1
        top1_idx = int(order[k, 0])
        top1_gloss = all_glosses[top1_idx]
        target_cos = float(proto_sims[k, ti])
        top1_cos = float(proto_sims[k, top1_idx])
        target_score = float(scores[k, ti])
        top1_score = float(scores[k, top1_idx])
        ranks.append(rank)
        rows.append({
            "id": rec["id"],
            "lib_gloss": rec["lib_gloss"],
            "target_gsl_gloss": rec["target_gsl_gloss"],
            "source": rec["source"],
            "rank": rank,
            "pred_top1_gloss": top1_gloss,
            "target_cos": round(target_cos, 4),
            "top1_cos": round(top1_cos, 4),
            "score_margin": round(top1_score - target_score, 4),
        })

    rows.sort(key=lambda r: (-r["rank"], -r["score_margin"]))
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    n = len(rows)
    top1 = sum(1 for r in ranks if r == 1) / n
    top5 = sum(1 for r in ranks if r <= 5) / n
    top10 = sum(1 for r in ranks if r <= 10) / n
    flagged = [r for r in rows if r["rank"] > 10 and r["target_cos"] < 0.35]
    return {
        "overlapping_clips": n,
        "lib_top1": round(top1, 4),
        "lib_top5": round(top5, 4),
        "lib_top10": round(top10, 4),
        "median_rank": int(np.median(ranks)),
        "flagged_mismatch_count": len(flagged),
        "worst_10": rows[:10],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--npz", default=r"C:\signdata\gsl_iso_features.npz")
    ap.add_argument("--meta", default=r"C:\signdata\gsl_iso_meta.json")
    ap.add_argument("--out-report", default=str(RESEARCH / "t8_recogniser_report.json"))
    ap.add_argument("--out-csv", default=str(RESEARCH / "t8_flagged_signs.csv"))
    args = ap.parse_args()

    t0 = time.time()
    d = np.load(args.npz)
    X16 = d["X16"]
    meta = json.loads(Path(args.meta).read_text(encoding="utf-8"))
    feat = featurize(X16)

    rep_res = eval_split(feat, meta, "rep5_heldout", lambda m: m.get("rep") == "rep5")
    signer_res = eval_split(feat, meta, "signer7_heldout", lambda m: m.get("signer") == "signer7")
    lib_res = audit_library(feat, meta, Path(args.out_csv))

    report = {
        "total_clips": len(meta),
        "valid_clips": sum(1 for m in meta if m["canon_frames"] >= 2),
        "feature_dim": int(feat.shape[1]),
        "rep5_eval": rep_res,
        "signer7_eval": signer_res,
        "library_audit": lib_res,
        "elapsed_s": round(time.time() - t0, 2),
    }
    Path(args.out_report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "library_audit"}, ensure_ascii=False, indent=2))
    print("library_audit:", json.dumps({k: v for k, v in lib_res.items() if k != "worst_10"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
