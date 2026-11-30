"""Phase 1 end to end: the quality gate in the matcher, the recorder, the importer, recovery, backups and the API."""
import argparse
import importlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "tools"))
import lexicon as L  # noqa: E402
import lexicon_migrate as M  # noqa: E402
import matcher  # noqa: E402

FR = [{"b": {}, "h": {}}] * 10


def make_project(entries, poses):
    root = Path(tempfile.mkdtemp())
    signs = root / "server" / "signs"
    (signs / "poses").mkdir(parents=True)
    (signs / "clips").mkdir()
    shutil.copytree(HERE.parent / "signs" / "meta", signs / "meta")
    (signs / "library.json").write_text(json.dumps({"signs": entries}, ensure_ascii=False), encoding="utf-8")
    for k, v in poses.items():
        (signs / "poses" / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
    return root, signs


ENTRIES = [
    {"id": "do", "gloss": "ΚΑΝΩ", "words": ["κάνω"], "pack": "core"},
    {"id": "big", "gloss": "ΜΕΓΑΛΟ", "words": ["μεγάλος", "μεγάλο"], "pack": "core"},
    {"id": "hello", "gloss": "ΓΕΙΑ", "words": ["γεια"], "pack": "core"},
]
POSES = {
    "do": {"id": "do", "source": "dataset:do/kanw.webm", "created": "feeder", "fps": 25, "frames": FR,
           "takes": 1, "agreeing_takes": 1, "dataset_score": 0.98},
    "hello": {"id": "hello", "source": "dictasign:gsl_1", "dataset": "SignAvatars / Dicta-Sign (non-commercial research)",
              "hamnosys": "hamflathand", "video": "https://example.org/1.mp4", "fps": 25, "frames": FR},
    "ds-84": {"id": "ds-84", "gloss": "ΜΕΓΑΛΟΣ", "source": "dictasign:gsl_84", "fps": 25, "frames": FR * 2},
    "letter-alpha": {"id": "letter-alpha", "fps": 25, "frames": FR},
}


@pytest.fixture
def project(monkeypatch):
    root, signs = make_project(ENTRIES, POSES)
    monkeypatch.setattr(matcher, "POSES_DIR", signs / "poses")
    monkeypatch.setattr(matcher, "CLIPS_DIR", signs / "clips")
    yield root, signs
    shutil.rmtree(root, ignore_errors=True)


def migrate(signs):
    mig = importlib.import_module("migrate_lexicon")
    return mig.migrate(signs, apply=True, say=lambda *_: None)


def library(signs):
    return matcher.SignLibrary(signs / "library.json")


def tokens(lib, text):
    return [t for t in lib.match(text) if t["type"] == "sign"]


def test_migration_keeps_every_playable_sign_and_marks_it_unreviewed(project):
    root, signs = project
    before = {i: (e["pose"], e["clip"]) for i, e in library(signs).entries.items()}
    data, backup = migrate(signs)
    assert backup and (root / "server" / "backups" / backup / "library.json").exists()
    after_lib = library(signs)
    assert {i: (e["pose"], e["clip"]) for i, e in after_lib.entries.items()} == before   # same media, same URLs
    lx = L.load(signs)
    assert L.sign_status(lx["signs"]["do"]) == "unreviewed" and L.sign_status(lx["signs"]["hello"]) == "unreviewed"
    assert L.sign_status(lx["signs"]["big"]) == "no_recording"
    assert all(v["linguistic"] == "unverified" for r in lx["signs"].values() for v in r["versions"])
    # facts vs inferences vs unknowns
    hp = lx["signs"]["hello"]["versions"][0]["provenance"]
    assert hp["video"]["basis"] == "recorded" and hp["licence"]["basis"] == "inferred"
    dp = lx["signs"]["do"]["versions"][0]["provenance"]
    assert dp["licence"] == {"value": None, "basis": "unknown"} and dp["source_ref"]["basis"] == "recorded"
    # the orphan is listed with its recovery candidate, but attached to nothing
    o = lx["orphans"]["poses/ds-84.json"]
    assert o["attached"] is False and o["recovery"]["to"] == "big" and o["recovery"]["status"] == "approved"
    assert L.check(signs, set(after_lib.entries)) == []
    with pytest.raises(SystemExit):                                # never twice
        migrate(signs)


def test_pending_rejected_and_unregistered_recordings_never_play(project):
    root, signs = project
    migrate(signs)
    v, _ = L.add_recording(signs, "big", {"fps": 25, "frames": FR * 3}, {}, created_by="test")
    lib = library(signs)
    assert lib.entries["big"]["pose"] is None and lib.entries["big"]["blocked"]       # pending: spelled
    assert all(t["pose"] is None for t in tokens(lib, "μεγάλο"))
    L.review(signs, "big", v["version"], "approve")
    lib = library(signs)
    assert lib.entries["big"]["pose"] == "/poses/big.v1.json"                         # approved: plays
    L.review(signs, "do", 1, "reject")
    lib = library(signs)
    assert lib.entries["do"]["pose"] is None and lib.entries["do"]["blocked"]         # rejected: never plays
    assert all(t["pose"] is None for t in tokens(lib, "κάνω"))
    (signs / "poses" / "sneaky.json").write_text(json.dumps({"frames": FR}), encoding="utf-8")
    assert "sneaky" not in library(signs).entries                                      # not an entry, not played
    letters = [t for t in library(signs).match("ξψ") if t["type"] == "spell"]
    assert letters                                                                     # fingerspelling unaffected


def test_rolling_back_restores_the_old_behaviour(project):
    root, signs = project
    migrate(signs)
    L.review(signs, "do", 1, "reject")
    mig = importlib.import_module("migrate_lexicon")
    mig.rollback(signs, say=lambda *_: None)
    assert library(signs).entries["do"]["pose"] == "/poses/do.json"


def test_the_language_model_is_never_offered_a_blocked_sign(project):
    import glossify
    root, signs = project
    migrate(signs)
    L.review(signs, "hello", 1, "reject")
    lib = library(signs)
    assert "ΓΕΙΑ" not in glossify.vocabulary(lib) and "ΚΑΝΩ" in glossify.vocabulary(lib)
    assert "ΜΕΓΑΛΟ" in glossify.vocabulary(lib)            # no recording at all: offered as before (spelled)
    assert "ΓΕΙΑ" not in glossify.by_gloss(lib)


def test_recovery_adds_pending_versions_and_can_be_undone(project):
    import recover_orphans as R
    root, signs = project
    migrate(signs)
    mapping = root / "map.json"
    mapping.write_text(json.dumps({"mappings": [{"from": "ds-84", "to": "big", "status": "approved", "evidence": "x"}]}))
    assert [a for _, a, _ in R.plan(str(root), str(mapping))] == ["copy"]
    R.apply(str(root), str(mapping), say=lambda *_: None)
    lx = L.load(signs)
    v = lx["signs"]["big"]["versions"][0]
    assert v["status"] == "pending" and v["provenance"]["recovered_from"]["value"] == "ds-84"
    assert (signs / "poses" / "ds-84.json").exists() and library(signs).entries["big"]["pose"] is None
    assert lx["orphans"]["poses/ds-84.json"]["recovery"]["applied"]["version"] == v["version"]
    assert [a for _, a, _ in R.plan(str(root), str(mapping))] == ["skip"]   # not twice
    import audit_library
    r = audit_library.audit(str(signs), str(signs / "meta" / "lecture_plan.json"))
    o = next(o for o in r["orphans"] if o["file"] == "poses/ds-84.json")
    assert o["finding"].startswith("copied to big") and r["counts"]["awaiting_review"] == 1
    assert R.undo(str(root), str(mapping), say=lambda *_: None) == 1
    assert L.load(signs)["signs"]["big"]["versions"][0]["status"] == "rejected"


def test_backups_include_the_lexicon(project):
    import backup_signs
    root, signs = project
    migrate(signs)
    name, _ = backup_signs.save(str(root), "t")
    assert (root / "server" / "backups" / name / "lexicon.json").exists()
    L.review(signs, "do", 1, "reject")
    backup_signs.restore(str(root), name)
    assert L.sign_status(L.load(signs)["signs"]["do"]) == "unreviewed"


def test_recorder_saves_become_pending_and_unknown_ids_are_refused(project, monkeypatch):
    from fastapi.testclient import TestClient
    root, signs = project
    migrate(signs)
    app = importlib.import_module("app")
    monkeypatch.setattr(app, "POSES_DIR", signs / "poses")
    lib = library(signs)
    monkeypatch.setattr(app, "library", lib)
    app.review_api.setup(signs, lib)
    c = TestClient(app.app, client=("127.0.0.1", 50000))
    r = c.put("/api/poses/do", json={"frames": FR * 4, "fps": 25, "source": "webcam", "created": "2026-11-16"})
    assert r.status_code == 200 and r.json()["status"] == "pending" and r.json()["version"] == 2
    assert app.library.entries["do"]["pose"] == "/poses/do.json"            # v1 keeps playing
    assert c.put("/api/poses/Kanw", json={"frames": FR}).status_code == 400  # would never play: refused
    # review through the API
    s = c.get("/api/lexicon/sign/do").json()
    assert s["linguistic_note"].startswith("Technical approval only")
    r = c.post("/api/lexicon/sign/do/review", json={"version": 2, "action": "approve", "note": "cleaner"})
    assert r.json()["plays"] == "poses/do.v2.json" and app.library.entries["do"]["pose"] == "/poses/do.v2.json"
    rows = c.get("/api/lexicon/signs", params={"status": "approved"}).json()["rows"]
    assert [x["id"] for x in rows] == ["do"] and rows[0]["linguistic"] == "unverified"
    assert c.get("/api/lexicon/check").json()["errors"] == 0
    assert c.post("/api/lexicon/sign/do/review", json={"version": 2, "action": "verify_linguistics"}).status_code == 400


def test_importer_adds_pending_versions_and_never_overwrites(project, monkeypatch):
    import smplx_import as si
    root, signs = project
    migrate(signs)
    monkeypatch.setattr(si, "BASE", signs.parent)
    monkeypatch.setattr(si, "LIBRARY", signs / "library.json")
    monkeypatch.setattr(si, "POSES", signs / "poses")
    pk = root / "pkls"
    pk.mkdir()
    for k in ("gsl_1", "gsl_500"):
        (pk / f"{k}.pkl").write_bytes(b"x")
    meta = root / "meta.json"
    meta.write_text(json.dumps({"gsl_1": {"gloss": "ΓΕΙΑ"}, "gsl_500": {"gloss": "ΝΕΟ"}}, ensure_ascii=False), encoding="utf-8")

    def fake_convert(pkl, info, fps):
        return {"fps": fps, "frames": FR * (5 if "500" in pkl.name else 7), "gloss": info["gloss"],
                "source": f"dictasign:{pkl.stem}", "dataset": "SignAvatars / Dicta-Sign (non-commercial research)",
                "importer": si.IMPORT_VERSION, "created": "smplx_import"}

    monkeypatch.setattr(si, "convert", fake_convert)
    hello_before = (signs / "poses" / "hello.json").read_bytes()
    args = argparse.Namespace(pkl_dir=str(pk), meta=str(meta), fps=25, only="", limit=0, overwrite=True, dry_run=False)
    si.run(args, say=lambda *_: None)
    lx = L.load(signs)
    assert (signs / "poses" / "hello.json").read_bytes() == hello_before                 # --overwrite ignored
    assert [v["status"] for v in lx["signs"]["hello"]["versions"]] == ["unreviewed", "pending"]
    assert lx["signs"]["ds-500"]["versions"][0]["status"] == "pending"
    lib_ids = [e["id"] for e in json.loads((signs / "library.json").read_text(encoding="utf-8"))["signs"]]
    assert "ds-500" in lib_ids and lib_ids.count("ds-500") == 1
    si.run(args, say=lambda *_: None)                                                     # again: no new versions
    assert len(L.load(signs)["signs"]["hello"]["versions"]) == 2
    assert si.refresh_if_stale(say=lambda *_: None) is False                              # no silent re-imports
