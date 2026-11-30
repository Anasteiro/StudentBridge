"""Fast-speech catch-up ladder tests (task 13): verifies zero silent content drops at high WPM."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(ROOT / "tools"))

import fast_speech_eval as fse  # noqa: E402
import matcher  # noqa: E402


def test_fast_speech_escalates_ladder_and_drops_zero_content_words(tmp_path):
    lib_file = tmp_path / "library.json"
    poses = tmp_path / "poses"
    poses.mkdir()
    lib_file.write_text(json.dumps({"signs": [
        {"id": "mathima", "gloss": "ΜΑΘΗΜΑ", "words": ["μάθημα"]},
        {"id": "simera", "gloss": "ΣΗΜΕΡΑ", "words": ["σήμερα"]},
        {"id": "pinakas", "gloss": "ΠΙΝΑΚΑΣ", "words": ["πίνακας", "πίνακες"]},
    ]}), encoding="utf-8")
    for sid in ("mathima", "simera", "pinakas"):
        (poses / f"{sid}.json").write_text(json.dumps({"fps": 25, "frames": [{}] * 25}), encoding="utf-8")
    lib = matcher.SignLibrary(lib_file)

    text = " ".join([
        "Σήμερα στο μάθημα εξηγούμε πολυπλοκότητα αλγορίθμων με πίνακες και κορυφές σε C++ και Python."
    ] * 12)
    results = fse.evaluate_rates(lib, text, rates=(140, 220, 260))
    assert len(results) == 3
    for r in results:
        assert r["dropped_content_pct"] == 0.0
        assert r["signed_pct"] > 0.0
        assert all(seg["visible_pct"] == 100.0 for seg in r["segments"])
    # Under fast 260 WPM speech, the ladder must engage L2 / trim-to-caption and bound worst delay
    fast = results[-1]
    assert fast["levels_pct"][2] + fast["levels_pct"]["trim_caption"] > 0.0
    assert fast["worst_s"] < 25.0
