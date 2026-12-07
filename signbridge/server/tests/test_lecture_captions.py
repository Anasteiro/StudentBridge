"""Whole-lecture captions: only university videos, never another host; VTT shape; a fake model end to end."""
import os
import sys
import time
import types

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fastapi.testclient import TestClient  # noqa: E402

import app as A  # noqa: E402
import lecture_asr as L  # noqa: E402

c = TestClient(A.app, client=("127.0.0.1", 50000))


def test_only_university_https_videos():
    assert L.allowed("https://uniflix.uoa.gr/media/x.mp4")
    assert L.allowed("https://stream.uoa.gr/vod/x/index.m3u8")
    for bad in ("http://uniflix.uoa.gr/x.mp4", "https://uoa.gr.evil.com/x.mp4", "https://evil.com/?u=uoa.gr",
                "file:///etc/passwd", "https://127.0.0.1/x.mp4", ""):
        assert not L.allowed(bad), bad
    r = c.post("/api/lecture-captions", json={"url": "https://example.com/x.mp4"})
    assert r.status_code == 400


def test_other_sites_cannot_start_it():
    r = c.post("/api/lecture-captions", json={"url": "https://uniflix.uoa.gr/x.mp4"},
               headers={"Origin": "https://evil.example"})
    assert r.status_code == 403


def test_vtt():
    v = L.to_vtt([{"start": 1.5, "end": 3, "text": " Καλημέρα  σας "}, {"start": 3661, "end": 3662.25, "text": ""}])
    assert v.startswith("WEBVTT") and "00:00:01.500 --> 00:00:03.000\nΚαλημέρα σας" in v and "01:01:01" not in v


def test_job_end_to_end_with_fakes(monkeypatch):
    seg = types.SimpleNamespace(start=0.5, end=2.0, text="Γεια σας", no_speech_prob=0.0, avg_logprob=-0.2)

    class Model:
        def transcribe(self, audio, **kw):
            assert kw["language"] == "el" and len(audio) == L.SR * 4
            return iter([seg]), None
    fake_speech = types.SimpleNamespace(get_model=lambda: Model(), BEAM=1, MODEL_NAME="fake", DEVICE="cpu")
    monkeypatch.setitem(sys.modules, "speech", fake_speech)
    monkeypatch.setattr(L, "_decode", lambda url, job: np.zeros(L.SR * 4, dtype=np.float32))
    j = c.post("/api/lecture-captions", json={"url": "https://uniflix.uoa.gr/media/a.mp4"}).json()
    for _ in range(100):
        j = c.get(f"/api/lecture-captions/{j['id']}").json()
        if j["state"] in ("done", "error"):
            break
        time.sleep(0.02)
    assert j["state"] == "done" and "Γεια σας" in j["vtt"] and j["progress"] == 1.0


def test_whisper_artifacts_are_removed_before_saving():
    import lecture_asr
    segs = [{"start": 8.0, "end": 9.0, "text": " Γραμμική Άλγεβρα >>:"},
            {"start": 640.0, "end": 644.0, "text": " το Δ Noです στην Κ."},
            {"start": 645.0, "end": 646.0, "text": " 들"}]
    out = lecture_asr.clean_captions(segs, "Διάλεξη πανεπιστημίου: Γραμμική Άλγεβρα (K03).")
    assert [s["text"] for s in out] == ["το Δ No στην Κ."]


def test_progressive_cues_published_before_completion(monkeypatch):
    import threading
    gate = threading.Event()
    seg1 = types.SimpleNamespace(start=0.5, end=2.0, text="Καλημέρα >>:", no_speech_prob=0.0, avg_logprob=-0.2)
    seg2 = types.SimpleNamespace(start=3.0, end=4.0, text="Ξεκινάμε", no_speech_prob=0.0, avg_logprob=-0.2)

    class Model:
        def transcribe(self, audio, **kw):
            def gen():
                yield seg1
                gate.wait(timeout=5)
                yield seg2
            return gen(), None
    fake_speech = types.SimpleNamespace(get_model=lambda: Model(), BEAM=1, MODEL_NAME="fake", DEVICE="cpu")
    monkeypatch.setitem(sys.modules, "speech", fake_speech)
    monkeypatch.setattr(L, "_decode", lambda url, job: np.zeros(L.SR * 6, dtype=np.float32))
    j = c.post("/api/lecture-captions", json={"url": "https://uniflix.uoa.gr/media/prog.mp4"}).json()
    try:
        mid = None
        for _ in range(100):
            mid = c.get(f"/api/lecture-captions/{j['id']}").json()
            if mid.get("cues"):
                break
            time.sleep(0.02)
        assert mid["state"] == "speech" and mid["cues"] == [{"start": 0.5, "end": 2.0, "text": "Καλημέρα"}]
    finally:
        gate.set()
    for _ in range(100):
        done = c.get(f"/api/lecture-captions/{j['id']}").json()
        if done["state"] == "done":
            break
        time.sleep(0.02)
    assert done["state"] == "done" and len(done["cues"]) == 2
