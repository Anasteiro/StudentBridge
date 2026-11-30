"""Tests for the Phase 2 evaluation tools (tools/eval). Run: python -m pytest tools/eval/tests -q"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
EVAL = HERE.parent
ROOT = EVAL.parents[1]
sys.path.insert(0, str(EVAL))
sys.path.insert(0, str(ROOT / "server"))

import metrics as M  # noqa: E402
import inventory as I  # noqa: E402
import subset as S  # noqa: E402


def flat_hand():
    """A right hand lying flat: wrist at 0, fingers along +y, knuckles spread along x."""
    P = np.zeros((21, 3))
    xs = {1: 0.35, 5: 0.25, 9: 0.0, 13: -0.22, 17: -0.42}
    for base, x in xs.items():
        for k in range(4):
            if base == 1:
                P[1 + k] = [0.35 + 0.15 * k, 0.25 + 0.2 * k, 0]
            else:
                P[base + k] = [x, 1.0 + 0.3 * k, 0]
    return P


def test_flat_hand_is_plausible_and_stable():
    P = flat_hand()
    assert not M.implausible_joints(P)
    f, n = M.palm_basis(P[0], P[5], P[9], P[17])
    assert abs(np.linalg.norm(f) - 1) < 1e-9 and abs(np.dot(f, n)) < 1e-9


def test_folded_and_backwards_fingers_are_flagged():
    P = flat_hand()
    # curl index, middle, ring into the palm (towards -z) ...
    for base in (5, 9, 13):
        P[base + 1] = P[base] + [0, 0.2, -0.2]
        P[base + 2] = P[base + 1] + [0, 0, -0.3]
        P[base + 3] = P[base + 2] + [0, -0.2, -0.1]
    assert not M.implausible_joints(P), "a normal fist-like curl must pass"
    # ... and bend the little finger the other way, 60 degrees backwards
    P[18] = P[17] + [0, 0.15, 0.26]
    assert M.implausible_joints(P)
    Q = flat_hand()
    Q[7] = Q[6] + [0, -0.3, 0.02]    # distal folded straight back onto the middle phalanx: over 120 degrees
    assert M.implausible_joints(Q)


def test_target_blend_matches_avatar_blend():
    clip = {"fps": 25, "frames": [{"a": {"Right": {"t": [0, 0, 0], "l": 1.5}}, "h": {"Right": [0.0] * 63}},
                                  {"a": {"Right": {"t": [1, 2, 3], "l": 1.5}}, "h": {"Right": [1.0] * 63}}]}
    tg = M.target_at(clip, 0.5 / 25)
    assert np.allclose(tg["a"]["Right"]["t"], [0.5, 1.0, 1.5])
    assert np.allclose(tg["h"]["Right"], 0.5)
    assert M.target_at(clip, 5.0) is None


def test_trim_like_feeder():
    fr = list(range(20))
    flags = [False] * 8 + [True] * 4 + [False] * 8
    assert M.trim_like_feeder(fr, flags) == list(range(5, 15))
    assert M.trim_like_feeder(fr, [False] * 20) == []


def test_jitter_zero_for_straight_motion():
    seq = [[float(i), 2.0 * i] for i in range(10)]
    assert M.jitter(seq) == 0.0
    assert M.jitter([None, [0.0], [1.0]]) is None


def test_every_metric_is_documented():
    for k, v in M.METRICS.items():
        assert len(v) == 3 and all(v), k


def test_label_normalisation():
    assert I.normalize_label("ΚΑΛΗΜΕΡΑ_02") == "καλημερα"
    assert I.normalize_label("Ευχαριστώ πολύ") == "ευχαριστώ πολύ"
    assert I.normalize_label("exercise-3") == "exercise"
    # found on the real Spread the Sign inventory (v1 bugs): accents carry meaning, numbers are labels
    assert I.normalize_label("πορτοκάλι") != I.normalize_label("πορτοκαλί")
    assert I.normalize_label("100") == "100" and I.normalize_label("1000") == "1000"
    assert I.normalize_label("πόδι_2") == I.normalize_label("Πόδι")


def test_certh_gloss_list(tmp_path):
    c = tmp_path / "train_greek_iso.csv"
    c.write_text("GSL_isolated/police2_signer2_rep2_glosses/glosses0016|ΓΕΙΑ(1)\nheader|x\n", encoding="utf-8")
    m = I.gloss_labels([c])
    assert m == {"police2_signer2_rep2_glosses/glosses0016": "ΓΕΙΑ"}


def test_subset_falls_back_to_signer_split_when_labels_are_not_labels():
    rows = []
    for i in range(40):
        rows.append({"rel": f"police1_signer{i % 5 + 1}_rep1_glosses/glosses{i:04d}", "label_norm": "glosses", "label": "glosses",
                     "category": "x", "height": 480, "sharpness": float(i), "brightness": float(i), "motion": float(i),
                     "shoulder_frac": 0.2, "wrists_inside": 1.0, "pose_found": 1.0, "sha256": str(i)})
    chosen, _, _ = S.select(rows, 40)
    labels = {r["label_norm"] for r in chosen}
    assert len(labels) == 1          # the situation the fallback is for


def fake_rows(n=60):
    rows = []
    for i in range(n):
        rows.append({"rel": f"cat{i % 5}/w{i}.mp4", "label_norm": f"w{i // 2}", "label": f"w{i}", "category": f"cat{i % 5}",
                     "height": [240, 480, 720][i % 3], "sharpness": float(i % 7), "brightness": float(i % 11),
                     "motion": float(i % 13), "shoulder_frac": 0.2 + 0.01 * (i % 9), "wrists_inside": (i % 4) / 3,
                     "pose_found": 1.0, "sha256": str(i)})
    return rows


def test_subset_is_deterministic_and_covers_hard_bins():
    rows = fake_rows()
    a, B, count = S.select(rows, 30, seed=3)
    b, _, _ = S.select(rows, 30, seed=3)
    assert [r["rel"] for r in a] == [r["rel"] for r in b]
    for ax in S.AXES:
        for bin_ in {B[r["rel"]][ax] for r in rows}:
            assert count[(ax, bin_)] >= 1, (ax, bin_)


def test_split_never_puts_one_label_in_both():
    rows = fake_rows()
    split = {}
    for r in rows:
        s = S.split_of(r["label_norm"], 0.3)
        assert split.setdefault(r["label_norm"], s) == s


def test_eval_page_keeps_the_feeders_tracking_steps():
    """The evaluation page copies the feeder's track(); if the feeder changes, this fails until both agree."""
    feeder = (ROOT / "avatar-src" / "feeder.js").read_text(encoding="utf-8")
    page = (ROOT / "avatar-src" / "evalpage.js").read_text(encoding="utf-8")
    steps = [
        "const res = rtmw ? await rtmw.detect(work, personBox(poseLm, w, h)) : null;",
        "found = await wilor.detect(work, res ? handHints(res, w, h) : []);",
        "assignByLabel(found, assignHands(poseLm, found))",
        "combine({ res, w, h, poseLm, mpHands: found, leftHand, rightHand, mem, stats })",
        "for (const [side, hand] of [[\"Right\", rightHand], [\"Left\", leftHand]]) if (hand) mem[side] = { lm: hand, age: 0 };",
        "const BATCH = true;",
    ]
    for s in steps[:-1]:
        assert s in feeder, f"feeder.js changed: {s}"
        assert s in page, f"evalpage.js lost: {s}"
    assert steps[-1] in feeder and "batch: true" in page
    assert "pose_landmarker_heavy" in feeder and "pose_landmarker_heavy" in page


def test_python_replica_uses_the_browser_constants():
    hand = (ROOT / "avatar-src" / "handtrack.js").read_text(encoding="utf-8")
    assert "const SMALL = 0.38;" in hand and "const CROP_PX = 384;" in hand
    assert re.search(r"minHandDetectionConfidence: 0\.3", hand) and "now - this.lastAt < 700" in hand
    import track_py as T
    assert T.SMALL == 0.38 and T.CROP_PX == 384


def test_eval_server_serves_only_the_job(tmp_path):
    from fastapi.testclient import TestClient
    import serve
    vid = tmp_path / "a.mp4"
    vid.write_bytes(b"x")
    other = tmp_path / "secret.txt"
    other.write_text("no")
    run = tmp_path / "run"
    run.mkdir()
    (run / "job.json").write_text(json.dumps({"kind": "track", "config": {}, "items": [{"id": "a", "path": str(vid)}]}))
    c = TestClient(serve.make_app(run))
    assert c.get("/api/eval/video", params={"id": "a"}).status_code == 200
    assert c.get("/api/eval/video", params={"id": "secret.txt"}).status_code == 404
    assert c.post("/api/eval/result", params={"id": "zzz"}, content=b"{}").status_code == 404
    assert c.post("/api/eval/result", params={"id": "a"}, content=b"not json").status_code >= 400
    assert c.post("/api/eval/result", params={"id": "a"}, content=b'{"ok": true}').status_code == 200
    assert json.loads((run / "raw" / "a.json").read_text()) == {"ok": True}
    assert c.get("/api/eval/job").json()["items"][0]["done"] is True
    far = TestClient(serve.make_app(run), client=("10.0.0.5", 1234))
    assert far.get("/api/eval/job").status_code == 403


def test_relift_signer_key():
    import relift
    assert relift.signer_key("certh_health/health1_signer3_rep2_x.mp4", "signer") == "signer3"
    assert relift.signer_key("found/Kanw.webm", "signer") == "found"
    assert relift.signer_key("anything", "run") == "all"


def test_subset_exclude_never_picks_an_earlier_video(tmp_path):
    import subprocess, sys as _s
    inv = tmp_path / "inv"
    inv.mkdir()
    (inv / "inventory.jsonl").write_text("\n".join(json.dumps(r) for r in fake_rows(80)), encoding="utf-8")
    (inv / "root.json").write_text(json.dumps({"root": str(tmp_path)}), encoding="utf-8")
    tool = str(ROOT / "tools" / "eval" / "subset.py")
    subprocess.run([_s.executable, tool, str(inv), "--n", "30", "--out", str(tmp_path / "v1.json")], check=True, capture_output=True)
    subprocess.run([_s.executable, tool, str(inv), "--n", "30", "--out", str(tmp_path / "v2.json"),
                    "--exclude", str(tmp_path / "v1.json")], check=True, capture_output=True)
    v1 = {v["id"] for v in json.loads((tmp_path / "v1.json").read_text(encoding="utf-8"))["videos"]}
    v2 = json.loads((tmp_path / "v2.json").read_text(encoding="utf-8"))
    assert v1 and v2["videos"] and not (v1 & {v["id"] for v in v2["videos"]})
    assert v2["excluded_from"] == [str(tmp_path / "v1.json")]


def test_inventory_hashes_files_and_picture_folders(tmp_path):
    (tmp_path / "a.mp4").write_bytes(b"abc")
    d = tmp_path / "seq"
    d.mkdir()
    (d / "0001.jpg").write_bytes(b"x")
    assert I.sha256(tmp_path / "a.mp4") == __import__("hashlib").sha256(b"abc").hexdigest()
    assert len(I.dir_hash(d)) == 64
