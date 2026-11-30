"""SA2 — Handshape check: classify ΕΝΓ handshapes at a sign's hold frames (source vs avatar).

Compares the canonical handshape of each active hand at the sign's hold frames between the source
trajectory (clip or raw video tracking) and the avatar replay. Any disagreement between source and
avatar handshape is flagged and tallied into a confusion table.

Classification operates purely on palm-local finger bone directions (`dirs_local`) and palm-local
finger points (`pts_local`), so it is invariant to hand position and palm rotation, and uses the
exact same anatomical representation for both source and avatar replay.

Usage (from signbridge/):
  python tools/eval/handshape.py --rig-run sa1_baseline_rig [--out-dir server/signs/meta/runs/sa2_...]
"""
from __future__ import annotations

import argparse
import collections
import csv
import datetime
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SERVER = ROOT / "server"
for _p in (str(HERE), str(SERVER)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fidelity as F  # noqa: E402

SIDES = ("Right", "Left")
FINGERS_4 = ("index", "middle", "ring", "little")

# Core ΕΝΓ phonological handshape set (18 classes, ordered).
# Each template defines target features:
#   ext: (index, middle, ring, little) extension score in [0, 1] (0=closed fist, 0.5=curved/bent, 1=straight)
#   thumb_ext: 0=tucked/closed, 0.5=opposed/curved, 1=extended/abducted
#   spread: 0=fingers together, 1=fingers spread (only weighted when >=2 adjacent fingers extended)
#   pinch: 0=open, 1=thumb tip close to index tip (O / F)
HANDSHAPE_PROFILES: dict[str, dict] = {
    "FIST_A":      {"ext": (0.10, 0.10, 0.10, 0.10), "thumb_ext": 0.40, "spread": 0.0, "pinch": 0.0, "label_el": "Γροθιά (Α/Σ)"},
    "FLAT_B":      {"ext": (0.95, 0.95, 0.95, 0.95), "thumb_ext": 0.25, "spread": 0.05, "pinch": 0.0, "label_el": "Επίπεδη παλάμη (Β)"},
    "OPEN_5":      {"ext": (0.95, 0.95, 0.95, 0.95), "thumb_ext": 0.95, "spread": 0.75, "pinch": 0.0, "label_el": "Ανοιχτή παλάμη (5)"},
    "FOUR_4":      {"ext": (0.95, 0.95, 0.95, 0.95), "thumb_ext": 0.15, "spread": 0.65, "pinch": 0.0, "label_el": "Τέσσερα (4)"},
    "INDEX_1":     {"ext": (0.95, 0.12, 0.12, 0.12), "thumb_ext": 0.25, "spread": 0.0, "pinch": 0.0, "label_el": "Δείκτης (1/Δ)"},
    "BENT_L":      {"ext": (0.95, 0.12, 0.12, 0.12), "thumb_ext": 0.95, "spread": 0.2, "pinch": 0.0, "label_el": "Γωνία L (Γ)"},
    "V_2":         {"ext": (0.95, 0.95, 0.12, 0.12), "thumb_ext": 0.25, "spread": 0.70, "pinch": 0.0, "label_el": "Δύο ανοιχτά (V/2)"},
    "U_H":         {"ext": (0.95, 0.95, 0.12, 0.12), "thumb_ext": 0.25, "spread": 0.08, "pinch": 0.0, "label_el": "Δύο κλειστά (Ρ/Θ)"},
    "THREE_3":     {"ext": (0.95, 0.95, 0.12, 0.12), "thumb_ext": 0.95, "spread": 0.60, "pinch": 0.0, "label_el": "Τρία με αντίχειρα (3)"},
    "W_6":         {"ext": (0.95, 0.95, 0.95, 0.12), "thumb_ext": 0.25, "spread": 0.55, "pinch": 0.0, "label_el": "Τρία δάχτυλα (Ψ/Ξ)"},
    "C_CURVED":    {"ext": (0.55, 0.55, 0.55, 0.55), "thumb_ext": 0.65, "spread": 0.15, "pinch": 0.20, "label_el": "Καμπύλη C (Ω)"},
    "O_CLOSED":    {"ext": (0.45, 0.45, 0.45, 0.45), "thumb_ext": 0.50, "spread": 0.05, "pinch": 0.95, "label_el": "Κλειστό Ο"},
    "PINCH_F":     {"ext": (0.40, 0.95, 0.95, 0.95), "thumb_ext": 0.55, "spread": 0.50, "pinch": 0.95, "label_el": "Τσιμπητό (Φ)"},
    "BENT_5_CLAW": {"ext": (0.42, 0.42, 0.42, 0.42), "thumb_ext": 0.85, "spread": 0.70, "pinch": 0.0, "label_el": "Γαμψή παλάμη (Ε)"},
    "HOOK_X":      {"ext": (0.48, 0.10, 0.10, 0.10), "thumb_ext": 0.25, "spread": 0.0, "pinch": 0.0, "label_el": "Αγκιστρωτός δείκτης (X)"},
    "PINKY_I":     {"ext": (0.12, 0.12, 0.12, 0.95), "thumb_ext": 0.25, "spread": 0.0, "pinch": 0.0, "label_el": "Μικρό δάχτυλο (Ι)"},
    "Y_HORNS":     {"ext": (0.12, 0.12, 0.12, 0.95), "thumb_ext": 0.95, "spread": 0.3, "pinch": 0.0, "label_el": "Αντίχειρας + μικρό (Υ)"},
    "ILY_HORNS":   {"ext": (0.95, 0.12, 0.12, 0.95), "thumb_ext": 0.40, "spread": 0.4, "pinch": 0.0, "label_el": "Δείκτης + μικρό (Η)"},
}
HANDSHAPE_NAMES = list(HANDSHAPE_PROFILES.keys())


def _ang_deg(a: np.ndarray, b: np.ndarray) -> float:
    na, nb = float(np.linalg.norm(a)), float(np.linalg.norm(b))
    if na < 1e-9 or nb < 1e-9:
        return 0.0
    c = max(-1.0, min(1.0, float(np.dot(a, b) / (na * nb))))
    return math.degrees(math.acos(c))


def hand_features(hd: dict) -> dict | None:
    """Compute anatomical handshape features from a canonical fidelity hand dict (`dirs_local`, `pts_local`)."""
    dirs = hd.get("dirs_local") or {}
    if len(dirs) < 12:
        return None
    f_axis = np.array([0.0, 1.0, 0.0], dtype=np.float64)  # wrist -> middle knuckle in palm-local frame

    ext = []
    prox_dirs = {}
    # Extension combines straightness of proximal/PIP/DIP joints + alignment along palm forward (+Y)
    for fn in FINGERS_4:
        b0, b1, b2 = [b[0] for b in F.FINGER_BONES[fn]]
        d0 = dirs.get(b0)
        d1 = dirs.get(b1)
        d2 = dirs.get(b2)
        if d0 is None or d1 is None or d2 is None:
            ext.append(0.5)
            continue
        prox_dirs[fn] = d0
        a_mcp = _ang_deg(f_axis, d0)          # 0 deg = straight out from palm, 90+ deg = folded at MCP
        a_pip = _ang_deg(d0, d1)              # 0 deg = straight PIP, 90+ deg = bent
        a_dip = _ang_deg(d1, d2)              # 0 deg = straight DIP
        total_bend = 0.40 * a_mcp + 0.45 * a_pip + 0.15 * a_dip
        # Map <=10 deg -> 1.0 (fully extended), >=78 deg -> 0.0 (fully closed fist)
        score = max(0.0, min(1.0, 1.0 - (total_bend - 10.0) / 68.0))
        ext.append(score)

    # Determine which side of palm-local X (s-axis) is the thumb/index side (+1 or -1)
    pts = hd.get("pts_local")
    thumb_sgn = 1.0
    if pts is not None and len(pts) == 16:
        # Thumb metacarpal base (pt 1 -> pos 0 in FINGER_PT_IDX) lies on the thumb side
        if abs(float(pts[0][0])) > 1e-4:
            thumb_sgn = 1.0 if float(pts[0][0]) >= 0 else -1.0

    # Thumb extension: straightness + SIGNED outward abduction (pointing across palm = tucked, not extended!)
    t0, t1, t2 = dirs.get("ThumbMetacarpal"), dirs.get("ThumbProximal"), dirs.get("ThumbDistal")
    if t0 is not None and t1 is not None and t2 is not None:
        t_bend = 0.5 * _ang_deg(t0, t1) + 0.5 * _ang_deg(t1, t2)
        out_s = thumb_sgn * (0.45 * float(t1[0]) + 0.55 * float(t2[0]))
        straight = max(0.0, min(1.0, 1.0 - (t_bend - 10.0) / 65.0))
        # Outward (+0.6..+1.0) -> 1.0; neutral/parallel (0.0) -> 0.35; tucked across palm (-0.5) -> 0.0
        abduct = max(0.0, min(1.0, (out_s + 0.35) / 1.05))
        thumb_ext = 0.45 * straight + 0.55 * abduct
    else:
        thumb_ext = 0.5

    # Inter-finger spread among extended adjacent fingers (index-middle, middle-ring, ring-little)
    spread_angles = []
    pairs = [("index", "middle"), ("middle", "ring"), ("ring", "little")]
    for (fa, fb), (ea, eb) in zip(pairs, [(ext[0], ext[1]), (ext[1], ext[2]), (ext[2], ext[3])]):
        if ea >= 0.45 and eb >= 0.45 and fa in prox_dirs and fb in prox_dirs:
            # Lateral spread angle in the (s, f) palm plane (ignore depth curl differences)
            va = np.array([prox_dirs[fa][0], prox_dirs[fa][1], 0.0])
            vb = np.array([prox_dirs[fb][0], prox_dirs[fb][1], 0.0])
            spread_angles.append(_ang_deg(va, vb))
    if spread_angles:
        mean_sp = float(np.mean(spread_angles))
        # ~5 deg = fingers together (0.0), >=22 deg = spread (1.0)
        spread = max(0.0, min(1.0, (mean_sp - 6.0) / 16.0))
    else:
        spread = 0.0

    # Thumb-index tip pinch (only counts as a ring/pinch when index is curved forward, NOT buried in a closed fist)
    pinch = 0.0
    if pts is not None and len(pts) == 16 and ext[0] >= 0.20:
        idx_thumb_tip = F.FINGER_PT_IDX.index(4)
        idx_index_tip = F.FINGER_PT_IDX.index(8)
        d_ti = float(np.linalg.norm(pts[idx_thumb_tip] - pts[idx_index_tip]))
        # Distance <= 0.30 palm lengths = strong pinch (1.0); >= 0.75 = no pinch (0.0)
        pinch = max(0.0, min(1.0, 1.0 - (d_ti - 0.25) / 0.50))

    return {
        "ext": tuple(round(x, 4) for x in ext),
        "thumb_ext": round(thumb_ext, 4),
        "spread": round(spread, 4),
        "pinch": round(pinch, 4),
    }


def classify_hand(hd: dict) -> tuple[str, float, dict | None]:
    """Classify one hand frame into the ΕΝΓ handshape set.

    Returns (label, confidence_0_to_1, features).
    """
    feat = hand_features(hd)
    if feat is None:
        return "UNKNOWN", 0.0, None
    ext = feat["ext"]
    te = feat["thumb_ext"]
    sp = feat["spread"]
    pi = feat["pinch"]
    n_ext_adj = sum(1 for a, b in zip(ext, ext[1:]) if a >= 0.45 and b >= 0.45)

    scored = []
    for name, prof in HANDSHAPE_PROFILES.items():
        pe = prof["ext"]
        # Weighted squared distance across anatomical features
        d_ext = sum((a - b) ** 2 for a, b in zip(ext, pe)) * 1.4
        d_th = ((te - prof["thumb_ext"]) ** 2) * 0.55
        # Spread matters only when >=2 adjacent fingers are open/curved
        w_sp = 0.65 if n_ext_adj >= 1 else 0.0
        d_sp = ((sp - prof["spread"]) ** 2) * w_sp
        # Pinch distinguishes O_CLOSED / PINCH_F from C_CURVED / BENT_5_CLAW / FIST_A
        w_pi = 0.75 if (prof["pinch"] > 0.5 or pi > 0.55) else 0.15
        d_pi = ((pi - prof["pinch"]) ** 2) * w_pi
        dist = math.sqrt(d_ext + d_th + d_sp + d_pi)
        scored.append((dist, name))

    scored.sort(key=lambda x: x[0])
    best_d, best_name = scored[0]
    second_d = scored[1][0] if len(scored) > 1 else best_d + 1.0
    # Confidence combines closeness to prototype and margin over runner-up
    closeness = math.exp(-1.5 * best_d)
    margin = min(1.0, (second_d - best_d) / max(0.25, best_d + 0.15))
    conf = max(0.0, min(1.0, 0.55 * closeness + 0.45 * margin))
    return best_name, round(conf, 3), feat


def find_hold_indices(seq: list[dict], side: str) -> list[int]:
    """Identify the sign's hold frames (lowest wrist + finger-shape velocity) for one active hand."""
    present = [i for i, f in enumerate(seq) if side in f["hands"]]
    if len(present) <= 3:
        return present

    # Skip first & last 10% transition frames when the clip is long enough
    margin = max(1, len(present) // 10) if len(present) >= 10 else 0
    core = present[margin: len(present) - margin] if margin else present
    if not core:
        core = present

    speeds = []
    for idx in core:
        # Local velocity using nearest present neighbors
        prev_i = max((p for p in present if p < idx), default=idx)
        next_i = min((p for p in present if p > idx), default=idx)
        span = max(1, next_i - prev_i)
        v_w = 0.0
        w_p = seq[prev_i]["body_wrists"].get(side)
        w_n = seq[next_i]["body_wrists"].get(side)
        if w_p is not None and w_n is not None:
            v_w = float(np.linalg.norm(w_n - w_p)) / span
        h_p = seq[prev_i]["hands"][side].get("pts_local")
        h_n = seq[next_i]["hands"][side].get("pts_local")
        v_h = float(np.mean(np.linalg.norm(h_n - h_p, axis=1))) / span if (h_p is not None and h_n is not None) else 0.0
        speeds.append((v_w + 0.6 * v_h, idx))

    speeds.sort(key=lambda x: x[0])
    k = max(3, min(len(speeds), int(round(0.35 * len(speeds)))))
    return sorted(idx for _, idx in speeds[:k])


def check_handshapes(src_seq: list[dict], av_seq: list[dict]) -> dict:
    """Compare ΕΝΓ handshape classification at hold frames between source and avatar replay (DTW-aligned).

    Returns per-side source vs avatar handshapes, hold agreement rate, and `flagged` bool (True on any disagreement).
    """
    if not src_seq or not av_seq:
        return {"ok": False, "flagged": True, "reason": "empty_sequence", "sides": {}}

    path = F.dtw_align(src_seq, av_seq)
    # Map each source frame index to its matched avatar frame indices
    src_to_av: dict[int, list[int]] = collections.defaultdict(list)
    for i, j in path:
        src_to_av[i].append(j)

    sides_out = {}
    any_disagree = False
    agreements = []

    for side in SIDES:
        holds = find_hold_indices(src_seq, side)
        if not holds:
            continue
        src_votes = collections.Counter()
        av_votes = collections.Counter()
        src_confs, av_confs = [], []
        pair_agree = 0
        pair_total = 0

        for si in holds:
            sh = src_seq[si]["hands"].get(side)
            if sh is None:
                continue
            s_lbl, s_conf, _ = classify_hand(sh)
            if s_lbl == "UNKNOWN":
                continue
            src_votes[s_lbl] += 1
            src_confs.append(s_conf)

            av_js = src_to_av.get(si) or []
            if not av_js:
                continue
            # Use the median aligned avatar frame for this hold frame
            aj = av_js[len(av_js) // 2]
            ah = av_seq[aj]["hands"].get(side)
            if ah is None:
                av_votes["MISSING"] += 1
                pair_total += 1
                continue
            a_lbl, a_conf, _ = classify_hand(ah)
            av_votes[a_lbl] += 1
            av_confs.append(a_conf)
            pair_total += 1
            if a_lbl == s_lbl:
                pair_agree += 1

        if not src_votes:
            continue
        src_top = src_votes.most_common(1)[0][0]
        av_top = av_votes.most_common(1)[0][0] if av_votes else "MISSING"
        agree_rate = (pair_agree / pair_total) if pair_total else 0.0
        disagree = (src_top != av_top)
        if disagree:
            any_disagree = True
        agreements.append(agree_rate)
        sides_out[side] = {
            "hold_frames": len(holds),
            "source_shape": src_top,
            "avatar_shape": av_top,
            "source_conf": round(float(np.mean(src_confs)), 3) if src_confs else 0.0,
            "avatar_conf": round(float(np.mean(av_confs)), 3) if av_confs else 0.0,
            "hold_agreement": round(agree_rate, 3),
            "disagree": disagree,
        }

    return {
        "ok": True,
        "flagged": any_disagree or not sides_out,
        "hold_agreement": round(float(np.mean(agreements)), 3) if agreements else 0.0,
        "sides": sides_out,
    }


# Ground-truth ΕΝΓ phonological handshape classes for the 24 Greek manual alphabet letters
# (each letter maps to its expected canonical shape; a small set of anatomically equivalent
# variants is allowed where letter articulation differs by orientation/crossing rather than finger selection,
# e.g. Ρ = crossed U_H/V_2, Ε = clawed BENT_5_CLAW/FIST_A/O_CLOSED, Κ/Λ = V_2/BENT_L/THREE_3).
LETTER_EXPECTED: dict[str, set[str]] = {
    "Α": {"FIST_A"},
    "Β": {"FLAT_B"},
    "Γ": {"BENT_L"},
    "Δ": {"INDEX_1"},
    "Ε": {"BENT_5_CLAW", "FIST_A", "O_CLOSED"},
    "Ζ": {"ILY_HORNS"},
    "Η": {"ILY_HORNS"},
    "Θ": {"U_H"},
    "Ι": {"PINKY_I"},
    "Κ": {"V_2", "THREE_3"},
    "Λ": {"V_2", "BENT_L"},
    "Μ": {"FIST_A", "O_CLOSED"},
    "Ν": {"FIST_A", "HOOK_X"},
    "Ξ": {"W_6"},
    "Ο": {"O_CLOSED"},
    "Π": {"ILY_HORNS"},
    "Ρ": {"U_H", "V_2"},
    "Σ": {"FIST_A"},
    "Τ": {"INDEX_1"},
    "Υ": {"Y_HORNS"},
    "Φ": {"PINCH_F"},
    "Χ": {"V_2", "U_H"},
    "Ψ": {"W_6"},
    "Ω": {"C_CURVED", "O_CLOSED"},
}
LETTER_NAME_TO_GR = {
    "alpha": "Α", "beta": "Β", "gamma": "Γ", "delta": "Δ", "epsilon": "Ε", "zeta": "Ζ",
    "eta": "Η", "theta": "Θ", "iota": "Ι", "kappa": "Κ", "lambda": "Λ", "mu": "Μ",
    "nu": "Ν", "xi": "Ξ", "omicron": "Ο", "pi": "Π", "rho": "Ρ", "sigma": "Σ",
    "tau": "Τ", "upsilon": "Υ", "phi": "Φ", "chi": "Χ", "psi": "Ψ", "omega": "Ω",
}


def validate_on_known_letters(root: Path | None = None) -> dict:
    """Validate the SA2 handshape classifier on 72 known labelled ΕΝΓ letter poses:
      - 24 Signo landmark templates (avatar-src/signo/gsl_landmark_templates.json)
      - 24 Signo letter overrides/templates (avatar-src/signo/letters.json)
      - 24 photo-tracked Greek alphabet poses (server/signs/poses/letter-*.json)
    """
    base = Path(root) if root else ROOT
    sets = {}
    all_rows = []

    # 1. Signo gsl_landmark_templates.json (24)
    tmpl_p = base / "avatar-src" / "signo" / "gsl_landmark_templates.json"
    mod_p = base / "avatar-src" / "signo" / "gsl_model.json"
    if tmpl_p.exists() and mod_p.exists():
        tmpl = json.loads(tmpl_p.read_text(encoding="utf-8"))
        alpha = {str(a["index"]): a["letter"] for a in json.loads(mod_p.read_text(encoding="utf-8"))["alphabet"]}
        rows = []
        for idx, pts in tmpl.items():
            letter = alpha.get(idx, "")
            if letter not in LETTER_EXPECTED:
                continue
            pred, conf, _ = classify_hand(F._hand_from_pts21(np.asarray(pts, float)))
            ok = pred in LETTER_EXPECTED[letter]
            rows.append({"set": "signo_templates", "letter": letter, "expected": sorted(LETTER_EXPECTED[letter]),
                         "predicted": pred, "conf": conf, "correct": ok})
        sets["signo_templates"] = {"n": len(rows), "correct": sum(r["correct"] for r in rows),
                                   "accuracy_pct": round(100.0 * sum(r["correct"] for r in rows) / max(len(rows), 1), 1)}
        all_rows.extend(rows)

    # 2. Signo letters.json (24)
    lt_p = base / "avatar-src" / "signo" / "letters.json"
    if lt_p.exists():
        lt = json.loads(lt_p.read_text(encoding="utf-8"))
        rows = []
        for letter, item in lt.items():
            if letter not in LETTER_EXPECTED:
                continue
            pred, conf, _ = classify_hand(F._hand_from_pts21(np.asarray(item["landmarks"], float)))
            ok = pred in LETTER_EXPECTED[letter]
            rows.append({"set": "signo_letters", "letter": letter, "expected": sorted(LETTER_EXPECTED[letter]),
                         "predicted": pred, "conf": conf, "correct": ok})
        sets["signo_letters"] = {"n": len(rows), "correct": sum(r["correct"] for r in rows),
                                 "accuracy_pct": round(100.0 * sum(r["correct"] for r in rows) / max(len(rows), 1), 1)}
        all_rows.extend(rows)

    # 3. Photo-tracked letter-*.json poses (24)
    poses_dir = base / "server" / "signs" / "poses"
    if poses_dir.is_dir():
        rows = []
        for p in sorted(poses_dir.glob("letter-*.json")):
            name = p.stem.removeprefix("letter-")
            letter = LETTER_NAME_TO_GR.get(name, "")
            if letter not in LETTER_EXPECTED:
                continue
            data = json.loads(p.read_text(encoding="utf-8"))
            h = (data.get("frames") or [{}])[0].get("h", {}).get("Right")
            if not h or len(h) != 63:
                continue
            pred, conf, _ = classify_hand(F._hand_from_pts21(np.asarray(h, float).reshape(21, 3)))
            ok = pred in LETTER_EXPECTED[letter]
            rows.append({"set": "letter_poses", "letter": letter, "expected": sorted(LETTER_EXPECTED[letter]),
                         "predicted": pred, "conf": conf, "correct": ok})
        if rows:
            sets["letter_poses"] = {"n": len(rows), "correct": sum(r["correct"] for r in rows),
                                    "accuracy_pct": round(100.0 * sum(r["correct"] for r in rows) / max(len(rows), 1), 1)}
            all_rows.extend(rows)

    total = len(all_rows)
    correct = sum(r["correct"] for r in all_rows)
    misses = [r for r in all_rows if not r["correct"]]
    return {
        "total": total,
        "correct": correct,
        "accuracy_pct": round(100.0 * correct / max(total, 1), 1),
        "by_set": sets,
        "misses": misses,
    }


def evaluate_rig_run(run_dir: Path, *, out_dir: Path | None = None) -> dict:
    """Run SA2 handshape check across all signs in a completed rig evaluation run."""
    from serve import safe_name

    run_dir = Path(run_dir)
    job = json.loads((run_dir / "job.json").read_text(encoding="utf-8"))
    out_dir = Path(out_dir) if out_dir else (run_dir / "handshape")
    out_dir.mkdir(parents=True, exist_ok=True)

    rows = []
    confusion: dict[str, dict[str, int]] = collections.defaultdict(lambda: collections.defaultdict(int))
    flagged_list = []

    for it in job["items"]:
        sid = it["id"]
        raw_p = run_dir / "raw" / safe_name(sid)
        if not raw_p.exists():
            continue
        rec = json.loads(raw_p.read_text(encoding="utf-8"))
        if not rec.get("ok"):
            continue
        clip = json.loads(Path(it["clip"]).read_text(encoding="utf-8"))
        src_seq = F.from_clip(clip)
        av_seq = F.from_rig_run(rec["prod"], clip=clip)
        res = check_handshapes(src_seq, av_seq)

        r_side = res["sides"].get("Right") or {}
        l_side = res["sides"].get("Left") or {}
        for side_name, info in res["sides"].items():
            confusion[info["source_shape"]][info["avatar_shape"]] += 1

        row = {
            "id": sid,
            "source_kind": it.get("source_kind", ""),
            "flagged": res["flagged"],
            "hold_agreement": res["hold_agreement"],
            "right_src": r_side.get("source_shape", ""),
            "right_av": r_side.get("avatar_shape", ""),
            "right_disagree": r_side.get("disagree", False),
            "left_src": l_side.get("source_shape", ""),
            "left_av": l_side.get("avatar_shape", ""),
            "left_disagree": l_side.get("disagree", False),
        }
        rows.append(row)
        if res["flagged"]:
            flagged_list.append(row)

    if rows:
        with open(out_dir / "handshape_items.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)

    total_hands = sum(sum(c.values()) for c in confusion.values())
    agree_hands = sum(confusion[k].get(k, 0) for k in confusion)
    pair_confusions = []
    for s_lbl, targets in confusion.items():
        for a_lbl, cnt in targets.items():
            if s_lbl != a_lbl:
                pair_confusions.append({"source": s_lbl, "avatar": a_lbl, "count": cnt})
    pair_confusions.sort(key=lambda x: -x["count"])

    summary = {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "run_dir": str(run_dir),
        "signs_checked": len(rows),
        "signs_agreed": len(rows) - len(flagged_list),
        "signs_flagged": len(flagged_list),
        "sign_agreement_pct": round(100.0 * (len(rows) - len(flagged_list)) / len(rows), 1) if rows else 0.0,
        "hands_checked": total_hands,
        "hands_agreed": agree_hands,
        "hand_agreement_pct": round(100.0 * agree_hands / total_hands, 1) if total_hands else 0.0,
        "top_confusions": pair_confusions[:20],
        "confusion_matrix": {k: dict(sorted(v.items())) for k, v in sorted(confusion.items())},
        "flagged_ids": [r["id"] for r in flagged_list],
        "flagged_sample": flagged_list[:30],
    }
    (out_dir / "handshape_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="SA2 handshape hold-frame check (source vs avatar).")
    ap.add_argument("--rig-run", required=True, help="Completed rig run folder name under eval_runs/")
    ap.add_argument("--out-dir", default="", help="Output folder for handshape CSV/JSON")
    a = ap.parse_args(argv)
    run_dir = ROOT / "eval_runs" / a.rig_run
    out_dir = Path(a.out_dir) if a.out_dir else None
    s = evaluate_rig_run(run_dir, out_dir=out_dir)
    print(f"SA2 handshape: {s['signs_checked']} signs, {s['signs_agreed']} agreed ({s['sign_agreement_pct']}%), "
          f"{s['signs_flagged']} flagged; hands {s['hands_agreed']}/{s['hands_checked']} ({s['hand_agreement_pct']}%)")
    if s["top_confusions"]:
        print("Top confusions:", s["top_confusions"][:8])
    return 0


if __name__ == "__main__":
    sys.exit(main())
