"""Phase 5 audit: every bug reproduced in the audit, as a test that failed before the fix.

B1 "ή" (or) and "μα" (but) were dropped as function words.   B2 "δε" was fingerspelled ("δεν" was signed).
B3 numbers without a sign of their own produced no motion.  B4 unaccented "πως"/"που" dropped a question.
B5 possessives were dropped.                               B6 any web page could open /ws/live.
A2 content questions got the ASL frown; markers now carry their evidence level.
"""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ.setdefault("LLM", "off")
import matcher  # noqa: E402
import prosody  # noqa: E402

ENTRIES = [
    ("want", "ΘΕΛΩ", ["θέλω"]), ("coffee", "ΚΑΦΕΣ", ["καφές", "καφέ"]), ("tea", "ΤΣΑΙ", ["τσάι"]),
    ("or", "Η", []), ("no", "ΟΧΙ", ["όχι", "δεν", "μην"]), ("but", "ΑΛΛΑ", ["αλλά", "όμως"]),
    ("like", "ΑΡΕΣΕΙ", ["αρέσει"]), ("have", "ΕΧΩ", ["έχω"]), ("euro", "ΕΥΡΩ", ["ευρώ"]),
    ("how", "ΠΩΣ", ["πώς", "πως"]), ("where", "ΠΟΥ", ["πού", "που"]), ("book", "ΒΙΒΛΙΟ", ["βιβλίο"]),
    ("yours", "ΔΙΚΟ_ΣΟΥ", []), ("here", "ΕΔΩ", ["εδώ"]), ("why", "ΓΙΑΤΙ", ["γιατί"]),
] + [(f"n{v}", str(v), [str(v)]) for v in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 15, 20, 60, 100, 400, 1000)]


@pytest.fixture(scope="module")
def lib(tmp_path_factory):
    d = tmp_path_factory.mktemp("signs")
    (d / "library.json").write_text(json.dumps(
        {"signs": [{"id": i, "gloss": g, "words": w, "pack": "test"} for i, g, w in ENTRIES]}, ensure_ascii=False), encoding="utf-8")
    (d / "poses").mkdir()
    for i, *_ in ENTRIES:   # every fixture sign is recorded (a tiny one-frame clip)
        (d / "poses" / f"{i}.json").write_text('{"fps": 25, "frames": [{}]}', encoding="utf-8")
    return matcher.SignLibrary(d / "library.json")


def glosses(lib, text):
    return [t.get("gloss") or "SPELL:" + t.get("word", "") for t in lib.match(text)]


def test_b1_or_and_but_are_signed(lib):
    assert glosses(lib, "Θέλεις καφέ ή τσάι;") == ["ΘΕΛΩ", "ΚΑΦΕΣ", "Η", "ΤΣΑΙ"]
    assert "ΑΛΛΑ" in glosses(lib, "μα γιατί;")
    # the article "η" (no accent) is still skipped
    assert glosses(lib, "η καφές") == ["ΚΑΦΕΣ"]


def test_b2_short_negation_is_signed(lib):
    assert sorted(glosses(lib, "Δε μου αρέσει")) == ["ΑΡΕΣΕΙ", "ΟΧΙ"]     # order: gslplan's neg_post rule


def test_b3_numbers_composed_by_place_value(lib):
    g = glosses(lib, "Έχω 25 ευρώ.")
    assert g == ["ΕΧΩ", "20", "5", "ΕΥΡΩ"]
    assert glosses(lib, "405") == ["400", "5"]          # GSL Dataset: "405" -> 400 5
    assert glosses(lib, "115") == ["100", "15"]
    toks = lib.match("25")
    assert all(t.get("composed") == "25" for t in toks)


def test_b3_number_without_parts_shows_digits_not_nothing(lib):
    toks = lib.match("2000")
    assert [t["gloss"] for t in toks] == ["2", "0", "0", "0"]
    assert all(t.get("digits") == "2000" for t in toks)


def test_compose_number_never_repeats_or_invents():
    have = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 100}
    assert matcher.compose_number(25, have) is None     # no "20": not 10 + 9 + 6
    assert matcher.compose_number(2000, {1000, 2}) is None


def test_b4_unaccented_question_word_kept(lib):
    assert glosses(lib, "πως σε λενε")[0] == "ΠΩΣ"
    assert glosses(lib, "που είναι το βιβλίο")[0] == "ΠΟΥ"
    # inside a statement it is still "that": skipped
    assert "ΠΩΣ" not in glosses(lib, "ξέρω πως έχω βιβλίο.")


def test_b5_possessive_after_noun_signed_when_sign_exists(lib):
    g = glosses(lib, "Το βιβλίο σου είναι εδώ.")
    assert g == ["ΒΙΒΛΙΟ", "ΔΙΚΟ_ΣΟΥ", "ΕΔΩ"]
    # before a verb it is an object, not a possessive
    assert "ΔΙΚΟ_ΣΟΥ" not in glosses(lib, "σου αρέσει;")


def test_a2_content_question_no_asl_frown_and_evidence_labelled(lib):
    toks = lib.match("Πού είναι το βιβλίο;")
    assert toks[0]["nm"]["brow"] >= 0                  # no furrowed brows
    assert toks[0]["nm"]["evidence"]["question-content"] == "tentative-GSL"
    neg = lib.match("Δεν θέλω καφέ.")
    assert neg[0]["nm"]["evidence"]["negation"] == "published-GSL"
    assert prosody.BROW_CONTENT == 0.0


def test_b6_live_socket_refuses_foreign_pages(monkeypatch):
    from fastapi.testclient import TestClient
    from starlette.websockets import WebSocketDisconnect
    import app as A
    import speech
    monkeypatch.setattr(speech, "init_engine", lambda: None)
    monkeypatch.setattr(speech.LiveSession, "partials_need_model", staticmethod(lambda: False))
    c = TestClient(A.app, client=("127.0.0.1", 50000))
    with pytest.raises(WebSocketDisconnect):
        with c.websocket_connect("/ws/live", headers={"origin": "https://evil.example"}) as ws:
            ws.receive_json()
    with c.websocket_connect("/ws/live", headers={"origin": "http://localhost:8000"}) as ws:
        assert ws.receive_json()["text"] == "ready"


def test_live_transcripts_are_not_saved_unless_asked(tmp_path, monkeypatch):
    """S1: nothing a lecturer says is written to disk unless SAVE_LIVE=1 or the client asks (?record=1)."""
    import app
    r = app.LiveRecord()
    r.add("κάτι που ειπώθηκε στο μάθημα")
    assert r.path is None


def test_local_agreement_keeps_only_words_two_partials_share():
    import speech
    assert speech.agreed_prefix("σήμερα θα μιλήσουμε", "σήμερα θα μιλήσουμε για") == "σήμερα θα μιλήσουμε"
    assert speech.agreed_prefix("σήμερα θα", "σήμερα να") == "σήμερα"
    assert speech.agreed_prefix("", "σήμερα") == ""


def test_upload_over_the_limit_is_refused(monkeypatch):
    import io, app
    from fastapi import HTTPException
    monkeypatch.setattr(app, "MAX_UPLOAD_MB", 1)
    class U:
        filename = "big.mp4"
        file = io.BytesIO(b"x" * (3 << 20))
    with pytest.raises(HTTPException) as e:
        app.save_upload(U(), ".mp4")
    assert e.value.status_code == 413


def test_a_failing_sentence_does_not_end_the_live_session(monkeypatch):
    """Phase 6: the plan for one phrase crashes; the client still gets that phrase's text and the next one."""
    from fastapi.testclient import TestClient
    import app as A
    import speech
    monkeypatch.setattr(speech, "init_engine", lambda: None)
    monkeypatch.setattr(speech.LiveSession, "partials_need_model", staticmethod(lambda: False))
    phrases = iter(["σπάει", "δουλεύει"])
    monkeypatch.setattr(speech.LiveSession, "ready", lambda self: True)
    monkeypatch.setattr(speech.LiveSession, "step", lambda self: ([next(phrases)], "", False))
    real = A.segment
    def seg(a, b, text):
        if text == "σπάει":
            raise RuntimeError("boom")
        return real(a, b, text)
    monkeypatch.setattr(A, "segment", seg)
    c = TestClient(A.app, client=("127.0.0.1", 50000))
    with c.websocket_connect("/ws/live", headers={"origin": "http://localhost:8000"}) as ws:
        assert ws.receive_json()["saving"] is False
        got = []
        for _ in range(2):
            ws.send_bytes(b"\0\0" * 1600)
            while (m := ws.receive_json())["type"] != "final":
                pass
            got.append(m["segment"])
        assert got[0]["error"] == "plan_failed" and got[0]["text"] == "σπάει"
        assert got[1]["text"] == "δουλεύει" and got[1]["plan"]


def test_other_sites_cannot_start_downloads_or_transcriptions():
    from fastapi.testclient import TestClient
    import app as A
    c = TestClient(A.app, client=("127.0.0.1", 50000))
    evil = {"origin": "https://evil.example"}
    assert c.post("/api/youtube", json={"url": "https://example.com/x"}, headers=evil).status_code == 403
    assert c.post("/api/transcribe", files={"file": ("a.mp3", b"x")}, headers=evil).status_code == 403
    assert c.post("/api/match", json={"text": "γεια"}, headers=evil).status_code == 200
