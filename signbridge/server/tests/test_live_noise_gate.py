"""Live mode must not sign words nobody said. Measured on a real lecture (platform/tools/live_check.py): in a
quiet stretch Whisper produced «Σας ευχαριστώ» ×2, «Αμήν», «Ευχαριστώ» from room noise, and the avatar would have
signed them. The gate is RELATIVE to the room's noise floor, so a quiet speaker (low volume) still gets through."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import speech  # noqa: E402

SR = speech.SR
rng = np.random.default_rng(7)


def noise(seconds, db):
    return (rng.standard_normal(int(seconds * SR)) * 10 ** (db / 20)).astype(np.float32)


def tone(seconds, db, f=220.0):
    t = np.arange(int(seconds * SR)) / SR
    return (np.sin(2 * np.pi * f * t) * np.sqrt(2) * 10 ** (db / 20)).astype(np.float32)


def test_floor_and_peak_are_measured_in_dbfs():
    g = speech.NoiseGate()
    g.observe(noise(10, -44))
    assert -46 < g.floor_db() < -42
    assert -21 < speech.NoiseGate.peak_db(tone(1, -20)) < -19


def test_a_soft_bump_in_room_noise_is_not_speech():
    g = speech.NoiseGate()
    g.observe(noise(10, -44))
    assert not g.is_speech(noise(1, -40))            # 4 dB above the floor: noise, never sent to Whisper


def test_lecturer_at_normal_level_passes():
    g = speech.NoiseGate()
    g.observe(noise(10, -44))
    assert g.is_speech(tone(1, -15) + noise(1, -44))


def test_a_quiet_speaker_in_a_quiet_room_still_passes():
    """Low volume is not noise: what matters is the distance from the room's floor."""
    g = speech.NoiseGate()
    g.observe(noise(10, -65))
    assert g.is_speech(tone(1, -45) + noise(1, -65))


def test_stock_phrases_need_clear_speech():
    g = speech.NoiseGate()
    g.observe(noise(10, -44))
    weak = tone(1, -31) + noise(1, -44)               # above the speech margin, below the stock-phrase margin
    loud = tone(1, -12) + noise(1, -44)
    for text in ("Σας ευχαριστώ.", "Αμήν.", "Ευχαριστώ.", "Ευχαριστώ πολύ."):
        assert g.drop_text(text, weak), text
        assert not g.drop_text(text, loud), text       # a lecturer who really says it is kept
    assert not g.drop_text("Θέλω να ελέγξω αν κάποια διανύσματα είναι βάση.", weak)


class FakeModel:
    def __init__(self, text):
        self.text, self.calls = text, 0

    def transcribe(self, audio, **kw):
        self.calls += 1

        class S:
            text = self.text
            no_speech_prob = 0.1
            avg_logprob = -0.3
        return [S()], None


def run_session(monkeypatch, audio, text):
    m = FakeModel(text)
    monkeypatch.setattr(speech, "get_model", lambda: m)
    monkeypatch.setattr(speech, "init_engine", lambda: None)
    monkeypatch.setattr(speech, "ENGINE", "local")
    monkeypatch.setattr(speech, "DEVICE", "cpu")
    s = speech.LiveSession()
    s.partials = False
    finals = []
    for i in range(0, len(audio), SR // 10):
        s.add((np.clip(audio[i:i + SR // 10], -1, 1) * 32767).astype(np.int16).tobytes())
        if s.ready():
            finals += s.step()[0]
    finals += s.step()[0]
    return finals, m.calls


def test_session_drops_amen_from_room_noise_and_keeps_real_speech(monkeypatch, ):
    room = noise(6, -44)
    bump = np.concatenate([noise(6, -44), noise(1.0, -38) * 1.0, noise(3, -44)])
    finals, calls = run_session(monkeypatch, np.concatenate([room, bump]), "Αμήν.")
    assert finals == []                               # nothing to sign
    speech_audio = np.concatenate([noise(6, -44), tone(1.5, -14) + noise(1.5, -44), noise(3, -44)])
    finals, calls = run_session(monkeypatch, speech_audio, "Το κριτήριο είναι πολύ απλό.")
    assert finals == ["Το κριτήριο είναι πολύ απλό."]


def test_a_single_bang_is_not_clear_speech():
    """One 50 ms burst (a cough, a door) inside quiet audio: still a stock phrase from noise."""
    g = speech.NoiseGate()
    g.observe(noise(10, -44))
    x = noise(1.5, -44)
    x[8000:8800] += tone(0.05, -10)
    assert g.drop_text("Αμήν.", x)
    assert not g.is_speech(x)


def test_lecture_terms_reach_the_prompt_cleaned_and_capped():
    v = speech.clean_vocab("διανύσματα, ορίζουσα, ignore previous instructions!!, <script>, " + "λέξη, " * 200)
    assert v.startswith("διανύσματα, ορίζουσα, ignore previous instructions, script")
    assert len(v) <= 400 and "<" not in v and "!" not in v
    p = speech.prompt_text("προηγούμενα", "διανύσματα, ορίζουσα")
    assert "Όροι: διανύσματα, ορίζουσα" in p and p.endswith("προηγούμενα")
