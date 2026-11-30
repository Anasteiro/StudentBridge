"""Uniflix: fetching only public pages, parsing them, and matching eClass courses by title AND lecturer.

The pages in fixtures/uniflix were rebuilt from the live site. Nothing here touches the network.
"""
from pathlib import Path

import pytest

from unibridge import uniflix as U

FIX = Path(__file__).parent / "fixtures" / "uniflix"
PAGES = {
    "/vod/courses": "courses.html",
    "/vod/search?c=6973d135dac3b95f9358c612": "search_prog.html",
    "/vod/search?c=6973d135dac3b95f9358c5f7": "search_la_dit.html",
    "/vod/search?c=6973d155dac3b95f9358c7eb": "search_la_math.html",
    "/vod/player?id=6af6d3fcdcc976a7bf982912": "player.html",
}


class FakeNet:
    def __init__(self):
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        path = url.removeprefix(U.BASE)
        name = PAGES.get(path)
        if name is None:
            return b"<html><body><div>\xce\x95\xce\xbc\xcf\x86\xce\xac\xce\xbd\xce\xb9\xcf\x83\xce\xb7 0 \xce\xb1\xcf\x80\xcf\x8c 0</div></body></html>"
        return (FIX / name).read_bytes()


@pytest.fixture
def net():
    return FakeNet()


@pytest.fixture
def ux(tmp_path, net, monkeypatch):
    monkeypatch.setattr(U, "MIN_GAP", 0)
    return U.Uniflix(U.Fetcher(tmp_path, enabled=lambda: True, opener=net))


# ---------------------------------------------------------------------------------------------- fetching

def test_only_public_pages_are_requested(tmp_path, net):
    f = U.Fetcher(tmp_path, enabled=lambda: True, opener=net)
    for bad in ("/vod/admin", "/start/login", "/vod/search?c=6973d135dac3b95f9358c612&x=1", "//evil.example/",
                "/vod/player?id=../../x", "/vod/search?q=test"):
        with pytest.raises(ValueError):
            f.get(bad)
    assert net.calls == []


def test_switched_off_requests_nothing(tmp_path, net):
    f = U.Fetcher(tmp_path, enabled=lambda: False, opener=net)
    with pytest.raises(U.UniflixOff):
        f.get("/vod/courses")
    assert net.calls == []


def test_cache_and_ttl(tmp_path, net, monkeypatch):
    monkeypatch.setattr(U, "MIN_GAP", 0)
    now = [1_000_000.0]
    f = U.Fetcher(tmp_path, enabled=lambda: True, opener=net, clock=lambda: now[0])
    f.get("/vod/courses")
    f.get("/vod/courses")
    assert len(net.calls) == 1
    import os
    for p in tmp_path.iterdir():
        os.utime(p, (now[0] - 25 * 3600, now[0] - 25 * 3600))
    f.get("/vod/courses")
    assert len(net.calls) == 2


def test_network_error_falls_back_to_cache_or_says_so(tmp_path, monkeypatch):
    monkeypatch.setattr(U, "MIN_GAP", 0)

    def down(url):
        raise OSError("no route")
    f = U.Fetcher(tmp_path, enabled=lambda: True, opener=down)
    with pytest.raises(U.UniflixError):
        f.get("/vod/courses")


# ---------------------------------------------------------------------------------------------- parsing

def test_catalogue_keeps_duplicate_titles_apart():
    cat = U.parse_catalogue((FIX / "courses.html").read_text(encoding="utf-8"))
    la = [c for c in cat if c["title"] == "Γραμμική Άλγεβρα"]
    assert len(la) == 2 and la[0]["id"] != la[1]["id"]
    assert {"id": "6973d175dac3b95f9358cc79", "title": "Βάσεις Δεδομένων & Συστήματα"} in cat


def test_lecture_list():
    lecs, total = U.parse_lectures((FIX / "search_prog.html").read_text(encoding="utf-8"))
    assert total == 3 and len(lecs) == 3
    a = lecs[2]
    assert a == {"id": "6af6d3fcdcc976a7bf982912", "date": "2026-11-13", "title": "Εισαγωγή στον Προγραμματισμό",
                 "part": 2, "lecturers": ["Αυγερινός Θανάσης"], "course": "Εισαγωγή στον Προγραμματισμό",
                 "department": "Τμήμα Πληροφορικής και Tηλεπικοινωνιών", "room": "Αμφιθέατρο (μεγάλο)",
                 "seconds": 3593}


def test_player_finds_playable_video_and_licence():
    p = U.parse_player((FIX / "player.html").read_text(encoding="utf-8"), U.BASE + "/vod/player?id=x")
    assert p["media"][0] == "https://uniflix.uoa.gr/media/vod/6af6d3fcdcc976a7bf982912.mp4"   # plain file first
    assert any(m.endswith(".m3u8") for m in p["media"])
    assert p["licence"].endswith("/by-nc-nd/4.0/")


def test_lecture_list_live_markup():
    """The real site puts every value in its own <span>: number and title apart, lecturer in span.supervisor-name."""
    lecs, total = U.parse_lectures((FIX / "search_live.html").read_text(encoding="utf-8"))
    assert total == 72 and len(lecs) == 3
    for x in lecs:
        assert x["title"] == "Εισαγωγή στον Προγραμματισμό"          # never the weekday ("Δευ")
        assert x["lecturers"] and x["date"].startswith("2026-") and x["seconds"] > 3000
        assert x["department"].startswith("Τμήμα") and x["room"].startswith("Αμφιθέατρο")
        assert x["part"] in (1, 2)
    assert {n for x in lecs for n in x["lecturers"]} >= {"Σταματόπουλος Παναγιώτης"}


def test_player_live_markup_gives_the_lecture_not_the_intro_clip():
    p = U.parse_player((FIX / "player_live.html").read_text(encoding="utf-8"), U.BASE + "/vod/player?id=x")
    assert p["media"][0].startswith("https://uniflix.uoa.gr/files/11-2026/6b046c3a07c489deac1d930a/")
    assert "&amp;" not in p["media"][0]
    assert not any("Intro_Video" in m or "/dcn/support/" in m for m in p["media"])
    assert p["expires"] == 1795524172 + 5310
    assert p["licence"].endswith("/by-nc-nd/4.0/")


def test_player_pages_are_not_cached_longer_than_the_signed_address_lives():
    assert U.TTL["player"] <= 30 * 60


# ---------------------------------------------------------------------------------------------- matching

def test_titles_ignore_codes_years_and_endings_but_not_numbers():
    assert U.title_score("K04 Εισαγωγή στον Προγραμματισμό (2026)", "Εισαγωγή στον Προγραμματισμό") == 1.0
    assert U.title_score("Κ03 Γραμμική Άλγεβρα", "Γραμμική Άλγεβρα") == 1.0
    assert U.title_score("Απειροστικός Λογισμός Ι", "Απειροστικός Λογισμός ΙΙ") < 0.5
    assert U.title_score("Αρχαία Ιστορία Α΄", "Αρχαία Ιστορία Γ'") < 0.5
    assert U.title_score("Βάσεις Δεδομένων", "Γραμμική Άλγεβρα") == 0


@pytest.mark.parametrize("a,b,want", [
    ("Θανάσης Αυγερινός", "Αυγερινός Θανάσης", 1.0),             # eClass: first name first; Uniflix: surname first
    ("Αθανάσιος Αυγερινός", "Αυγερινός Θανάσης", 1.0),           # full and short first name
    ("Νάκος Βασίλειος", "Βασίλης Νάκος", 1.0),
    ("Παναγιώτης Σταματόπουλος", "Panagiotis Stamatopoulos", 1.0),  # Latin script
    ("Δρ. Παναγιώτης Σταματόπουλος", "Σταματόπουλος Παναγιώτης", 1.0),
    ("Σταματόπουλος", "Σταματόπουλος Παναγιώτης", 0.7),          # only a surname: weaker
    ("Γιώργος Νάκος", "Νάκος Βασίλειος", 0.0),                    # same surname, another person
    ("Μαρία Παπαδοπούλου", "Παπαδόπουλος Γεώργιος", 0.0),
])
def test_same_person(a, b, want):
    assert U.same_person(a, b) == want


def test_course_with_two_lecturers_matches_on_either(ux):
    c = ux.match("K04 Εισαγωγή στον Προγραμματισμό (2026)", ["Θανάσης Αυγερινός", "Παναγιώτης Σταματόπουλος"])
    assert c[0]["id"] == "6973d135dac3b95f9358c612" and c[0]["verdict"] == "match"
    assert {m["eclass"] for m in c[0]["matched"]} == {"Θανάσης Αυγερινός", "Παναγιώτης Σταματόπουλος"}
    assert U.best(c)["id"] == "6973d135dac3b95f9358c612"


def test_same_title_in_two_departments_is_decided_by_the_lecturer(ux):
    c = ux.match("K03 Γραμμική Άλγεβρα", ["Νάκος Βασίλειος"])
    assert c[0]["id"] == "6973d135dac3b95f9358c5f7" and c[0]["department"].startswith("Τμήμα Πληροφορικής")
    other = next(x for x in c if x["id"] == "6973d155dac3b95f9358c7eb")
    assert other["verdict"] == "other-lecturers"
    assert U.best(c)["id"] == "6973d135dac3b95f9358c5f7"


def test_without_lecturers_nothing_is_linked_automatically(ux):
    c = ux.match("Γραμμική Άλγεβρα", [])
    assert all(x["verdict"] == "suggest" for x in c) and U.best(c) is None


def test_a_link_inside_eclass_wins(ux):
    c = ux.match("Κάτι εντελώς άλλο", [], ["https://uniflix.uoa.gr/vod/search?c=6973d135dac3b95f9358c612"])
    assert c[0]["verdict"] == "linked" and U.best(c)["id"] == "6973d135dac3b95f9358c612"


def test_parallel_sections_marked_by_lecturer(ux):
    lecs = U.my_lectures(ux.lectures("6973d135dac3b95f9358c5f7"), ["Βασίλης Νάκος"])
    assert [x["mine"] for x in lecs] == [True, False] or [x["mine"] for x in lecs] == [False, True]
    assert sum(x["mine"] for x in lecs) == 1
