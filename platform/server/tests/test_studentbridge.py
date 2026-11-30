"""StudentBridge platform layer: content library, connector API, LTI 1.3 tool."""
import json
import time
from urllib.parse import parse_qs, urlparse

import pytest
from fastapi.testclient import TestClient

import app as server_app
from unibridge.library import ImportRefused, Library, safe_name

client = TestClient(server_app.app)
PDF = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF"
EXT = {"Origin": "chrome-extension://abcdefghijklmnop"}


# ---------------- library ----------------
def test_library_dedupes_versions_and_checks(tmp_path):
    lib = Library(tmp_path)
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "DI123", "Γράφοι")
    assert lib.map_course("eclass_browser", "eclass.uoa.gr", "DI123", "Γράφοι 2026") == cid   # CourseMapper
    a = lib.import_file(cid, "eclass_browser", "a.pdf", PDF, source_url="https://e/x.pdf", remote_date="1/1")
    assert a["outcome"] == "new"
    assert lib.import_file(cid, "eclass_browser", "a.pdf", PDF, source_url="https://e/x.pdf")["outcome"] == "same"
    b = lib.import_file(cid, "eclass_browser", "a.pdf", PDF + b" ", source_url="https://e/x.pdf", remote_date="2/1")
    assert b["outcome"] == "updated" and b["id"] == a["id"]
    assert lib.resource(a["id"])["versions"] == 2
    assert lib.status_of(cid, [{"url": "https://e/x.pdf", "date": "2/1", "size": ""},
                               {"url": "https://e/x.pdf", "date": "3/1", "size": ""},
                               {"url": "https://e/new.pdf"}]) == ["same", "changed", "new"]
    with pytest.raises(ImportRefused):
        lib.import_file(cid, "eclass_browser", "evil.pdf", b"MZ\x90\x00 not a pdf")
    with pytest.raises(ImportRefused):
        lib.import_file(cid, "eclass_browser", "run.exe", b"MZ")
    assert safe_name("../../etc/pass wd.PDF") == "pass wd.pdf"
    assert lib.delete_course(cid) and not list((tmp_path / "library").rglob("*.pdf"))


def test_links_are_not_files(tmp_path):
    lib = Library(tmp_path)
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "C", "C")
    r = lib.add_link(cid, "eclass_browser", "Λύσεις", "https://e/blocked.pdf", kind="restricted")
    assert lib.resource_bytes(r["id"]) is None
    assert lib.status_of(cid, [{"url": "https://e/blocked.pdf"}]) == ["same"]


def test_facepilot_download_page_and_shared_route():
    response = client.get("/facepilot/download")
    assert response.status_code == 200
    assert 'lang="el"' in response.text
    assert 'data-page="facepilot-download"' in response.text
    assert "Your Computer. Your Control. Your Face." in response.text
    assert 'data-download-key="windows"' in response.text
    assert 'data-download-key="ubuntu"' in response.text
    assert 'href="/facepilot/download"' in response.text
    assert "/static/fp-download.css" in response.text
    assert "/static/fp-download.js" in response.text

    downloads = client.get("/static/fp-download.js").text
    assert "https://github.com/Anasteiro/StudentBridge/releases/download/facepilot-v1.0/FacePilot-Windows-x64.exe" in downloads
    assert "https://github.com/Anasteiro/StudentBridge/releases/download/facepilot-v1.0/FacePilot-Linux-x86_64.AppImage" in downloads

    shell = client.get("/static/sb-shell.js").text
    assert 'facepilotDownload: "/facepilot/download"' in shell
    assert 'navLink(ROUTES.facepilotDownload, "facepilot-download", "FacePilot")' in shell

    onboarding = client.get("/static/sb-onboarding.js").text
    desktop = client.get("/static/fp-desktop.js").text
    assert "SB.routes.facepilotDownload" in onboarding
    assert "SB.routes.facepilotDownload" in desktop
    assert "/api/facepilot/desktop/download" not in desktop
    assert "/settings#fp-desktop" not in onboarding


# ---------------- connector API ----------------
def pair():
    code = client.post("/api/connect/code").json()["code"]
    return client.post("/api/connect/pair", json={"code": code}, headers=EXT).json()["token"]


def test_connector_needs_pairing_and_cannot_read_library():
    assert client.post("/api/connect/eclass/status", json={"institution": "eclass.uoa.gr", "courses": []},
                       headers=EXT).status_code == 401
    assert client.get("/api/library", headers=EXT).status_code == 403
    assert client.post("/api/connect/code", headers=EXT).status_code == 403
    assert client.post("/api/connect/code", headers={"Origin": "https://evil.example"}).status_code == 403
    assert client.post("/api/connect/pair", json={"code": "NOPE1234"}, headers=EXT).status_code == 400


def test_connector_import_then_status_then_revoke():
    tok = pair()
    h = EXT | {"Authorization": "Bearer " + tok}
    meta = {"institution": "eclass.uoa.gr", "course_code": "DI777", "course_title": "Αλγόριθμοι",
            "title": "Ύλη", "filename": "syllabus.pdf", "url": "https://eclass.uoa.gr/modules/document/file.php/DI777/s.pdf",
            "section": "Έγγραφα", "date": "01/11/2026", "size": "1 KB"}
    r = client.post("/api/connect/eclass/import", data={"meta": json.dumps(meta)},
                    files={"file": ("syllabus.pdf", PDF, "application/pdf")}, headers=h)
    assert r.status_code == 200 and r.json()["outcome"] == "new", r.text
    st = client.post("/api/connect/eclass/status", headers=h, json={"institution": "eclass.uoa.gr", "courses": [
        {"code": "DI777", "items": [{"url": meta["url"], "date": "01/11/2026", "size": "1 KB"},
                                    {"url": meta["url"], "date": "02/11/2026", "size": "1 KB"}]}]}).json()
    assert st["courses"][0]["items"] == ["same", "changed"]
    bad = client.post("/api/connect/eclass/import", data={"meta": json.dumps(meta | {"institution": "x/y"})},
                      files={"file": ("a.pdf", PDF)}, headers=h)
    assert bad.status_code == 400
    lib = client.get("/api/library").json()
    c = next(c for c in lib["courses"] if c["external_id"] == "DI777")
    item = client.get(f"/api/library/courses/{c['id']}").json()["items"][0]
    assert item["source"] == "eclass_browser" and item["section"] == "Έγγραφα" and "path" not in item
    assert client.get(f"/api/library/resources/{item['id']}/file").content == PDF
    assert client.post("/api/connect/revoke").json()["revoked"] >= 1
    assert client.get("/api/connect/ping", headers=h).status_code == 401


def test_demo_upload_and_open_with_clearnotes():
    assert client.post("/api/library/demo").json()["courses"] == 2
    lib = client.get("/api/library").json()["courses"]
    demo = next(c for c in lib if c["external_id"] == "DEMO-GRAPH")
    items = client.get(f"/api/library/courses/{demo['id']}").json()["items"]
    pptx = next(i for i in items if i["filename"].endswith(".pptx"))
    job = client.post(f"/api/library/resources/{pptx['id']}/open", data={"profile": "dyslexia"}).json()["id"]
    end = time.time() + 30
    while time.time() < end and client.get(f"/api/jobs/{job}").json()["state"] not in ("done", "error"):
        time.sleep(0.1)
    assert client.get(f"/api/jobs/{job}").json()["state"] == "done"
    up = client.post("/api/library/upload", data={"course": "Οι σημειώσεις μου"},
                     files={"file": ("n.md", "# Τίτλος\n\nΚείμενο.".encode())})
    assert up.status_code == 200 and up.json()["outcome"] == "new"
    assert client.post("/api/library/upload", files={"file": ("x.exe", b"MZ")}).status_code == 400


# ---------------- LTI 1.3 ----------------
@pytest.fixture
def platform():
    from mock_lti_platform import MockPlatform
    p = MockPlatform()
    (server_app.settings.data_dir / "lti_platforms.json").write_text(json.dumps([p.registration()]), encoding="utf-8")
    return p


def start_login(p):
    c = TestClient(server_app.app, follow_redirects=False)
    r = c.get("/lti/login", params={"iss": p.issuer, "login_hint": "x", "client_id": p.client_id})
    assert r.status_code == 302, r.text
    q = parse_qs(urlparse(r.headers["location"]).query)
    assert q["response_mode"] == ["form_post"] and q["scope"] == ["openid"]
    return c, q["state"][0], q["nonce"][0]


def test_lti_launch_opens_the_course(platform):
    c, state, nonce = start_login(platform)
    r = c.post("/lti/launch", data={"id_token": platform.id_token(nonce), "state": state},
               headers={"Origin": "https://eclass.mock"})
    assert r.status_code == 303, r.text
    assert r.headers["location"].startswith("/library?course=")
    me = c.get("/api/me").json()
    assert me["lti"] and me["name"] == "Φοιτητής Δοκιμής" and "Learner" in me["roles"]
    lib = client.get("/api/library").json()["courses"]
    assert any(x["source"] == "lti" and x["external_id"] == "DI123" for x in lib)
    # the same token cannot be replayed
    c2, state2, _ = start_login(platform)
    assert c2.post("/lti/launch", data={"id_token": platform.id_token(nonce), "state": state2}).status_code == 401


@pytest.mark.parametrize("bad", ["signature", "audience", "state", "deployment", "expired", "version"])
def test_lti_rejects_bad_launches(platform, bad):
    from mock_lti_platform import MockPlatform
    c, state, nonce = start_login(platform)
    tok = {
        "signature": lambda: MockPlatform(issuer=platform.issuer, client_id=platform.client_id).id_token(nonce),
        "audience": lambda: platform.id_token(nonce, aud="someone-else"),
        "state": lambda: platform.id_token(nonce),
        "deployment": lambda: platform.id_token(nonce, **{"https://purl.imsglobal.org/spec/lti/claim/deployment_id": "9"}),
        "expired": lambda: platform.id_token(nonce, exp=int(time.time()) - 120, iat=int(time.time()) - 400),
        "version": lambda: platform.id_token(nonce, **{"https://purl.imsglobal.org/spec/lti/claim/version": "1.1"}),
    }[bad]()
    r = c.post("/lti/launch", data={"id_token": tok, "state": "wrong" if bad == "state" else state})
    assert r.status_code == 401


def test_lti_unknown_platform_refused(platform):
    c = TestClient(server_app.app, follow_redirects=False)
    assert c.get("/lti/login", params={"iss": "https://unknown", "login_hint": "x"}).status_code == 400


def test_scanned_course_with_no_material_still_becomes_a_course():
    """Owner bug: a chosen eClass course with no files (or none picked) never appeared in the platform,
    because a course was only created by the first imported file. Scanning a course the student chose creates it."""
    tok = pair()
    h = EXT | {"Authorization": "Bearer " + tok}
    st = client.post("/api/connect/eclass/status", headers=h, json={"institution": "eclass.uoa.gr", "courses": [
        {"code": "EMPTY42", "title": "Μάθημα χωρίς υλικό", "url": "https://eclass.uoa.gr/courses/EMPTY42/",
         "items": []}]}).json()
    assert st["courses"][0]["known"] is False          # it was not there before this scan
    c = [c for c in client.get("/api/library").json()["courses"] if c["external_id"] == "EMPTY42"]
    assert len(c) == 1 and c[0]["title"] == "Μάθημα χωρίς υλικό" and c[0]["resources"] == 0
    client.post("/api/connect/eclass/status", headers=h, json={"institution": "eclass.uoa.gr", "courses": [
        {"code": "EMPTY42", "title": "Μάθημα χωρίς υλικό", "items": []}]})
    assert sum(c["external_id"] == "EMPTY42" for c in client.get("/api/library").json()["courses"]) == 1  # no dupes
