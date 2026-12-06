"""Left context for live phrases: words from the context audio are cut back off; context only right after speech."""
from types import SimpleNamespace as NS

import numpy as np

import speech


def seg(*words, no_speech=0.0, logprob=-0.2):
    return NS(words=[NS(word=w, start=a, end=b) for w, a, b in words], no_speech_prob=no_speech, avg_logprob=logprob,
              text="".join(w for w, _, _ in words), start=words[0][1], end=words[-1][2])


def test_only_words_after_the_context_are_kept():
    segs = [seg((" του", 0.2, 0.5), (" χώρου.", 0.55, 0.95), (" Μια", 1.05, 1.3)), seg((" βάση", 1.35, 1.8))]
    assert speech.keep_after(segs, 1.0) == "Μια βάση"
    assert speech.keep_after(segs, 0.0) == "του χώρου. Μια βάση"
    straddle = [seg((" διανύσματα", 0.7, 1.4))]          # mostly after the cut: it is this phrase's word
    assert speech.keep_after(straddle, 1.0) == "διανύσματα"


def _session(left=1.0):
    s = speech.LiveSession.__new__(speech.LiveSession)
    s.LEFT_CONTEXT = left
    s.buf = np.ones(speech.SR * 3, dtype=np.float32)
    s.offset = 10 * speech.SR
    s.tail = np.full(speech.SR, 0.5, dtype=np.float32)
    return s


def test_context_only_right_after_committed_speech(monkeypatch):
    monkeypatch.setattr(speech, "ENGINE", "local")
    s = _session()
    s.tail_end = s.offset                                  # the last phrase ended exactly where buf starts
    ctx = s._context(int(0.2 * speech.SR))                 # this phrase starts 0.2 s later
    assert len(ctx) == speech.SR and ctx[0] == 0.5 and ctx[-1] == 1.0   # end of the old phrase + the short gap
    assert s._context(int(1.5 * speech.SR)) is None        # a real pause before it: no context needed
    s.tail_end = None
    assert s._context(0) is None                           # nothing committed yet
    off = _session(left=0)
    off.tail_end = off.offset
    assert off._context(0) is None                         # SB_LEFT_CONTEXT=0: the old behaviour
