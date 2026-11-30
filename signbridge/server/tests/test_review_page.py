"""Smoke tests for /review (Deaf signer review session page, card S12)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient  # noqa: E402

import app as A  # noqa: E402

c = TestClient(A.app, client=("127.0.0.1", 50000))


def test_review_page_serves_accessible_deaf_signer_ui():
    r = c.get("/review")
    assert r.status_code == 200
    assert 'lang="el"' in r.text
    assert "Αυτόματη νοηματική · πρωτότυπο · δεν αντικαθιστά διερμηνέα" in r.text
    assert "Επισκευασμένα αυτόματα — θέλουν έλεγχο από κωφό νοηματιστή" in r.text
    assert 'id="btnExportCsv"' in r.text
    assert 'id="fSigner"' in r.text
    assert "/web/review.bundle.js" in r.text


def test_review_api_surfaces_mechanically_repaired_poses_first(tmp_path):
    import json
    from fastapi import FastAPI
    import lexicon
    import review_api

    signs = tmp_path / "signs"
    poses = signs / "poses"
    poses.mkdir(parents=True)
    (poses / "plain.json").write_text(json.dumps({"id": "plain", "fps": 25, "frames": [{}]}), encoding="utf-8")
    (poses / "repaired_one.json").write_text(json.dumps({
        "id": "repaired_one", "fps": 25, "frames": [{}], "source": "dictasign:gsl_1",
        "repaired": {"tool": "repair_poses-1", "before_verdict": "warn", "before_reasons": ["bones-stretch"], "ops": ["stabilize_bones"]},
    }), encoding="utf-8")
    lx = lexicon.empty()
    lx["signs"] = {
        "plain": {"active_version": 1, "versions": [{"version": 1, "status": "unreviewed", "linguistic": "unverified", "file": "poses/plain.json", "provenance": {}, "quality": {}}]},
        "repaired_one": {"active_version": 1, "versions": [{"version": 1, "status": "unreviewed", "linguistic": "unverified", "file": "poses/repaired_one.json", "provenance": {}, "quality": {}}]},
    }
    (signs / "lexicon.json").write_text(json.dumps(lx), encoding="utf-8")
    prev_dir, prev_lib = review_api._cfg["signs_dir"], review_api._cfg["library"]
    try:
        review_api.setup(signs, type("Lib", (), {"entries": {"plain": {"gloss": "ΑΠΛΟ"}, "repaired_one": {"gloss": "ΩΜΕΓΑ"}}})())
        mini = FastAPI()
        mini.include_router(review_api.router)
        tc = TestClient(mini)
        rows = tc.get("/api/lexicon/signs").json()["rows"]
        assert [r["id"] for r in rows] == ["repaired_one", "plain"]
        assert rows[0]["repaired"]["tool"] == "repair_poses-1"
        only_rep = tc.get("/api/lexicon/signs?repaired=true").json()["rows"]
        assert [r["id"] for r in only_rep] == ["repaired_one"]
        detail = tc.get("/api/lexicon/sign/repaired_one").json()
        assert detail["repaired"]["ops"] == ["stabilize_bones"]
    finally:
        review_api.setup(prev_dir, prev_lib)
