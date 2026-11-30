"""«Διαγραφή όλων των δεδομένων μου»: everything personal goes; only StudentBridge's own page can ask."""
from fastapi.testclient import TestClient

import app as server_app
from unibridge import erase

c = TestClient(server_app.app)
SAME = {"Origin": "http://testserver"}


def test_refuses_other_origins_and_missing_confirmation():
    assert c.post("/api/me/erase", json={"confirm": erase.CONFIRM}).status_code == 403              # no origin
    assert c.post("/api/me/erase", json={"confirm": erase.CONFIRM},
                  headers={"Origin": "http://localhost:3000"}).status_code == 403                    # other local site
    assert c.post("/api/me/erase", json={"confirm": erase.CONFIRM},
                  headers={"Origin": "chrome-extension://abc"}).status_code == 403
    assert c.post("/api/me/erase", json={"confirm": "ναι"}, headers=SAME).status_code == 400


def test_erases_library_lessons_profile_cache_and_logs():
    lib, data = server_app.library, server_app.settings.data_dir
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "E1", "Μάθημα", "https://eclass.uoa.gr/courses/E1/")
    lib.import_file(cid, "eclass_browser", "notes.md", "# Γράφοι\n\nΚορυφές.".encode(), source_url="https://e/1")
    server_app.LESSONS.create(title="t", course_id=cid)
    server_app.PROFILE.update({"needs": ["dyslexia"], "theme": "dark"})
    server_app.cache.put("k", "v")
    (data / "feedback.jsonl").write_text('{"vote":"up"}\n', encoding="utf-8")
    (data / "blocks_cache").mkdir(exist_ok=True)
    r = c.post("/api/me/erase", json={"confirm": erase.CONFIRM}, headers=SAME)
    assert r.status_code == 200 and r.json()["erased"]["courses"] >= 1
    assert lib.courses() == [] and server_app.LESSONS.all() == []
    assert server_app.PROFILE.get()["needs"] == [] and server_app.PROFILE.get()["theme"] == "auto"
    assert server_app.cache.get("k") is None
    assert not (data / "feedback.jsonl").exists() and not (data / "blocks_cache").exists()
