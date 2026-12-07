"""The Uniflix API end to end, with the fake Uniflix pages and a fake SignBridge."""
import os
import sys

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from unibridge import uniflix as U
from unibridge import uniflix_api
from unibridge.lessons import LessonStore
from unibridge.library import Library
from unibridge.profile_store import ProfileStore

sys.path.insert(0, os.path.dirname(__file__))
from test_uniflix import FakeNet  # noqa: E402

DIT = "6973d135dac3b95f9358c5f7"


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(U, "MIN_GAP", 0)
    lib = Library(tmp_path)
    lessons = LessonStore(tmp_path / "lessons.json")
    prof = ProfileStore(tmp_path / "profile.json")
    net = FakeNet()
    fx = U.Fetcher(tmp_path / "cache", enabled=lambda: prof.get()["connections"]["uniflix"], opener=net)
    app = FastAPI()
    app.include_router(uniflix_api.build_router(lib, lessons, prof, tmp_path, fetcher=fx))
    return {"c": TestClient(app), "lib": lib, "lessons": lessons, "prof": prof, "net": net}


def course(lib, code, title, instructors=(), links=()):
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", code, title, f"https://eclass.uoa.gr/courses/{code}/")
    lib.set_course_meta("eclass_browser", "eclass.uoa.gr", code, instructors=list(instructors), links=list(links))
    lib.import_file(cid, "eclass_browser", "notes.md", "# Γράφοι\n\nΚορυφές και ακμές.".encode(), source_url="x")
    return cid


def test_strong_match_links_by_itself_and_lists_lectures(env):
    cid = course(env["lib"], "K04", "K04 Εισαγωγή στον Προγραμματισμό (2026)",
                 ["Θανάσης Αυγερινός", "Παναγιώτης Σταματόπουλος"])
    r = env["c"].get(f"/api/library/courses/{cid}/uniflix").json()
    assert r["link"]["id"] == "6973d135dac3b95f9358c612" and r["link"]["how"] == "match"
    lecs = env["c"].get(f"/api/library/courses/{cid}/lectures").json()
    assert len(lecs["lectures"]) == 3 and all(x["mine"] for x in lecs["lectures"]) and lecs["sections"]
    n = len(env["net"].calls)
    env["c"].get(f"/api/library/courses/{cid}/uniflix")
    assert len(env["net"].calls) == n           # linked: no more requests


def test_parallel_sections_and_department(env):
    cid = course(env["lib"], "K03", "K03 Γραμμική Άλγεβρα", ["Νάκος Βασίλειος"])
    r = env["c"].get(f"/api/library/courses/{cid}/uniflix").json()
    assert r["link"]["id"] == DIT
    lecs = env["c"].get(f"/api/library/courses/{cid}/lectures").json()["lectures"]
    assert [x["lecturers"][0] for x in lecs if x["mine"]] == ["Νάκος Βασίλειος"]


def test_weak_match_waits_for_the_student(env):
    cid = course(env["lib"], "X1", "Γραμμική Άλγεβρα")
    r = env["c"].get(f"/api/library/courses/{cid}/uniflix").json()
    assert r["link"] is None and len(r["candidates"]) >= 2
    assert env["c"].get(f"/api/library/courses/{cid}/lectures").status_code == 404
    bad = env["c"].put(f"/api/library/courses/{cid}/uniflix", json={"url": "https://evil.example/?c=" + DIT})
    assert bad.status_code == 400
    ok = env["c"].put(f"/api/library/courses/{cid}/uniflix",
                      json={"url": f"https://uniflix.uoa.gr/vod/search?c={DIT}"}).json()
    assert ok["id"] == DIT and ok["how"] == "student"
    env["c"].delete(f"/api/library/courses/{cid}/uniflix")
    assert env["c"].get(f"/api/library/courses/{cid}/uniflix").json()["link"]["how"] == "none"


def test_switched_off(env):
    env["prof"].update({"connections": {"uniflix": False}})
    cid = course(env["lib"], "K04", "Εισαγωγή στον Προγραμματισμό", ["Θανάσης Αυγερινός"])
    r = env["c"].get(f"/api/library/courses/{cid}/uniflix").json()
    assert r["enabled"] is False and r["candidates"] == [] and env["net"].calls == []


def test_library_keeps_course_facts(env):
    lib = env["lib"]
    lib.set_course_meta("eclass_browser", "eclass.uoa.gr", "K09", instructors=["Α Β", "", "Γ Δ"], links=["u"])
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "K09", "t")
    assert lib.course_meta(cid) == {"instructors": ["Α Β", "Γ Δ"], "links": ["u"], "uniflix": None}
    lib.set_uniflix(cid, {"id": "x"})
    lib.set_course_meta("eclass_browser", "eclass.uoa.gr", "K09", instructors=["Α Β"], links=[])
    assert lib.course_meta(cid)["uniflix"] == {"id": "x"}          # a new scan keeps the student's link


def test_open_lecture_and_make_captions(env, monkeypatch):
    cid = course(env["lib"], "K04", "K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός"])
    env["c"].get(f"/api/library/courses/{cid}/uniflix")
    vid = "6af6d3fcdcc976a7bf982912"
    lesson = env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()
    assert lesson["video"]["kind"] == "uniflix" and lesson["video"]["src"].endswith(".mp4")
    assert lesson["title"] == "Εισαγωγή στον Προγραμματισμό (μέρος 2)" and lesson["material_resource_ids"]
    assert env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()["id"] == lesson["id"]

    calls = []

    def fake_local(url, method="GET", body=None, timeout=5.0):
        calls.append((method, url, body))
        if method == "POST":
            return {"id": "j1", "state": "queued", "progress": 0, "label": ""}
        return {"id": "j1", "state": "done", "progress": 1.0, "label": "", "model": "fake",
                "vtt": "WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nΓεια σας\n"}
    monkeypatch.setattr(uniflix_api, "_local", fake_local)
    assert env["c"].post(f"/api/lessons/{lesson['id']}/captions").json()["state"] == "queued"
    assert calls[0][2]["url"].endswith(".mp4") and "Αυγερινός" in calls[0][2]["prompt"]
    assert env["c"].get(f"/api/lessons/{lesson['id']}/captions").json()["state"] == "done"
    x = env["lessons"].get(lesson["id"])
    assert x["captions_resource_id"] and x["captions_auto"] is True
    lecs = env["c"].get(f"/api/library/courses/{cid}/lectures").json()["lectures"]
    assert next(l for l in lecs if l["id"] == vid)["captions"] == "ready"


def test_extension_cannot_use_it(env):
    cid = course(env["lib"], "K04", "Εισαγωγή στον Προγραμματισμό")
    r = env["c"].get(f"/api/library/courses/{cid}/uniflix", headers={"Origin": "chrome-extension://abc"})
    assert r.status_code == 403


def test_expired_video_address_is_read_again_and_weekday_title_fixed(env):
    """Uniflix addresses are signed and expire (~1.5 h): an old lesson gets a fresh one when it is opened again."""
    cid = course(env["lib"], "K04", "K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός"])
    env["c"].get(f"/api/library/courses/{cid}/uniflix")
    vid = "6af6d3fcdcc976a7bf982912"
    old = env["lessons"].create(title="Πέμ (μέρος 2)", course_id=cid, extra={"uniflix_id": vid, "part": 2},
                                video={"kind": "uniflix", "url": U.BASE + "/vod/player?id=" + vid,
                                       "src": "https://uniflix.uoa.gr/files/old.mp4?ts=1&e=1"})
    fresh = env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()
    assert fresh["id"] == old["id"]
    assert fresh["video"]["src"].endswith(".mp4") and "old.mp4" not in fresh["video"]["src"]
    assert not fresh["title"].startswith("Πέμ") and fresh["title"].endswith("(μέρος 2)")


def test_refresh_never_fails_when_switched_off(env):
    cid = course(env["lib"], "K04", "Εισαγωγή στον Προγραμματισμό")
    x = env["lessons"].create(title="Μάθημα", course_id=cid, extra={"uniflix_id": "6af6d3fcdcc976a7bf982912"},
                              video={"kind": "uniflix", "url": U.BASE + "/vod/player?id=6af6d3fcdcc976a7bf982912",
                                     "src": "https://uniflix.uoa.gr/files/old.mp4"})
    env["prof"].update({"connections": {"uniflix": False}})
    r = env["c"].post(f"/api/uniflix/lectures/6af6d3fcdcc976a7bf982912/open?course_id={cid}")
    assert r.status_code == 200 and r.json()["video"]["src"].endswith("old.mp4") and env["net"].calls == []


def test_lesson_from_an_older_parser_gets_its_lecturer_back(env):
    """Lessons created before lecturers were read showed no lecturer; demo_check flagged it. Opening the
    lesson again fills the missing facts from the (cached) lecture list, never overwriting what is there."""
    cid = course(env["lib"], "K04", "K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός"])
    env["c"].get(f"/api/library/courses/{cid}/uniflix")
    vid = "6af6d3fcdcc976a7bf982912"
    old = env["lessons"].create(title="Εισαγωγή στον Προγραμματισμό (μέρος 2)", course_id=cid,
                                extra={"uniflix_id": vid, "part": 2, "lecturers": []},
                                video={"kind": "uniflix", "url": U.BASE + "/vod/player?id=" + vid,
                                       "src": "https://uniflix.uoa.gr/files/ok.mp4", "expires": 4102444800})
    fresh = env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()
    assert fresh["id"] == old["id"] and fresh["lecturers"] and fresh["date"]
    assert fresh["title"] == "Εισαγωγή στον Προγραμματισμό (μέρος 2)"            # the title is not touched
    n = len(env["net"].calls)
    assert env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()["lecturers"] == fresh["lecturers"]
    assert len(env["net"].calls) == n                                        # filled once: no more requests


def test_progressive_cues_returned_while_captioning_in_progress(env, monkeypatch):
    cid = course(env["lib"], "K04", "K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός"])
    env["c"].get(f"/api/library/courses/{cid}/uniflix")
    vid = "6af6d3fcdcc976a7bf982912"
    lesson = env["c"].post(f"/api/uniflix/lectures/{vid}/open?course_id={cid}").json()

    def fake_local(url, method="GET", body=None, timeout=5.0):
        if method == "POST":
            return {"id": "j2", "state": "queued", "progress": 0, "label": ""}
        return {"id": "j2", "state": "speech", "progress": 0.4, "label": "Αναγνώριση ομιλίας…", "duration": 600.0,
                "cues": [{"start": 1.0, "end": 3.5, "text": "Καλημέρα σας"}]}
    monkeypatch.setattr(uniflix_api, "_local", fake_local)
    assert env["c"].post(f"/api/lessons/{lesson['id']}/captions").json()["state"] == "queued"
    mid = env["c"].get(f"/api/lessons/{lesson['id']}/captions").json()
    assert mid["state"] == "speech" and mid["progress"] == 0.4
    assert mid["cues"] == [{"start": 1.0, "end": 3.5, "text": "Καλημέρα σας"}]
