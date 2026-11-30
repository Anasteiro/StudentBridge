"""Phase 4 tools: importing from the trial copy, and the review queue's pre-filter."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "server"))
sys.path.insert(0, str(ROOT / "tools"))
import lexicon  # noqa: E402
import import_trial  # noqa: E402
import review_queue  # noqa: E402


def _frames(n=20, jump=False, hands=True):
    out = []
    for i in range(n):
        t = [0.1, -0.5 + (3.0 if jump and i == 10 else 0.0) + 0.01 * i, 0.3]
        out.append({"a": {"Right": {"t": t, "e": [0.1, -0.4, 0.1]}},
                    "h": {"Right": [0.0] * 63} if hands else {}})
    return out


def _signs(tmp, name):
    d = tmp / name / "server" / "signs"
    d.mkdir(parents=True)
    (d / "library.json").write_text(json.dumps({"signs": [{"id": "old", "gloss": "ΠΑΛΙΟ", "words": ["παλιό"], "pack": "core"}]}),
                                    encoding="utf-8")
    lexicon.atomic_write_json(lexicon.path_for(d), lexicon.empty())
    return d


def _feeder_version(d, sid, frames, gloss, score=0.8, agree=3):
    clip = {"fps": 25, "frames": frames, "arm_model": {"method": "lift3d-1"}}
    q = {"dataset_score": score, "agreeing_takes": agree, "doubts": [], "doubtful": lexicon.fact(False, "recorded", "t")}
    return lexicon.add_recording(d, sid, clip, {}, q, created_by="feeder",
                                 library_entry={"id": sid, "gloss": gloss, "words": [gloss.lower()], "pack": "dataset"})


def test_import_plan_is_idempotent_and_never_touches_existing(tmp_path):
    trial, here = _signs(tmp_path, "trial"), _signs(tmp_path, "here")
    _feeder_version(trial, "nero", _frames(), "ΝΕΡΟ")
    items = import_trial.plan(trial, here)
    assert len(items) == 1 and not items[0]["already_here"] and items[0]["word_is_new"]
    # import the same way the tool does
    x = items[0]
    clip = json.loads((trial / x["file"]).read_text(encoding="utf-8"))
    clip.pop("id")
    v, created = lexicon.add_recording(here, x["id"], clip, x["provenance"], x["quality"], created_by="import-trial",
                                       library_entry=x["entry"])
    assert created and v["status"] == "pending"
    again = import_trial.plan(trial, here)
    assert again[0]["already_here"]                                     # same motion: never imported twice
    lib = json.loads((here / "library.json").read_text(encoding="utf-8"))["signs"]
    assert {e["id"] for e in lib} == {"old", "nero"}                    # existing entry kept, new one added


def test_review_queue_prefilter(tmp_path):
    d = _signs(tmp_path, "lib")
    _feeder_version(d, "good", _frames(), "ΚΑΛΟ")
    _feeder_version(d, "jumpy", _frames(jump=True), "ΑΛΜΑ")
    _feeder_version(d, "nohands", _frames(hands=False), "ΧΕΡΙΑ")
    _feeder_version(d, "weak", _frames(), "ΑΔΥΝΑΜΟ", score=0.2)
    # a word that already plays: its new version must never be auto-approved
    v, _ = _feeder_version(d, "plays", _frames(), "ΠΑΙΖΕΙ")
    lexicon.review(d, "plays", v["version"], "approve")
    _feeder_version(d, "plays", _frames(n=21), "ΠΑΙΖΕΙ")
    rows = {r["id"]: r for r in review_queue.queue(d)}
    assert rows["good"]["clean"]
    assert not rows["jumpy"]["clean"] and any("jumps" in w for w in rows["jumpy"]["why_not"])
    assert not rows["nohands"]["clean"]
    assert not rows["weak"]["clean"]
    assert not rows["plays"]["clean"] and "word already plays" in rows["plays"]["why_not"][0]
