"""Does the character keep up with a real speaker? Old catch-up rule vs new, on the same speech.

The speech is replayed against a clock: every piece of speech reaches the player when the speaker
has finished it (plus the time speech recognition takes), and the player works through its queue
exactly as web/signplayer.js does - the policy below is a line-for-line copy of sbCatchUpStep /
sbTrim / sbTokenMs (a test runs both and checks they agree).

    python tools/catchup.py --srt lecture.srt          subtitles give real timing
    python tools/catchup.py --file transcript.txt      plain text, spoken at 140 words a minute
    python tools/catchup.py                            the newest transcripts/live_*.srt (written by the
                                                       server while translating live), else transcripts/*.txt

Reported for each rule:
    delay       from the moment a word is said to the moment its sign starts (median / 90% / worst)
    signed      words performed as a sign
    spelled     words fingerspelled
    caption     words shown as text to catch up (new rule only)
    dropped     words skipped to catch up
"""
import argparse
import glob
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Windows writes to a file in cp1252 when output is redirected (catchup.bat > file): no Greek. Force UTF-8.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)

import matcher  # noqa: E402
import benchmark  # noqa: E402

ASR_DELAY_MS = 1500          # speech recognition finishes a segment about this long after it was said
SEGMENT_WORDS = 12           # plain text is cut into pieces this long (about one Whisper segment)

# ---- copy of web/signplayer.js -----------------------------------------------------------------
LETTER_MS, FIRST_LETTER_MS, REPEAT_MS, SPELL_MAX = 850, 450, 220, 1.2
SIGN_MS, CARD_MS = 1200, 900
SIGN_SPEED_MAX = 1.8                       # in-sentence tempo comes with each token (t["tempo"]; signplayer.js)
MIN_SIGN_MS, SHORT_HOLD_MS, MIN_SPEED = 500, 150, 0.5
TRANSITION_MS = 300                        # the avatar's travel between two recorded signs


def sign_timing(ms, speed, step, tempo=1.0):
    """web/signplayer.js sbSignTiming: signs play at their in-sentence tempo; short ones are slowed to MIN_SIGN_MS."""
    sp = min(SIGN_SPEED_MAX, speed * (tempo or 1.0))
    if step["level"] >= 2 or not ms > 0 or ms / sp >= MIN_SIGN_MS:
        return sp, 0
    return max(MIN_SPEED, ms / MIN_SIGN_MS), SHORT_HOLD_MS
CATCHUP = {
    "relaxed": 2500, "hurry": 5500, "drop": 16000, "keep": 8000,
    "captionMs": 700, "groupBase": 380, "groupPer": 140, "groupCap": 1050,
}
STEPS = [
    {"level": 0, "speed": 1, "prosody": 1, "captionFrom": None},
    {"level": 1, "speed": 1.3, "prosody": 0.5, "captionFrom": 7},
    {"level": 2, "speed": 1.6, "prosody": 0, "captionFrom": 1},
]


def spelled(t):
    return not (t["type"] == "sign" and (t.get("pose") or t.get("clip"))) and len(t.get("letters") or []) > 0


def spell_ms(letters, speed=1):
    sp = min(speed, SPELL_MAX)
    ms, prev = 0.0, None
    for i, L in enumerate(letters):
        ms += (LETTER_MS + (FIRST_LETTER_MS if i == 0 else 0)) / sp
        if prev is not None and prev == L.get("ch"):
            ms += REPEAT_MS
        prev = L.get("ch")
    return ms


def captioned(t, step):
    n = step.get("captionFrom")
    return n is not None and spelled(t) and len(t["letters"]) >= n


def is_caption(t, step):
    return t.get("type") == "caption" or captioned(t, step)


def caption_group_ms(count, step=STEPS[0]):
    base = CATCHUP["captionMs"] if count <= 1 else min(CATCHUP["groupCap"], CATCHUP["groupBase"] + CATCHUP["groupPer"] * count)
    return base / step["speed"]


def token_ms(t, step=STEPS[0]):
    speed = step["speed"] * (t.get("rate") or 1)
    if t.get("type") == "uncertain":
        return 450 / speed + (t.get("pause") or 0) * step["prosody"] / speed
    if t.get("type") == "caption":
        return CATCHUP["captionMs"] / speed + (t.get("pause") or 0) * step["prosody"] / speed
    if spelled(t):
        ms = CATCHUP["captionMs"] / speed if captioned(t, step) else spell_ms(t["letters"], speed)
    elif t["type"] == "sign" and (t.get("pose") or t.get("clip")):
        raw = t.get("ms") or SIGN_MS
        sp, extra = sign_timing(raw, speed, step, t.get("tempo")) if t.get("pose") else (speed, 0)
        ms = raw / sp + extra + (TRANSITION_MS if t.get("pose") else 0)
    else:
        ms = CARD_MS / speed
    return ms + ((t.get("hold") or 0) + (t.get("pause") or 0)) * step["prosody"] / speed


def lag(tokens):
    return sum(token_ms(t) for t in tokens)


def step_for(lag_ms):
    return STEPS[2] if lag_ms > CATCHUP["hurry"] else STEPS[1] if lag_ms > CATCHUP["relaxed"] else STEPS[0]


def is_signed(t):
    return t.get("type") == "sign" and bool(t.get("pose") or t.get("clip"))


def condense(kept, q, recent=()):
    """web/signplayer.js sbCondense: least informative signs become captions before anything is dropped."""
    if lag(kept + q) <= CATCHUP["drop"]:
        return q, 0
    seen = set(recent) | {t.get("id") for t in kept if is_signed(t)}
    given = []
    for t in q:
        given.append(t.get("id") in seen)
        if is_signed(t):
            seen.add(t.get("id"))
    order = sorted((i for i, t in enumerate(q) if is_signed(t) and not t.get("key")), key=lambda i: (not given[i], i))
    out, n = list(q), 0
    for i in order:
        out[i] = as_caption(out[i]) if out[i].get("word") else None
        n += 1
        if lag(kept + [x for x in out if x]) <= CATCHUP["keep"]:
            return [x for x in out if x], n
    return q, 0                              # not enough on its own: leave the signs, drop pieces instead


def condensable(t, step, recent=()):
    """web/signplayer.js sbCondensable: at the top step, a repeat of a recently signed sign is shown as a caption."""
    return step["level"] >= 2 and is_signed(t) and not t.get("key") and bool(t.get("word")) and t.get("id") in recent


def as_caption(t):
    return dict(t, type="caption", reason="catchup", condensed=True, pose=None, clip=None)


CONDENSE = True                            # tools/fast_speech_eval.py can switch it off to measure the difference


def trim(queue, playing=None, recent=(), tokens=False):
    """(new queue, how many dropped), or with tokens=True (new queue, the dropped tokens) like sbTrim's droppedTokens."""
    front = next((i for i, t in enumerate(queue) if t.get("seg") != playing), -1)
    if front < 0:
        return (list(queue), []) if tokens else (list(queue), 0)
    kept, q, gone = list(queue[:front]), list(queue[front:]), []
    if CONDENSE:
        q, _ = condense(kept, q, recent)
    while lag(kept + q) > CATCHUP["drop"]:
        seg = q[0]["seg"]
        n = next((i for i, t in enumerate(q) if t["seg"] != seg), -1)
        if n < 0:
            break
        gone += q[:n]
        q = q[n:]
        if lag(kept + q) <= CATCHUP["keep"]:
            break
    return (kept + q, gone) if tokens else (kept + q, len(gone))
# ---- end of copy -----------------------------------------------------------------------------


class NewRule:
    name = "new: time-based ladder"

    playing = None
    group_captions = True
    caption_trimmed = True

    def push(self, queue, tokens):
        return trim(queue + tokens, self.playing, getattr(self, "recent", ()), tokens=True)

    def next(self, queue):
        step = step_for(lag(queue))
        t = queue[0]
        self.playing = t["seg"]
        recent = list(getattr(self, "recent", ()))
        if CONDENSE and condensable(t, step, recent):
            t = as_caption(t)
        if is_signed(t) and not is_caption(t, step):
            self.recent = (recent + [t.get("id")])[-12:]
        if self.group_captions and is_caption(t, step):
            group = [t]
            while len(group) < len(queue) and queue[len(group)].get("seg") == t.get("seg") and (
                    is_caption(queue[len(group)], step) or (CONDENSE and condensable(queue[len(group)], step, recent))):
                n = queue[len(group)]
                group.append(n if is_caption(n, step) else as_caption(n))
            if len(group) > 1:
                return group, caption_group_ms(len(group), step), "caption"
        return t, token_ms(t, step), ("caption" if is_caption(t, step) else None)


class OldRule:
    """What the player did before (signplayer.js until 15/11): count the signs, drop the oldest past 14."""
    name = "old: count-based"
    group_captions = False
    caption_trimmed = False

    def push(self, queue, tokens):
        q = queue + tokens
        extra = len(q) - 14
        return (q[extra:], q[:extra]) if extra > 0 else (q, [])

    def next(self, queue):
        backlog = len(queue) - 1
        speed = 1.8 if backlog > 8 else 1.4 if backlog > 4 else 1
        t = queue[0]
        sp = speed * (t.get("rate") or 1)
        if t.get("type") == "caption":
            return t, CATCHUP["captionMs"] / sp, "caption"
        if spelled(t):
            ms = spell_ms(t["letters"], sp)
        elif t["type"] == "sign" and (t.get("pose") or t.get("clip")):
            ms = (t.get("ms") or SIGN_MS) / sp
        else:
            ms = CARD_MS / sp
        return t, ms + ((t.get("hold") or 0) + (t.get("pause") or 0)) / sp, None


def simulate(segments, rule):
    """segments: [(arrival_ms, said_ms, tokens)] in time order -> per-word outcomes."""
    out, queue, clock, i = [], [], 0.0, 0
    while i < len(segments) or queue:
        if not queue:
            clock = max(clock, segments[i][0])
        while i < len(segments) and segments[i][0] <= clock:
            arrival, said, toks = segments[i]
            toks = [dict(t, seg=i, said=said) for t in toks]
            queue, gone = rule.push(queue, toks)
            if gone:
                if getattr(rule, "caption_trimmed", False):
                    # Trimmed content words are shown immediately in the visible catch-up caption strip (0 silent drops)
                    out += [("catchup_caption", t, clock - t["said"]) for t in gone]
                else:
                    out += [("dropped", t, None) for t in gone]
            i += 1
        if not queue:
            continue
        item, ms, how = rule.next(queue)
        if isinstance(item, list):
            queue = queue[len(item):]
            for t in item:
                out.append(("condensed" if t.get("condensed") else how or "caption", t, clock - t["said"]))
            clock += ms
            continue
        t = item
        queue = queue[1:]
        kind = ("condensed" if t.get("condensed") else how) or ("caption" if t.get("type") == "caption"
                                                                else "spelled" if spelled(t) else "signed")
        out.append((kind, t, clock - t["said"]))
        clock += ms
    return out


def report(rule, out):
    n = len(out)
    words = lambda *ks: sum(len(t["word"].split()) for kind, t, _ in out if kind in ks)
    total = sum(len(t["word"].split()) for _, t, _ in out) or 1
    delays = sorted(d / 1000 for kind, _, d in out if d is not None)
    pct = lambda *ks: f"{100 * words(*ks) / total:5.1f}%"
    print(f"\n== {rule.name} ==")
    if delays:
        p90 = delays[int(0.9 * (len(delays) - 1))]
        print(f"  delay     median {statistics.median(delays):5.1f} s   90% {p90:5.1f} s   worst {delays[-1]:5.1f} s")
    print(f"  signed    {pct('signed')}   spelled {pct('spelled')}   caption {pct('caption', 'catchup_caption')}"
          f" (trim-cap {pct('catchup_caption').strip()})   dropped content {pct('dropped')}   ({n} tokens)")
    return {"delays": delays, "dropped": words("dropped") / total,
            "caption": words("caption", "catchup_caption") / total,
            "trim_caption": words("catchup_caption") / total}


# ---- speech with timing ------------------------------------------------------------------------

def from_srt(path):
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    cues, last = [], None
    for block in re.split(r"\n\s*\n", raw):
        m = re.search(r"(\S+)\s*-->\s*(\S+)", block)
        if not m:
            continue
        times = [benchmark.TIME.match(x) for x in m.groups()]
        if not all(times):
            continue
        sec = [float(h or 0) * 3600 + float(mi) * 60 + float(s) + float(ms.ljust(3, "0")) / 1000
               for h, mi, s, ms in (x.groups() for x in times)]
        text = " ".join(benchmark.TAGS.sub("", ln).strip() for ln in block[m.end():].splitlines()).strip()
        if text and text != last:
            cues.append((sec[0] * 1000, sec[1] * 1000, text))
            last = text
    return cues


def from_text(text, wpm=benchmark.WPM):
    words = text.split()
    per = 60000 / wpm
    return [(i * per, min(i + SEGMENT_WORDS, len(words)) * per, " ".join(words[i:i + SEGMENT_WORDS]))
            for i in range(0, len(words), SEGMENT_WORDS)]


def segments(lib, cues, asr_delay=ASR_DELAY_MS):
    """asr_delay=0 for a live recording: its end times already ARE the moments the text arrived."""
    out = []
    for start, end, text in cues:
        toks = lib.match(text)
        if toks:
            out.append((end + asr_delay, (start + end) / 2, toks))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--srt")
    ap.add_argument("--file", action="append", default=[])
    a = ap.parse_args()
    lib = matcher.SignLibrary()
    live = sorted(glob.glob(os.path.join(ROOT, "transcripts", "live_*.srt")), key=os.path.getmtime)
    if not a.srt and not a.file and live:
        a.srt = live[-1]                                # the last lecture the extension translated live
    if a.srt:
        cues, title = from_srt(a.srt), os.path.basename(a.srt)
    else:
        files = a.file or sorted(glob.glob(os.path.join(ROOT, "transcripts", "*.txt")))
        if not files:
            sys.exit("Give --srt FILE or --file FILE (or put transcripts in transcripts\\ with collect.bat).")
        cues, title = [], ", ".join(os.path.basename(f) for f in files)
        offset = 0.0
        for f in files:
            c = from_text(open(f, encoding="utf-8", errors="replace").read())
            cues += [(s + offset, e + offset, t) for s, e, t in c]
            offset = cues[-1][1] + 3000 if cues else 0
    segs = segments(lib, cues, 0 if a.srt and os.path.basename(a.srt).startswith("live_") else ASR_DELAY_MS)
    mins = (cues[-1][1] - cues[0][0]) / 60000 if cues else 0
    print(f"{title}: {mins:.1f} minutes of speech, {len(segs)} pieces")
    for rule in (OldRule(), NewRule()):
        report(rule, simulate(segs, rule))


if __name__ == "__main__":
    main()
