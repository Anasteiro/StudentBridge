"""«Κατέβασε το FacePilot»: the newest local build is offered with its size and checksum; none → an honest 404."""
import hashlib

from fastapi import FastAPI
from fastapi.testclient import TestClient

from unibridge import facepilot_desktop


def client(dist):
    app = FastAPI()
    app.include_router(facepilot_desktop.build_router(dist))
    return TestClient(app)


def test_no_build_says_how_to_make_one(tmp_path):
    c = client(tmp_path / "dist")
    assert c.get("/api/facepilot/desktop").json() == {"available": False, "how": r"facepilot\desktop\build.bat"}
    r = c.get("/api/facepilot/desktop/download")
    assert r.status_code == 404 and "build.bat" in r.json()["detail"]


def test_newest_version_with_checksum_and_unsigned_flag(tmp_path):
    (tmp_path / "FacePilot-win64-0.1.0.zip").write_bytes(b"old")
    (tmp_path / "FacePilot-win64-0.10.0.zip").write_bytes(b"newest")     # numeric, not text order
    (tmp_path / "notes.txt").write_text("x")
    (tmp_path / "FacePilot-win64-latest.zip").write_bytes(b"ignored")     # names outside the pattern never served
    c = client(tmp_path)
    info = c.get("/api/facepilot/desktop").json()
    assert info["available"] and info["version"] == "0.10.0" and info["unsigned"] is True
    assert info["sha256"] == hashlib.sha256(b"newest").hexdigest()
    r = c.get("/api/facepilot/desktop/download")
    assert r.status_code == 200 and r.content == b"newest"
    assert "FacePilot-win64-0.10.0.zip" in r.headers["content-disposition"]
