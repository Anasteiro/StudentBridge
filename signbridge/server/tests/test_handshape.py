"""Data-independent unit tests for SA2 ΕΝΓ handshape classifier and hold-frame checker."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
for _p in (str(ROOT / "tools" / "eval"), str(ROOT / "server")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fidelity as F  # noqa: E402
import handshape as HS  # noqa: E402


def _synth_hand(extended=(), spread=0.0, thumb_out=False, curved=False, pinch_ti=False) -> list[float]:
    """Build synthetic 21x3 right-hand landmarks in avatar space for a target handshape."""
    P = np.zeros((21, 3), dtype=np.float64)
    bases = {"thumb": 1, "index": 5, "middle": 9, "ring": 13, "little": 17}
    xs = {"index": 0.28, "middle": 0.0, "ring": -0.24, "little": -0.46}
    # Spread offsets in X per finger when extended
    s_dx = {"index": 0.16 * spread, "middle": 0.02 * spread, "ring": -0.10 * spread, "little": -0.24 * spread}

    # Thumb
    P[1] = [0.30, 0.25, 0.0]
    if pinch_ti:
        t_segs = [[0.06, 0.28, 0.18], [-0.04, 0.26, 0.16], [-0.08, 0.20, 0.08]]
    elif thumb_out:
        t_segs = [[0.28, 0.18, 0.0], [0.24, 0.16, 0.0], [0.20, 0.14, 0.0]]
    else:
        t_segs = [[0.0, 0.22, 0.20], [-0.16, 0.10, 0.16], [-0.18, -0.02, 0.05]]
    for k, d in enumerate(t_segs):
        P[1 + k + 1] = P[1 + k] + np.array(d)

    for fn in ("index", "middle", "ring", "little"):
        b = bases[fn]
        P[b] = [xs[fn], 1.0 if fn == "middle" else 0.92, 0.0]
        if pinch_ti and fn == "index":
            # Curve index tip down toward thumb tip
            segs = [[0.0, 0.24, 0.26], [-0.02, 0.02, 0.24], [-0.02, -0.18, -0.06]]
        elif fn in extended:
            dx = s_dx[fn]
            segs = [[dx, 0.35, 0.0], [dx * 0.7, 0.25, 0.0], [dx * 0.5, 0.20, 0.0]]
        elif curved:
            dx = s_dx[fn]
            segs = [[dx, 0.28, 0.22], [dx * 0.5, 0.12, 0.22], [dx * 0.3, -0.06, 0.18]]
        else:
            segs = [[0.0, 0.08, 0.34], [0.0, -0.20, 0.15], [0.0, -0.18, -0.10]]
        for k, d in enumerate(segs):
            P[b + k + 1] = P[b + k] + np.array(d)
    return P.reshape(-1).tolist()


def _seq_from_hand(h_flat: list[float], n=12) -> list[dict]:
    frames = []
    for i in range(n):
        # Hold in the middle (frames 3..8), move at start/end
        y = -0.3 + (0.0 if 3 <= i <= 8 else (i - 3) * 0.08)
        frames.append({"a": {"Right": {"t": [0.1, y, 0.5], "l": 1.6}}, "h": {"Right": h_flat}})
    return F.from_clip({"fps": 25, "frames": frames})


def test_canonical_eng_handshapes_classify_accurately():
    cases = [
        ("FIST_A", _synth_hand(extended=(), thumb_out=False)),
        ("FLAT_B", _synth_hand(extended=("index", "middle", "ring", "little"), spread=0.0, thumb_out=False)),
        ("OPEN_5", _synth_hand(extended=("index", "middle", "ring", "little"), spread=1.0, thumb_out=True)),
        ("INDEX_1", _synth_hand(extended=("index",), thumb_out=False)),
        ("BENT_L", _synth_hand(extended=("index",), thumb_out=True)),
        ("V_2", _synth_hand(extended=("index", "middle"), spread=1.0, thumb_out=False)),
        ("U_H", _synth_hand(extended=("index", "middle"), spread=0.0, thumb_out=False)),
        ("W_6", _synth_hand(extended=("index", "middle", "ring"), spread=0.8, thumb_out=False)),
        ("PINKY_I", _synth_hand(extended=("little",), thumb_out=False)),
        ("Y_HORNS", _synth_hand(extended=("little",), thumb_out=True)),
        ("ILY_HORNS", _synth_hand(extended=("index", "little"), spread=0.5, thumb_out=False)),
        ("PINCH_F", _synth_hand(extended=("middle", "ring", "little"), spread=0.7, pinch_ti=True)),
    ]
    for expected, h in cases:
        hd = F._hand_from_pts21(np.asarray(h).reshape(21, 3))
        got, conf, feat = HS.classify_hand(hd)
        assert got == expected, f"expected {expected}, got {got} (conf={conf}, feat={feat})"
        assert conf > 0.2


def test_handshape_rotation_invariance():
    # Rotate an INDEX_1 hand by 90 deg around X and 120 deg around Z -> must still classify as INDEX_1!
    h = np.asarray(_synth_hand(extended=("index",), thumb_out=False)).reshape(21, 3)
    Rx = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
    c, s = np.cos(2.1), np.sin(2.1)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
    h_rot = (h @ (Rz @ Rx).T)
    lbl, _, _ = HS.classify_hand(F._hand_from_pts21(h_rot))
    assert lbl == "INDEX_1"


def test_check_handshapes_flags_disagreement_and_passes_match():
    open5 = _seq_from_hand(_synth_hand(extended=("index", "middle", "ring", "little"), spread=1.0, thumb_out=True))
    fist = _seq_from_hand(_synth_hand(extended=(), thumb_out=False))

    same = HS.check_handshapes(open5, open5)
    assert same["ok"] is True
    assert same["flagged"] is False
    assert same["hold_agreement"] == 1.0
    assert same["sides"]["Right"]["source_shape"] == "OPEN_5"
    assert same["sides"]["Right"]["avatar_shape"] == "OPEN_5"

    diff = HS.check_handshapes(open5, fist)
    assert diff["ok"] is True
    assert diff["flagged"] is True
    assert diff["hold_agreement"] == 0.0
    assert diff["sides"]["Right"]["source_shape"] == "OPEN_5"
    assert diff["sides"]["Right"]["avatar_shape"] == "FIST_A"


def test_classifier_validated_on_committed_greek_letter_handshapes():
    val = HS.validate_on_known_letters()
    # Runs on committed signo/ templates + letters.json + letter-*.json (72 known ΕΝΓ handshapes, no private data)
    assert val["total"] >= 48
    assert val["accuracy_pct"] >= 90.0, f"Unexpectedly low letter validation accuracy: {val}"
