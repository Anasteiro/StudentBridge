"""/embed: the signer alone, for the platform's iframe (SPEC §3)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient  # noqa: E402

import app as A  # noqa: E402

c = TestClient(A.app, client=("127.0.0.1", 50000))


def test_embed_only_framed_by_the_platform(monkeypatch):
    monkeypatch.delenv("SB_EMBED_ORIGINS", raising=False)
    r = c.get("/embed")
    assert r.status_code == 200
    assert r.headers["content-security-policy"] == "frame-ancestors http://127.0.0.1:8100 http://localhost:8100"
    assert 'content="http://127.0.0.1:8100,http://localhost:8100"' in r.text
    assert "__SB_ORIGINS__" not in r.text and "/web/embed.js" in r.text


def test_embed_origins_from_env_and_junk_dropped(monkeypatch):
    monkeypatch.setenv("SB_EMBED_ORIGINS", 'http://127.0.0.1:9000/, javascript:alert(1), "><script>, https://uni.example')
    assert A.embed_origins() == ["http://127.0.0.1:9000", "https://uni.example"]
    r = c.get("/embed")
    assert "<script>," not in r.text
    assert r.headers["content-security-policy"] == "frame-ancestors http://127.0.0.1:9000 https://uni.example"


def test_embed_with_no_valid_origin_cannot_be_framed(monkeypatch):
    monkeypatch.setenv("SB_EMBED_ORIGINS", "nonsense")
    assert c.get("/embed").headers["content-security-policy"] == "frame-ancestors 'none'"


def test_embed_always_shows_honesty_notice(monkeypatch):
    monkeypatch.delenv("SB_EMBED_ORIGINS", raising=False)
    r = c.get("/embed")
    assert r.status_code == 200
    assert "Αυτόματη νοηματική · πρωτότυπο · δεν αντικαθιστά διερμηνέα" in r.text
    assert 'id="honesty"' in r.text
    assert 'id="liveBadge"' in r.text
    assert 'lang="el"' in r.text
