"""«Δες το όπως κάθε φοιτητής»: one passage in every profile, same guards as a full document."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from unibridge.compare_api import build_router

TEXT = ("Ένα δέντρο είναι ένας συνεκτικός γράφος χωρίς κύκλους, και αποδεικνύεται ότι κάθε δέντρο με n κορυφές "
        "έχει ακριβώς n - 1 ακμές, κάτι που χρησιμοποιούμε συχνά στις αποδείξεις με επαγωγή στο πλήθος των κορυφών.")


class FakeLLM:
    def __init__(self, reply):
        self.reply = reply

    def chat(self, system, user, **kw):
        return self.reply(system, user, kw) if callable(self.reply) else self.reply


def client(llm):
    app = FastAPI()
    app.include_router(build_router(lambda: llm))
    return TestClient(app)


def test_every_profile_in_order_without_a_model():
    r = client(None).post("/api/adapt/compare", json={"text": TEXT})
    assert r.status_code == 200
    body = r.json()
    assert body["ai"] is False and body["original"] == TEXT
    assert [x["profile"] for x in body["results"]] == ["dyslexia", "adhd", "easy", "lowvision"]
    low = body["results"][3]
    assert low["status"] == "presentation" and low["text"] == TEXT and low["style"]["size"] >= 24


def test_guard_failure_keeps_the_original():
    """A model that changes the number: every rewriting profile keeps the original and says why."""
    bad = FakeLLM(lambda s, u, kw: "Ένα δέντρο με n κορυφές έχει n + 1 ακμές. Δεν έχει κύκλους." if not kw.get("as_json")
                  else "{}")
    body = client(bad).post("/api/adapt/compare", json={"text": TEXT, "profiles": ["dyslexia", "easy"]}).json()
    for x in body["results"]:
        assert x["status"] == "kept" and x["text"] == TEXT and x["note"]


def test_good_rewrite_is_shown():
    good = FakeLLM(lambda s, u, kw: "{}" if kw.get("as_json") else
                   "Ένα δέντρο είναι ένας συνεκτικός γράφος χωρίς κύκλους. Αποδεικνύεται ότι κάθε δέντρο με n κορυφές "
                   "έχει ακριβώς n - 1 ακμές. Αυτό το χρησιμοποιούμε συχνά στις αποδείξεις με επαγωγή στο πλήθος των "
                   "κορυφών.")
    body = client(good).post("/api/adapt/compare", json={"text": TEXT, "profiles": ["dyslexia"]}).json()
    x = body["results"][0]
    assert x["status"] == "ai" and "n - 1" in x["text"] and x["text"] != TEXT


def test_input_checks():
    c = client(None)
    assert c.post("/api/adapt/compare", json={"text": "λίγο"}).status_code == 400
    r = c.post("/api/adapt/compare", json={"text": TEXT, "profiles": ["nope", "adhd", "adhd"]}).json()
    assert [x["profile"] for x in r["results"]] == ["adhd"]
    assert c.post("/api/adapt/compare", json={"text": TEXT}, headers={"Origin": "chrome-extension://x"}).status_code == 403


def test_repeated_bullets_are_dropped_but_never_a_number():
    from unibridge.adapter import dedupe_points
    pts = ["Οι ελεύθερες μεταβλητές παίρνουν οποιαδήποτε τιμή.",
           "Με μία ελεύθερη μεταβλητή το σύστημα έχει άπειρες λύσεις.",
           "Οι ελεύθερες μεταβλητές παίρνουν οποιαδήποτε τιμή θέλουμε.",                 # repeat of 1
           "Με μία ελεύθερη μεταβλητή το σύστημα έχει 2 λύσεις."]                         # new number: kept
    assert dedupe_points(pts) == [pts[0], pts[1], pts[3]]
