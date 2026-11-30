"""Measures what SignBridge actually does to a piece of Greek, before anyone changes anything.

Why this exists
---------------
Until now the only number the project reported was `coverage`: the share of tokens that had a file
to play. That answers "did the character move?" and nothing else. It does not say how much of the
input was spelled out letter by letter instead of signed, and it does not say whether the character
can keep up with the speaker at all. Both of those decide whether a demo works, and neither was
being measured, so every decision about what to build next was being made blind.

This reports four things, and they are meant to be read together:

  signs available   the old `coverage`, named honestly: tokens with a recording
  fingerspelled     share of tokens, AND share of signing TIME, spent spelling
  signing time      how long the character needs, against how long the speech lasted
  missing words     what to record or import next, most costly first

The timing model is copied from web/signplayer.js, so the estimate is what the character really
does rather than a guess. If that file changes, change the constants here too.

Nothing here is a translation-quality measure. None of these four numbers say the output MEANS the
right thing - only a Deaf GSL signer watching the character can say that. Do not put any of these
on a slide with the word "accuracy" next to it.

Run it from the project folder:

    python tools/benchmark.py "Καλημέρα σε όλους, ξεκινάμε το μάθημα."
    python tools/benchmark.py --file subs.txt
    python tools/benchmark.py --srt lecture.srt
    python tools/benchmark.py --audio lecture.mp3
    python tools/benchmark.py --youtube https://www.youtube.com/watch?v=...
    python tools/benchmark.py --json out.json

--audio runs the project's own speech recognition first, so it measures the whole chain, speech
errors included, exactly as a live audience would get it.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Windows writes to a file in cp1252 when output is redirected (catchup.bat > file): no Greek. Force UTF-8.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.join(ROOT, "server"))

import lemma  # noqa: E402
import matcher  # noqa: E402

# ---- what the character does with each kind of token, in milliseconds.
# Taken from web/signplayer.js: perform(), play() and the fingerspelling loop.
LETTER_MS = 850                 # each letter is moved into shape and held
FIRST_LETTER_EXTRA_MS = 450     # the first one also waits for the arm to come up
REPEAT_LETTER_MS = 220          # the fingers open between two of the same letter
WORD_CARD_MS = 900              # a known sign with nothing recorded and no letters either
SPELL_MAX_SPEED = 1.2           # spelling never speeds up past this, however far behind we are
DEFAULT_SIGN_MS = 1200          # only used if a pose file cannot be read
WPM = 140                       # spoken Greek, words per minute, for sources with no timing


def group_key(word):
    """All the forms of one word, under one key.

    "πίνακα" and "πίνακας" are the same word and used to be reported as two separate problems, so
    the thing the lecture actually needed most looked like two middling ones. The dictionary form
    groups them; where the tables cannot place a word, its old suffix stem still does.
    """
    w = matcher.normalize(word)
    base = lemma.lemmas(word)
    return matcher.normalize(base[0]) if base else matcher.stem(w)


def pose_ms(pose_url, cache={}):
    """How long a recorded sign takes to play: its own frames at its own frame rate."""
    if pose_url in cache:
        return cache[pose_url]
    path = os.path.join(ROOT, "server", "signs", "poses", os.path.basename(pose_url))
    ms = DEFAULT_SIGN_MS
    try:
        with open(path, encoding="utf-8") as fh:
            clip = json.load(fh)
        n, fps = len(clip.get("frames") or []), clip.get("fps") or 25
        if n:
            ms = 1000.0 * n / fps
    except (OSError, ValueError):
        pass
    cache[pose_url] = ms
    return ms


def spell_ms(letters):
    """Fingerspelling a word, letter by letter, the way the player paces it."""
    total, prev = 0.0, None
    for i, L in enumerate(letters):
        if L.get("pose"):
            total += (LETTER_MS + (FIRST_LETTER_EXTRA_MS if i == 0 else 0)) / SPELL_MAX_SPEED
            if prev is not None and prev == L.get("ch"):
                total += REPEAT_LETTER_MS
        else:
            total += 700 / SPELL_MAX_SPEED
        prev = L.get("ch")
    return total


def token_ms(t):
    """(milliseconds, how it was performed) for one token."""
    if t["type"] == "sign" and t.get("pose"):
        ms = pose_ms(t["pose"])
        if ms < 800:                  # web/signplayer.js sbSignTiming: short signs slowed to 0.8 s + 150 ms hold
            ms = ms / max(0.5, ms / 800) + 150
        return ms, "signed"
    if t["type"] == "sign" and t.get("clip"):
        return DEFAULT_SIGN_MS, "signed"
    letters = t.get("letters") or []
    if letters and any(L.get("pose") for L in letters):
        return spell_ms(letters), "spelled"
    return WORD_CARD_MS, "card"


def measure(text, spoken_s=None, wpm=WPM):
    """Run the real pipeline over `text` and total up what the character would do."""
    lib = matcher.SignLibrary()
    tokens = lib.match(text)
    kinds, ms = Counter(), Counter()
    # Two different jobs, counted apart: a word with no sign at all needs someone to invent or
    # import one, while a word the library already knows needs only a recording. Lumping them
    # together, as this used to, put recordings at the top of a list labelled "missing words".
    cost, times, shown, needs_recording = Counter(), Counter(), {}, {}
    for t in tokens:
        d, kind = token_ms(t)
        d += (t.get("hold") or 0) + (t.get("pause") or 0)
        kinds[kind] += 1
        ms[kind] += d
        if kind == "signed":
            continue
        word = str(t.get("word", ""))
        key = group_key(word)
        # Ranked by the seconds it costs, not by how often it appears: a long word we miss six
        # times delays the character more than a short one we miss ten times.
        cost[key] += d / 1000.0
        times[key] += 1
        shown.setdefault(key, matcher.normalize(word))
        if t["type"] == "sign":
            needs_recording[key] = t.get("gloss") or ""
    n = len(tokens)
    words = len(re.findall(r"\w+", text))
    if spoken_s is None:
        spoken_s = words / wpm * 60 if words else 0.0
    sign_s = sum(ms.values()) / 1000.0
    return {
        "tokens": n,
        "words_in": words,
        "signs_available_pct": matcher.coverage(tokens),
        "spelled_pct": round(100 * kinds["spelled"] / n, 1) if n else 0.0,
        "card_pct": round(100 * kinds["card"] / n, 1) if n else 0.0,
        "spelled_time_pct": round(100 * ms["spelled"] / sum(ms.values()), 1) if sum(ms.values()) else 0.0,
        "signing_s": round(sign_s, 1),
        "spoken_s": round(spoken_s, 1),
        "behind_ratio": round(sign_s / spoken_s, 2) if spoken_s else None,
        "spoken_time_known": spoken_s is not None,
        "missing": [(shown[k], times[k]) for k, _ in cost.most_common(40)],
        "needs_a_recording": [
            {"word": shown[k], "gloss": needs_recording[k], "times": times[k], "seconds": round(cost[k], 1)}
            for k, _ in cost.most_common() if k in needs_recording][:40],
        "needs_a_sign": [
            {"word": shown[k], "times": times[k], "seconds": round(cost[k], 1)}
            for k, _ in cost.most_common() if k not in needs_recording][:40],
    }


# ---- reading sources -------------------------------------------------------
# Subtitle timestamps, in both shapes they come in: 00:01:02,500 (srt) and 01:02.500 (vtt, which
# drops the hour when there is none).
TIME = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d\d)[,.](\d{1,3})")
NOT_SPEECH = re.compile(r"^(WEBVTT|Kind:|Language:|NOTE\b|STYLE\b|\d+$)")
TAGS = re.compile(r"<[^>]+>")


def read_srt(path):
    """Subtitle file -> (all the text, how many seconds of speech it covers).

    Auto-generated subtitles repeat each line as the next one builds up, so the same words would be
    counted several times; identical consecutive lines are therefore kept only once.
    """
    raw = open(path, encoding="utf-8-sig", errors="replace").read()
    stamps = [float(h or 0) * 3600 + float(m) * 60 + float(sec) + float(ms.ljust(3, "0")) / 1000
              for h, m, sec, ms in TIME.findall(raw)]
    lines, last = [], None
    for ln in raw.splitlines():
        ln = TAGS.sub("", ln).strip()
        if not ln or "-->" in ln or NOT_SPEECH.match(ln):
            continue
        if ln != last:
            lines.append(ln)
            last = ln
    span = (max(stamps) - min(stamps)) if len(stamps) >= 2 else None
    return " ".join(lines), span


def ytdl(url, opts, what):
    """Downloads with the same yt-dlp settings the app itself uses (see server/app.py)."""
    import shutil
    try:
        import yt_dlp
    except ImportError:
        sys.exit("yt-dlp is not installed. Run server/setup.bat again.")
    if not next((n for n in ("deno", "node") if shutil.which(n)), None):
        print("  note: YouTube needs Deno or Node installed, or the download may fail.", flush=True)
    print(f"  fetching {what} from YouTube ...", flush=True)
    base = {"quiet": True, "no_warnings": True, "js_runtimes": {"deno": {}, "node": {}}}
    with yt_dlp.YoutubeDL({**base, **opts}) as ydl:
        return ydl.extract_info(url, download=True)


def youtube_audio(url, dest):
    """One video's audio, so the whole chain can be measured on it, speech errors included."""
    info = ytdl(url, {"format": "bestaudio[ext=m4a]/bestaudio/best", "noplaylist": True,
                      "outtmpl": os.path.join(dest, "audio.%(ext)s")}, "audio")
    got = [os.path.join(dest, f) for f in os.listdir(dest)]
    if not got:
        sys.exit("yt-dlp downloaded nothing.")
    return max(got, key=os.path.getsize), (info or {}).get("title") or url


def youtube_subs(url, dest, lang="el"):
    """Greek subtitles for a video, playlist or channel.

    Subtitles rather than audio on purpose: the question here is which words come up and how often,
    and subtitles give hours of that in seconds, where transcribing the same hours would take most
    of a night. They are left in whatever format YouTube hands over - read_srt understands both srt
    and vtt - so no ffmpeg conversion step is needed.
    """
    ytdl(url, {"skip_download": True, "writesubtitles": True, "writeautomaticsub": True,
               "subtitleslangs": [lang, f"{lang}.*"], "subtitlesformat": "srt/vtt/best",
               "ignoreerrors": True,
               "outtmpl": os.path.join(dest, "%(id)s.%(ext)s")}, f"{lang} subtitles")
    got = [os.path.join(dest, f) for f in sorted(os.listdir(dest))
           if os.path.splitext(f)[1].lower() in (".srt", ".vtt")]
    if not got:
        sys.exit(f"That link has no {lang} subtitles. Use --audio or benchmark --youtube instead.")
    print(f"  got {len(got)} subtitle file(s)", flush=True)
    return got


def read_audio(path):
    """Audio or video -> (what was heard, how many seconds of speech).

    Uses the project's own recogniser, so the measurement includes whatever it got wrong - which is
    the point: that is what an audience would actually receive.
    """
    import speech
    audio = speech.load_audio(path)
    speech.init_engine()
    print(f"  transcribing {len(audio) / speech.SR:.0f}s of audio with {speech.describe()} ...",
          flush=True)
    said = []
    speech.transcribe_audio(audio, on_segment=lambda start, end, text: said.append(text))
    return " ".join(said), len(audio) / speech.SR


def report(r, title):
    pct = lambda v: f"{v:5.1f}%"
    print(f"\n=== {title} ===")
    print(f"  words in              {r['words_in']}")
    print(f"  sign tokens out       {r['tokens']}")
    print(f"  signs available      {pct(r['signs_available_pct'])}   (tokens with a recording)")
    print(f"  fingerspelled        {pct(r['spelled_pct'])}   of tokens")
    print(f"  fingerspelled        {pct(r['spelled_time_pct'])}   of the character's TIME")
    if r["card_pct"]:
        print(f"  word card only       {pct(r['card_pct'])}   known sign, nothing recorded")
    print(f"  speech lasts          {r['spoken_s']}s")
    print(f"  character needs       {r['signing_s']}s")
    if r["behind_ratio"]:
        verdict = "keeps up" if r["behind_ratio"] <= 1 else f"{r['behind_ratio']}x too slow"
        print(f"  ->                    {verdict}")
    if r.get("needs_a_recording"):
        print("\n  record these - the sign is already chosen, nothing is recorded:")
        for e in r["needs_a_recording"][:8]:
            print(f"    {e['seconds']:7.0f}s saved  {e['times']:4d}x  {e['gloss']:<16} ({e['word']})")
    if r.get("needs_a_sign"):
        print("\n  no sign at all - these have to be invented or imported:")
        for e in r["needs_a_sign"][:12]:
            print(f"    {e['seconds']:7.0f}s saved  {e['times']:4d}x  {e['word']}")
    print("\n  None of these numbers is a measure of translation quality.")


def main():
    p = argparse.ArgumentParser(description="Measure what SignBridge does to a piece of Greek.")
    p.add_argument("text", nargs="?", help="Greek text, in quotes")
    p.add_argument("--file", help="a plain text file")
    p.add_argument("--srt", help="a subtitle file (.srt or .vtt): gives real speech timing")
    p.add_argument("--audio", help="an audio or video file: transcribed first, measures the whole chain")
    p.add_argument("--youtube", help="a YouTube link: downloads the audio and measures the whole chain")
    p.add_argument("--wpm", type=float, default=WPM, help=f"words per minute when there is no timing (default {WPM})")
    p.add_argument("--json", help="also write the numbers to this file")
    a = p.parse_args()

    spoken = None
    if a.youtube:
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            path, title = youtube_audio(a.youtube, tmp)
            text, spoken = read_audio(path)
    elif a.audio:
        text, spoken = read_audio(a.audio)
        title = os.path.basename(a.audio)
    elif a.srt:
        text, spoken = read_srt(a.srt)
        title = os.path.basename(a.srt)
    elif a.file:
        text, title = open(a.file, encoding="utf-8-sig", errors="replace").read(), os.path.basename(a.file)
    elif a.text:
        text, title = a.text, "text"
    else:
        p.error("give some text, --file, --srt, --audio or --youtube")
    r = measure(text, spoken_s=spoken, wpm=a.wpm)
    report(r, title)
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
        print(f"\n  numbers written to {a.json}")


if __name__ == "__main__":
    main()
