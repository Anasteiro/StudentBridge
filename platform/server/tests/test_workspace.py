"""Shared profile, lessons, caption alignment, the new pages and FacePilot's static files."""
from fastapi.testclient import TestClient

import app as server_app
from unibridge.lessons import align, content_words, parse_cues
from unibridge.profile_store import clean, merge

client = TestClient(server_app.app)
EXT = {"Origin": "chrome-extension://abcdefghijklmnop"}

VTT = """WEBVTT

00:00:01.000 --> 00:00:04.000
Καλημέρα σε όλους, σήμερα μιλάμε για γράφους.

00:00:04.000 --> 00:00:08.500
Ένας γράφος έχει κορυφές και ακμές.

00:00:08.500 --> 00:00:08.900
Ένας γράφος έχει κορυφές και ακμές.

1:00:10.000 --> 1:00:14,000
Το δέντρο είναι συνεκτικός γράφος χωρίς κύκλους.
"""


# ------------------------------------------------------------------------------------------------ profile

def test_profile_clean_drops_junk_and_clamps():
    p = clean({"theme": "neon", "font_scale": 9, "needs": ["deaf", "deaf", "hacker"], "evil": 1,
               "sign": {"speed": "fast", "enabled": "yes"}, "facepilot": {"dwell_ms": 10, "select": "dwell"}})
    assert p["theme"] == "auto" and p["font_scale"] == 2.0 and p["needs"] == ["deaf"] and "evil" not in p
    assert p["sign"] == {"enabled": False, "speed": 1.0, "show_spelled": True, "avatar": ""}
    assert p["facepilot"]["dwell_ms"] == 400 and p["facepilot"]["select"] == "dwell"
    assert clean(None) == clean({}) and clean({"font_scale": float("nan")})["font_scale"] == 1.0


def test_profile_merge_is_deep():
    base = clean({"sign": {"enabled": True, "speed": 1.4}})
    out = merge(base, {"sign": {"speed": 0.8}, "facepilot": {"thresholds": {"jawOpen": 0.6, "x": "bad"}}})
    assert out["sign"] == {"enabled": True, "speed": 0.8, "show_spelled": True, "avatar": ""}
    assert out["facepilot"]["thresholds"] == {"jawOpen": 0.6, "x": 0.5}


def test_profile_api_roundtrip_and_reset():
    client.post("/api/profile/reset")
    assert client.get("/api/profile").json()["theme"] == "auto"
    r = client.put("/api/profile", json={"theme": "contrast", "facepilot": {"enabled": True}})
    assert r.status_code == 200 and r.json()["facepilot"]["enabled"] is True
    assert client.get("/api/profile").json()["theme"] == "contrast"
    assert client.put("/api/profile", content=b"[1,2]").status_code == 400
    assert client.post("/api/profile/reset").json()["theme"] == "auto"


def test_profile_is_private_to_the_students_pages():
    assert client.get("/api/profile", headers=EXT).status_code == 403
    assert client.put("/api/profile", json={"theme": "dark"}, headers={"Origin": "https://evil.example"}).status_code == 403


# ------------------------------------------------------------------------------------------------ alignment

def test_parse_cues_vtt_and_srt_times_and_repeats():
    cues = parse_cues(VTT)
    assert [c["start"] for c in cues] == [1.0, 4.0, 3610.0]
    assert cues[1]["end"] == 8.9 and cues[2]["end"] == 3614.0      # the repeat extended the cue, comma decimals ok
    srt = "1\n00:00:02,500 --> 00:00:03,000\n<i>Γεια</i>\n"
    assert parse_cues(srt) == [{"start": 2.5, "end": 3.0, "text": "Γεια"}]


def test_content_words_fold_accents_and_stems():
    assert content_words("Οι γράφοι και ο ΓΡΆΦΟΣ") == {"γραφ"}
    assert content_words("ακμές ακμών") == {"ακμ"}
    assert content_words("5 κορυφές") == content_words("πέντε κορυφές")


def test_align_orders_blocks_and_refuses_weak_matches():
    cues = parse_cues(VTT)
    blocks = [{"block_id": "a", "text": "Γράφος: κορυφές και ακμές"},
              {"block_id": "b", "text": "Δέντρο: συνεκτικός γράφος χωρίς κύκλους"},
              {"block_id": "c", "text": "Ασκήσεις για το σπίτι, προθεσμία Παρασκευή"}]
    a = align(blocks, cues)
    got = {b["block_id"]: b for b in a["blocks"]}
    assert a["method"] == "lexical-dp"
    assert got["a"]["start"] == 4.0 and got["b"]["start"] == 3610.0 and got["a"]["end"] == 3610.0
    assert got["c"]["start"] is None and got["c"]["end"] is None          # no fake sync (SPEC §6)
    assert a["coverage"] == round(2 / 3, 3)


def test_align_without_captions():
    a = align([{"block_id": "x", "text": "κάτι"}], [])
    assert a["method"] == "none" and a["blocks"][0]["start"] is None


# ------------------------------------------------------------------------------------------------ lessons

def _demo_course_with_captions():
    client.post("/api/library/demo")
    for c in client.get("/api/library").json()["courses"]:
        d = client.get(f"/api/library/courses/{c['id']}").json()
        if any(i["filename"].endswith(".vtt") for i in d["items"]):
            return d
    raise AssertionError("demo has no captions")


def test_lesson_from_course_and_content():
    course = _demo_course_with_captions()
    r = client.post(f"/api/lessons/from-course/{course['id']}")
    assert r.status_code == 200
    lesson = r.json()
    assert lesson["captions_resource_id"] and lesson["material_resource_ids"]
    assert client.post(f"/api/lessons/from-course/{course['id']}").json()["id"] == lesson["id"]   # no duplicates
    assert any(x["id"] == lesson["id"] for x in client.get("/api/lessons").json())
    c = client.get(f"/api/lessons/{lesson['id']}/content").json()
    assert c["cues"] and c["blocks"] and c["alignment"]["lesson_id"] == lesson["id"]
    ids = {b["block_id"] for b in c["blocks"]}
    assert {b["block_id"] for b in c["alignment"]["blocks"]} == ids
    for b in c["alignment"]["blocks"]:
        assert (b["start"] is None) == (b["confidence"] < 0.35)
    assert client.delete(f"/api/lessons/{lesson['id']}").json() == {"ok": True}
    assert client.get(f"/api/lessons/{lesson['id']}").status_code == 404


def test_lesson_rejects_resources_from_another_course():
    course = _demo_course_with_captions()
    other = next(c for c in client.get("/api/library").json()["courses"] if c["id"] != course["id"])
    other_item = client.get(f"/api/library/courses/{other['id']}").json()["items"][0]
    r = client.post("/api/lessons", json={"title": "x", "course_id": course["id"],
                                          "material_resource_ids": [other_item["id"]]})
    assert r.status_code == 400
    assert client.post("/api/lessons", json={"title": "x", "course_id": "nope"}).status_code == 404


def test_lesson_video_link_must_be_http():
    course = _demo_course_with_captions()
    r = client.post("/api/lessons", json={"title": "x", "course_id": course["id"],
                                          "video": {"kind": "url", "url": "javascript:alert(1)"}})
    assert r.json()["video"] == {"kind": "none", "url": "", "resource_id": ""}
    client.delete(f"/api/lessons/{r.json()['id']}")


# ------------------------------------------------------------------------------------------------ pages, static

def test_pages_exist():
    for path in ("/", "/clearnotes", "/library", "/settings", "/insights", "/workspace/abc",
                 "/privacy", "/how"):   # every page in web/ that the menu links to
        r = client.get(path)
        assert r.status_code == 200 and 'lang="el"' in r.text and "/static/sb.css" in r.text, path


def test_facepilot_code_is_served_but_nothing_else():
    r = client.get("/facepilot/src/facepilot.js")
    assert r.status_code == 200 and "FacePilot" in r.text
    assert client.get("/facepilot/src/").status_code == 404                     # no listing
    assert client.get("/facepilot/src/../package.json").status_code == 404
    assert client.get("/facepilot/legacy/src/gesture_detector.py").status_code == 404


def test_sign_status_when_signbridge_is_not_running(monkeypatch):
    r = client.get("/api/sign/status").json()
    assert set(r) == {"available", "url", "embed"} and r["url"].startswith("http://127.0.0.1")


def test_lesson_titles_from_file_names():
    from unibridge.workspace_api import human_title
    assert human_title("διάλεξη_7_γράφοι.vtt") == "Διάλεξη 7 γράφοι"
    assert human_title("Εισαγωγή στους γράφους") == "Εισαγωγή στους γράφους"


def test_highlight_starts_with_the_speech_not_mid_passage():
    cues = [{"start": float(i), "end": i + 1.0, "text": t} for i, t in enumerate([
        "Καλησπέρα, ξεκινάμε.", "Ορισμός: ο γράφος έχει κορυφές.", "Οι κορυφές ενώνονται με ακμές.",
        "Ο βαθμός κορυφής μετρά ακμές.", "Άλλο θέμα τώρα: δέντρα.", "Τα δέντρα δεν έχουν κύκλους."])]
    a = align([{"block_id": "d", "text": "Ορισμός γράφου: κορυφές, ακμές, βαθμός"}], cues)
    assert a["blocks"][0]["start"] == 1.0


def test_profile_onboarded_flag():
    from unibridge.profile_store import clean as _clean
    assert _clean({})["onboarded"] is False
    assert _clean({"onboarded": True})["onboarded"] is True and _clean({"onboarded": "x"})["onboarded"] is False
