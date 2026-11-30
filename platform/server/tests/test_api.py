import time

from fastapi.testclient import TestClient

import app as server_app

client = TestClient(server_app.app)


def wait(job_id, timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        j = client.get(f"/api/jobs/{job_id}").json()
        if j["state"] in ("done", "error", "cancelled"):
            return j
        time.sleep(0.1)
    raise AssertionError("job did not finish")


def test_status():
    st = client.get("/api/status").json()
    assert st["llm"] == "off" and {p["id"] for p in st["profiles"]} >= {"dyslexia", "adhd", "easy"}


def test_upload_pptx_end_to_end(samples):
    f = samples / "διάλεξη_γράφοι.pptx"
    r = client.post("/api/jobs", data={"profile": "dyslexia"},
                    files={"file": (f.name, f.read_bytes(), "application/octet-stream")})
    assert r.status_code == 200
    j = wait(r.json()["id"])
    assert j["state"] == "done", j
    assert j["checks"] == [] and j["author"] and j["report"]["mode"] == "rules"
    view = client.get(f"/api/jobs/{j['id']}/view")
    assert view.status_code == 200 and "Διακριτά Μαθηματικά" in view.text and '"served": true' in view.text
    dl = client.get(f"/api/jobs/{j['id']}/download")
    assert dl.status_code == 200 and "attachment" in dl.headers["content-disposition"]
    assert '"served": false' in dl.text


def test_pasted_text():
    r = client.post("/api/jobs", data={"profile": "easy", "text": "# Γράφοι\n\nΈνας γράφος έχει κορυφές."})
    j = wait(r.json()["id"])
    assert j["state"] == "done" and j["title"] == "Γράφοι"


def test_rejects_bad_input():
    assert client.post("/api/jobs", data={"profile": "clean"}).status_code == 400
    assert client.post("/api/jobs", data={"profile": "nope", "text": "x"}).status_code == 400
    r = client.post("/api/jobs", data={"profile": "clean"}, files={"file": ("x.exe", b"MZ", "application/octet-stream")})
    assert r.status_code == 400


def test_corrupt_file_reports_error_not_crash():
    r = client.post("/api/jobs", data={"profile": "clean"},
                    files={"file": ("χαλασμένο.pptx", b"not a zip", "application/octet-stream")})
    j = wait(r.json()["id"])
    assert j["state"] == "error" and j["error"]


def test_feedback_and_foreign_origin_blocked():
    assert client.post("/api/feedback", json={"job": "x", "vote": "up", "text": "ok"}).json() == {"ok": True}
    r = client.post("/api/feedback", json={"vote": "up"}, headers={"Origin": "https://evil.example"})
    assert r.status_code == 403


def test_word_corrected_file_and_quality_page(samples):
    f = samples / "διάλεξη_γράφοι.pptx"
    r = client.post("/api/jobs", data={"profile": "easy"}, files={"file": (f.name, f.read_bytes(), "x")})
    j = wait(r.json()["id"])
    assert j["fix"] and j["report"]["before"]["rare_pct"] >= 0
    w = client.get(f"/api/jobs/{j['id']}/docx")
    assert w.status_code == 200 and w.content[:2] == b"PK"
    fx = client.get(f"/api/jobs/{j['id']}/fixed")
    assert fx.status_code == 200 and fx.content[:2] == b"PK" and "%CF%80" in fx.headers["content-disposition"]
    ins = client.get("/api/insights").json()
    assert ins["runs"] >= 1 and "easy" in ins["profiles"]
    assert client.get("/insights").status_code == 200


def test_no_corrected_file_for_text():
    j = wait(client.post("/api/jobs", data={"profile": "clean", "text": "Κείμενο απλό."}).json()["id"])
    assert j["fix"] is None and client.get(f"/api/jobs/{j['id']}/fixed").status_code == 404


def test_ai_features_say_clearly_when_unavailable(monkeypatch):
    # Pretend no voice is installed, so the test gives the same answer on every computer.
    monkeypatch.setattr(server_app.tts, "available", lambda: False)
    assert client.post("/api/explain", json={"text": "α β γ"}).status_code == 503
    assert client.post("/api/tts", json={"text": "Γεια"}).status_code == 503
    j = wait(client.post("/api/jobs", data={"profile": "clean", "text": "Κείμενο."}).json()["id"])
    assert client.post(f"/api/jobs/{j['id']}/audio").status_code == 503


def test_result_from_a_course_file_uses_its_title_and_studentbridge_name():
    """Review: the result page showed the PDF file stem («figures_new») and the old «UniBridge» name."""
    import time as _t
    from fastapi.testclient import TestClient
    import app as server_app
    lib = server_app.library
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "TT1", "Άλγεβρα", "https://eclass.uoa.gr/courses/TT1/")
    res = lib.import_file(cid, "eclass_browser", "figures_new.md", "# x\n\nΚορυφές και ακμές σε έναν γράφο.".encode(),
                          title="Γραμμική Άλγεβρα σε Σχήματα", source_url="https://e/x")
    c = TestClient(server_app.app)
    jid = c.post(f"/api/library/resources/{res['id']}/open", data={"profile": "clean"},
                 headers={"Origin": "http://testserver"}).json()["id"]
    for _ in range(100):
        if c.get(f"/api/jobs/{jid}").json()["state"] in ("done", "error"):
            break
        _t.sleep(0.05)
    html = c.get(f"/api/jobs/{jid}/view").text
    import re as _re
    assert _re.findall(r"<h1>(.*?)</h1>", html)[:1] == ["Γραμμική Άλγεβρα σε Σχήματα"]   # the file name stays only as «Πηγή»
    assert "UniBridge" not in html and "💬" not in html


def test_pages_and_static_files_are_rechecked_by_the_browser():
    """Without a header the browser kept an old sb.css for hours and the owner saw none of the UI update."""
    from fastapi.testclient import TestClient
    import app as server_app
    c = TestClient(server_app.app)
    assert c.get("/static/sb.css").headers.get("cache-control") == "no-cache"
    assert c.get("/library").headers.get("cache-control") == "no-cache"
