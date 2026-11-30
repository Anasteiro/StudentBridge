"""A page on another site must not change the library or use the feeder through the visitor's browser."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient  # noqa: E402

import app as A  # noqa: E402

c = TestClient(A.app, client=("127.0.0.1", 50000))      # LanLockdown lets only this computer in
EVIL = {"Origin": "https://evil.example"}


def test_origin_rules():
    assert not A.foreign_origin("http://localhost:8001", "x")
    assert not A.foreign_origin("chrome-extension://abcdef", "x")
    assert not A.foreign_origin("https://192.168.1.5:8443", "192.168.1.5:8443")      # the phone page: same origin
    assert A.foreign_origin("https://evil.example", "localhost:8000")
    assert A.foreign_origin("null", "localhost:8000")                                 # sandboxed frame / file


def test_foreign_page_cannot_write_or_use_the_tools():
    assert c.post("/api/feeder/finalize", headers=EVIL).status_code == 403
    assert c.put("/api/poses/hello", json={}, headers=EVIL).status_code == 403
    assert c.get("/api/feeder/progress", headers=EVIL).status_code == 403
    assert c.get("/api/feeder/video", params={"root": "C:/", "rel": "x"}, headers=EVIL).status_code == 403


def test_extension_on_other_sites_and_own_pages_still_work():
    assert c.get("/api/health", headers={"Origin": "https://delos.uoa.gr"}).status_code == 200
    assert c.post("/api/match", json={"text": "γεια"}, headers={"Origin": "https://delos.uoa.gr"}).status_code == 200
    assert c.get("/api/health").status_code == 200
    assert c.get("/api/feeder/progress", headers={"Origin": "http://localhost:8000"}).status_code != 403
