"""local-first, checked by code (principle 2, docs/PRINCIPLES.md):
a student's whole flow runs with every non-loopback connection and every DNS lookup forbidden, the Uniflix switch
really stops Uniflix, and no lecture text reaches the logs."""
import logging
import socket

import pytest
from fastapi.testclient import TestClient

import app as server_app

LOOPBACK = {"127.0.0.1", "::1", "localhost"}
SECRET = "Η ΜΟΝΑΔΙΚΗ πρόταση της διάλεξης με τον αριθμό 4817 δεν γράφεται ποτέ σε log"
NOTES = (f"# Γράφοι\n\n{SECRET}. Ένας γράφος έχει κορυφές και ακμές, και κάθε δέντρο με n κορυφές έχει "
         "ακριβώς n - 1 ακμές, κάτι που χρησιμοποιούμε συχνά στις αποδείξεις με επαγωγή.\n")
VTT = f"WEBVTT\n\n00:00:01.000 --> 00:00:09.000\n{SECRET}.\n\n00:00:10.000 --> 00:00:19.000\nΚάθε δέντρο έχει n - 1 ακμές.\n"


@pytest.fixture
def offline(monkeypatch):
    """Any attempt to leave the computer is recorded and fails, as with the network cable pulled."""
    tried = []

    def host_of(address):
        return address[0] if isinstance(address, tuple) else str(address)

    real_connect, real_connect_ex, real_gai = socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo

    def connect(self, address):
        if self.family in (socket.AF_INET, socket.AF_INET6) and host_of(address) not in LOOPBACK:
            tried.append(("connect", host_of(address)))
            raise OSError("offline test: network is off")
        return real_connect(self, address)

    def connect_ex(self, address):
        if self.family in (socket.AF_INET, socket.AF_INET6) and host_of(address) not in LOOPBACK:
            tried.append(("connect", host_of(address)))
            return 101                                     # ENETUNREACH
        return real_connect_ex(self, address)

    def getaddrinfo(host, *a, **kw):
        if host is not None and str(host) not in LOOPBACK:
            tried.append(("dns", str(host)))
            raise socket.gaierror("offline test: no DNS")
        return real_gai(host, *a, **kw)

    monkeypatch.setattr(socket.socket, "connect", connect)
    monkeypatch.setattr(socket.socket, "connect_ex", connect_ex)
    monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
    return tried


def _course_with_lesson(c):
    lib = server_app.library
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "OFF1", "Διακριτά Μαθηματικά",
                         "https://eclass.uoa.gr/courses/OFF1/")
    lib.import_file(cid, "eclass_browser", "graphs.md", NOTES.encode(), source_url="https://eclass.uoa.gr/x/1")
    lib.import_file(cid, "eclass_browser", "graphs.vtt", VTT.encode(), source_url="https://eclass.uoa.gr/x/2")
    r = c.post(f"/api/lessons/from-course/{cid}")
    assert r.status_code == 200, r.text
    lid = r.json()["id"] if "id" in r.json() else r.json()["lesson"]["id"]
    return cid, lid


def test_whole_student_flow_works_with_the_network_off(offline, caplog):
    caplog.set_level(logging.DEBUG)
    c = TestClient(server_app.app)
    assert c.put("/api/profile", json={"connections": {"uniflix": False}}).status_code == 200
    for page in ("/", "/library", "/clearnotes", "/settings", "/insights", "/privacy", "/how"):
        assert c.get(page).status_code == 200, page
    cid, lid = _course_with_lesson(c)
    assert c.get(f"/workspace/{lid}").status_code == 200
    content = c.get(f"/api/lessons/{lid}/content")
    assert content.status_code == 200 and "4817" in content.text            # the material is there, locally
    assert c.get(f"/api/library/courses/{cid}/uniflix").json()["candidates"] == []   # switch off: nothing fetched
    assert c.post("/api/adapt/compare", json={"text": NOTES[10:]}).status_code == 200
    ask = c.post(f"/api/lessons/{lid}/ask", json={"question": "Πόσες ακμές έχει ένα δέντρο;"})
    assert ask.status_code == 200 and ask.json()["mode"] == "passages" and ask.json()["citations"], ask.text
    # (model off: the lecture's own passages, found locally)
    assert c.get("/api/status").status_code == 200

    assert offline == [], f"tried to leave the computer: {offline}"
    # Logs carry events, never what the lecture says (privacy + lecturer's content).
    assert "4817" not in caplog.text and "ΜΟΝΑΔΙΚΗ" not in caplog.text
    for f in server_app.settings.data_dir.rglob("*.log"):
        assert "4817" not in f.read_text(encoding="utf-8", errors="replace"), f


def test_guard_really_blocks_the_internet(offline):
    """The test above only means something if the guard works."""
    with pytest.raises(OSError):
        socket.create_connection(("uniflix.uoa.gr", 443), timeout=1)
    assert offline and offline[0][1] == "uniflix.uoa.gr"
