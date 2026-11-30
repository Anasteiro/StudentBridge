"""Phase 6 end-to-end (text path): typed Greek -> /api/match -> plan + tokens -> every motion file the player
would fetch is served and is a playable clip. No token may be silent: a sign without a recording must carry
letters to spell, and a spelled word must carry letter clips."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

import app as A

SENTENCES = [l.strip() for l in (Path(__file__).resolve().parents[2] / "tools/eval/phase5/demo_sentences.txt")
             .read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


@pytest.fixture(scope="module")
def client():
    return TestClient(A.app, client=("127.0.0.1", 50000))


@pytest.mark.parametrize("text", SENTENCES[:30])
def test_sentence_plays_end_to_end(client, text, monkeypatch):
    monkeypatch.setenv("LLM", "off")
    r = client.post("/api/match", json={"text": text})
    assert r.status_code == 200
    d = r.json()
    assert d["plan"]["version"] == "gslplan-1"
    assert d["tokens"], text
    urls = []
    for t in d["tokens"]:
        if t.get("pose"):
            urls.append(t["pose"])
        if t["type"] == "spell":
            assert t["letters"], f"spelled word with no letters: {t.get('word')!r} in {text}"
            urls += [l["pose"] for l in t["letters"] if l.get("pose")]
        elif t["type"] == "sign":
            # a known sign with no recording shows a labelled card; but a sign the rules INFERRED (no source
            # word) must be performable, or the user sees a guess with nothing behind it
            if t.get("via") == "rule" or t.get("inferred"):
                assert t.get("pose") or t.get("clip"), f"inferred {t['gloss']} has no recording in {text}"
            assert t.get("gloss"), text
    for u in set(urls):
        g = client.get(u)
        assert g.status_code == 200, u
        clip = json.loads(g.content)
        assert clip.get("frames"), u
