"""The measuring tools.

These pin the timing model, because every later claim about speed rests on it. They deliberately
do NOT pin percentages: the library grows as signs are imported, so a test that froze today's
coverage would fail on a machine that had done more work than this one.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "server"))

import benchmark  # noqa: E402
import vocab_mine  # noqa: E402

SAMPLE = os.path.join(ROOT, "tools", "testdata", "sample_el.srt")


def spelled(word, repeat=False):
    return [{"ch": c, "pose": "/poses/letter-alpha.json"} for c in word]


def test_a_letter_costs_what_the_player_gives_it():
    """850 ms a letter, 450 more for the first one, all of it at the spelling speed cap."""
    one = benchmark.spell_ms(spelled("A"))
    assert round(one) == round((850 + 450) / 1.2)
    three = benchmark.spell_ms(spelled("ABC"))
    assert round(three) == round((850 + 450 + 850 + 850) / 1.2)


def test_the_same_letter_twice_costs_extra():
    """The fingers have to open in between, so AA is dearer than AB."""
    assert benchmark.spell_ms(spelled("AA")) == benchmark.spell_ms(spelled("AB")) + 220


def test_a_letter_with_no_pose_falls_back():
    assert benchmark.spell_ms([{"ch": "A", "pose": None}]) == 700 / 1.2


def test_a_recorded_sign_costs_its_own_frames():
    """A clip's length is its frames at its own frame rate, not a guess."""
    ms = benchmark.pose_ms("/poses/letter-alpha.json")
    clip = json.load(open(os.path.join(ROOT, "server", "signs", "poses", "letter-alpha.json"), encoding="utf-8"))
    assert round(ms) == round(1000 * len(clip["frames"]) / clip["fps"])


def test_an_unreadable_pose_does_not_crash_the_run():
    assert benchmark.pose_ms("/poses/there-is-no-such-sign.json") == benchmark.DEFAULT_SIGN_MS


def test_how_each_kind_of_token_is_counted():
    assert benchmark.token_ms({"type": "sign", "pose": "/poses/letter-alpha.json"})[1] == "signed"
    assert benchmark.token_ms({"type": "sign", "pose": None, "clip": "/clips/x.mp4"})[1] == "signed"
    assert benchmark.token_ms({"type": "spell", "letters": spelled("AB")})[1] == "spelled"
    card = benchmark.token_ms({"type": "sign", "pose": None, "clip": None, "letters": []})
    assert card == (benchmark.WORD_CARD_MS, "card")


def test_subtitles_give_real_speech_timing():
    text, span = benchmark.read_srt(SAMPLE)
    assert span == 20.0, "the fixture covers twenty seconds of speech"
    assert "ασφάλεια" in text and "-->" not in text and "00:00" not in text


def test_a_measurement_adds_up():
    text, span = benchmark.read_srt(SAMPLE)
    r = benchmark.measure(text, spoken_s=span)
    assert r["tokens"] > 0 and r["words_in"] > r["tokens"], "function words are dropped"
    assert r["spoken_s"] == 20.0
    assert 0 <= r["signs_available_pct"] <= 100
    assert abs(r["signs_available_pct"] + r["spelled_pct"] + r["card_pct"] - 100) < 0.4
    assert abs(r["behind_ratio"] - r["signing_s"] / r["spoken_s"]) <= 0.01   # signing_s is itself rounded to 0.1 s


def test_text_with_no_timing_is_estimated_not_invented():
    """With no subtitles there is no real speech clock, so one is stated and used openly."""
    r = benchmark.measure("Καλημέρα σε όλους", wpm=120)
    assert r["spoken_s"] == round(3 / 120 * 60, 1)


def test_the_worklist_is_ranked_by_cost_not_by_frequency():
    r = vocab_mine.mine([SAMPLE], top=50)
    assert r["files"] == 1 and r["tokens"] > 0
    secs = [w["seconds_spelling"] for w in r["worklist"]]
    assert secs == sorted(secs, reverse=True), "most expensive word first"
    assert all(w["times"] >= 1 and w["written"] for w in r["worklist"])
    assert abs(sum(secs) - r["seconds_spelling_total"]) < 1.0 or len(r["worklist"]) == 50


def test_the_worklist_skips_words_we_can_already_sign():
    """Whatever is signed costs nothing to spell, so it must never reach the worklist."""
    r = vocab_mine.mine([SAMPLE], top=200)
    assert all(w["seconds_spelling"] > 0 for w in r["worklist"])


def test_webvtt_is_read_too(tmp_path):
    """yt-dlp hands back .vtt as often as .srt: no hour field, tags inside, a WEBVTT header."""
    p = tmp_path / "auto.vtt"
    p.write_text("WEBVTT\nKind: captions\nLanguage: el\n\n"
                 "00:02.000 --> 00:06.000\n<c>Καλημέρα</c> σε όλους\n\n"
                 "00:06.000 --> 00:12.500\nτο μάθημα ξεκινά\n", encoding="utf-8")
    text, span = benchmark.read_srt(str(p))
    assert span == 10.5
    assert text == "Καλημέρα σε όλους το μάθημα ξεκινά"


def test_rolling_captions_are_not_counted_twice():
    """Auto captions repeat the line as it builds, which would inflate every word count."""
    import tempfile, os as _os
    fd, path = tempfile.mkstemp(suffix=".srt", text=True)
    with _os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write("1\n00:00:00,000 --> 00:00:02,000\nη ασφάλεια\n\n"
                 "2\n00:00:02,000 --> 00:00:04,000\nη ασφάλεια\n\n"
                 "3\n00:00:04,000 --> 00:00:06,000\nστα δίκτυα\n")
    try:
        text, span = benchmark.read_srt(path)
        assert text == "η ασφάλεια στα δίκτυα" and span == 6.0
    finally:
        _os.unlink(path)


# ---------------------------------------------------------------------------
# These exist because an edit once deleted three functions from benchmark.py and every test still
# passed: the deleted ones only ran with a network, so nothing covered them, and the tool broke in
# the user's hands. The first test needs no network and would have caught it on its own.

def _calls_that_go_nowhere(path):
    """Every function this module calls by name must actually exist somewhere it can see."""
    import ast
    import builtins
    tree = ast.parse(open(path, encoding="utf-8").read())
    known = set(dir(builtins))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            known.add(node.name)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            known.update((a.asname or a.name).split(".")[0] for a in node.names)
        elif isinstance(node, ast.Assign):
            known.update(t.id for t in node.targets if isinstance(t, ast.Name))
    bad = []
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        args = fn.args
        local = {a.arg for a in list(args.args) + list(args.kwonlyargs) + list(args.posonlyargs)}
        for extra in (args.vararg, args.kwarg):
            if extra:
                local.add(extra.arg)
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                local.add(n.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                local.update((a.asname or a.name).split(".")[0] for a in n.names)
            elif isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                local.add(n.name)
        for n in ast.walk(fn):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
                if n.func.id not in known and n.func.id not in local:
                    bad.append(f"line {n.lineno}: {fn.name}() calls {n.func.id}(), which is gone")
    return bad


def test_the_tools_do_not_call_anything_that_is_missing():
    for mod in (benchmark, vocab_mine):
        assert not _calls_that_go_nowhere(mod.__file__), mod.__file__


def test_subtitles_are_collected_whatever_format_youtube_sends(tmp_path, monkeypatch):
    """srt or vtt, both are read, so nothing has to be converted with ffmpeg."""
    def fake(url, opts, what):
        d = os.path.dirname(opts["outtmpl"])
        open(os.path.join(d, "aaa.el.vtt"), "w", encoding="utf-8").write(
            "WEBVTT\n\n00:01.000 --> 00:03.000\nγεια σας\n")
        open(os.path.join(d, "bbb.el.srt"), "w", encoding="utf-8").write(
            "1\n00:00:01,000 --> 00:00:03,000\nκαλησπέρα\n")
        open(os.path.join(d, "thumb.jpg"), "w").write("x")
        return {}
    monkeypatch.setattr(benchmark, "ytdl", fake)
    got = benchmark.youtube_subs("https://example.invalid/v", str(tmp_path))
    assert [os.path.basename(g) for g in got] == ["aaa.el.vtt", "bbb.el.srt"]


def test_no_subtitles_stops_with_an_explanation(tmp_path, monkeypatch):
    monkeypatch.setattr(benchmark, "ytdl", lambda *a, **k: {})
    try:
        benchmark.youtube_subs("https://example.invalid/v", str(tmp_path))
    except SystemExit as e:
        assert "subtitles" in str(e)
    else:
        raise AssertionError("it should stop, not carry on with nothing")


def test_downloaded_audio_is_the_real_file_not_a_leftover(tmp_path, monkeypatch):
    """yt-dlp picks its own extension, and leaves small scraps behind: take the biggest."""
    def fake(url, opts, what):
        d = os.path.dirname(opts["outtmpl"])
        open(os.path.join(d, "audio.m4a"), "wb").write(b"0" * 5000)
        open(os.path.join(d, "audio.part"), "wb").write(b"0" * 10)
        return {"title": "Μια διάλεξη"}
    monkeypatch.setattr(benchmark, "ytdl", fake)
    path, title = benchmark.youtube_audio("https://example.invalid/v", str(tmp_path))
    assert os.path.basename(path) == "audio.m4a" and title == "Μια διάλεξη"


def test_vocab_mine_reads_what_youtube_gave_it(tmp_path, monkeypatch, capsys):
    """The whole --youtube path of vocab_mine, with only the download faked."""
    monkeypatch.setattr(benchmark, "youtube_subs", lambda url, dest, lang: [SAMPLE])
    monkeypatch.setattr(sys, "argv", ["vocab_mine.py", "--youtube", "https://example.invalid/v",
                                      "--keep", str(tmp_path), "--top", "5"])
    vocab_mine.main()
    out = capsys.readouterr().out
    assert "read 1 file(s)" in out and "not signed" in out


def test_the_forms_of_one_word_are_counted_as_one_problem():
    """The first real lecture reported "πινακα" 37 times and "πινακασ" 31 times as two separate
    problems. They are one word, 89 times, and ranking them apart hid the thing to fix first."""
    assert benchmark.group_key("πίνακα") == benchmark.group_key("πίνακας")
    assert benchmark.group_key("μπορείς") == benchmark.group_key("μπορούμε")


def test_a_word_the_tables_cannot_place_still_groups_by_its_stem():
    assert benchmark.group_key("φλαρπάκια") == benchmark.group_key("φλαρπάκι")


def test_the_report_keeps_recordings_apart_from_missing_vocabulary():
    """Two different jobs for two different people: one needs a signer in front of a camera, the
    other needs a sign to exist at all. The old single list put recordings at the top."""
    r = benchmark.measure("Αυτό είναι ένα φλαρπ και ένα γκρουμπ.")
    assert "needs_a_recording" in r and "needs_a_sign" in r
    invented = {e["word"] for e in r["needs_a_sign"]}
    assert "φλαρπ" in invented and "γκρουμπ" in invented
    for e in r["needs_a_recording"]:
        assert e["gloss"], "a recording entry has to name the sign that is waiting for one"
    assert not ({e["word"] for e in r["needs_a_recording"]} & invented)


def test_the_lists_are_ranked_by_seconds_not_by_how_often_a_word_appears():
    r = benchmark.measure("ναι ναι ναι ναι ναι φλαρπαδοκαμπανοειδες")
    pairs = r["needs_a_sign"]
    assert [e["seconds"] for e in pairs] == sorted((e["seconds"] for e in pairs), reverse=True)


def test_the_comparison_tool_lists_only_real_disagreements():
    sys.path.insert(0, os.path.join(os.path.dirname(benchmark.__file__)))
    import compare_matchers
    import matcher
    lib = matcher.SignLibrary()
    rows, so, sn = compare_matchers.compare(lib, "πάρα πολύ ωραία και θα σας πω αυτό")
    words = {r[1]: r for r in rows}
    assert "πάρα" in words and words["πάρα"][2] == "ΠΑΙΡΝΩ" and words["πάρα"][3] is None
    assert "πω" in words and words["πω"][3] == "ΛΕΩ"
    for n, raw, og, ng in rows:
        assert og != ng


def test_collecting_transcripts_survives_one_bad_link(tmp_path):
    sys.path.insert(0, os.path.dirname(benchmark.__file__))
    import collect_transcripts

    def fetch(link, tmp):
        if "bad" in link:
            raise RuntimeError("video unavailable")
        return os.path.join(tmp, "a.m4a"), "Γραμμική Άλγεβρα 1"

    saved = collect_transcripts.collect(["good1", "bad", "good2"], str(tmp_path),
                                        fetch=fetch, listen=lambda p: ("ένα δύο τρία", 3.0))
    assert len(saved) == 2
    assert all(open(f, encoding="utf-8").read() == "ένα δύο τρία" for f in saved)
    assert not any(".." in os.path.basename(f) or "/" in os.path.basename(f) for f in saved)
