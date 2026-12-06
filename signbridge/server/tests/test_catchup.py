"""The catch-up rule: measured in time, a ladder of mild steps first, whole segments dropped last.

tools/catchup.py is a copy of the policy in web/signplayer.js (so it can be measured without a
browser); the last test runs the JavaScript itself with Node and checks that both agree.
"""
import json
import os
import shutil
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import catchup as cu  # noqa: E402

L = lambda word: [{"ch": c.upper()} for c in word]
SIGN = {"type": "sign", "word": "x", "gloss": "X", "pose": "/p.json", "ms": 1000}


def spell(word):
    return {"type": "spell", "word": word, "letters": L(word)}


def test_lag_is_time_not_a_count():
    long_word = [spell("γαστρεντερολογος")]
    signs = [dict(SIGN)] * 10
    assert cu.lag(long_word) > cu.lag(signs)


def test_the_ladder_goes_mildest_first():
    assert cu.step_for(1000)["level"] == 0
    assert cu.step_for(5000)["level"] == 1
    assert cu.step_for(9000)["level"] == 2 and cu.step_for(9000)["captionFrom"] == 1


def test_letters_are_never_rushed_past_one_point_two():
    assert cu.spell_ms(L("αβγ"), speed=3) == cu.spell_ms(L("αβγ"), speed=1.2)


def test_captions_grow_with_the_delay_and_never_replace_a_sign():
    on_time, near, far = cu.STEPS
    assert not cu.captioned(spell("δηλητηριαση"), on_time)       # on time: always fingerspelled
    assert cu.captioned(spell("δηλητηριαση"), near) and not cu.captioned(spell("είναι"), near)
    assert cu.captioned(spell("ναι"), far)
    assert not cu.captioned(dict(SIGN), far)


def test_dropping_takes_whole_segments_and_keeps_the_newest():
    old = [dict(spell("αααααααααα"), seg=1) for _ in range(3)]
    new = [dict(spell("δεν"), seg=2), dict(SIGN, seg=2)]
    q, dropped = cu.trim(old + new)
    assert dropped == 3 and q == new
    alone = [dict(spell("αααααααααααααααααααααααα"), seg=5)] * 3
    assert cu.trim(alone) == (alone, 0)               # never cut into the newest piece of speech


def test_the_rest_of_the_sentence_being_signed_is_never_dropped():
    """Found in the browser on 15/11: «δεν» was on the hands and the rest of its sentence was skipped."""
    playing = [dict(spell("χρειαζεται"), seg=3), dict(spell("φωτοαντιγραφο"), seg=3)]
    middle = [dict(spell("αααααααααααααααα"), seg=4)] * 2
    newest = [dict(SIGN, seg=5)]
    q, dropped = cu.trim(playing + middle + newest, playing=3)
    assert q[:2] == playing and q[-1] == newest[0] and dropped == 2


def test_new_rule_stays_closer_to_the_speaker_than_the_old_one():
    lib_like = [(i * 4000 + 1500, i * 4000, [spell("καλησπερα"), dict(SIGN), spell("μαθηματικα")]) for i in range(30)]
    worst = lambda rule: max(d for _, _, d in cu.simulate(lib_like, rule) if d is not None)
    assert worst(cu.NewRule()) < worst(cu.OldRule())
    assert worst(cu.NewRule()) < 20000


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the player's own code")
def test_python_copy_and_the_player_agree():
    toks = [spell("γαστρεντερολογος"), dict(SIGN, hold=300, pause=200), {"type": "sign", "word": "y", "gloss": "Y"},
            dict(spell("ναι"), rate=1.2), spell("αλλα")]
    queue = [dict(t, seg=i // 2) for i, t in enumerate(toks)] * 3
    js = """
const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.X={sbTokenMs,sbLag,sbCatchUpStep,sbTrim,SB_STEPS};',c);
const q=JSON.parse(process.argv[2]);const X=c.X;
console.log(JSON.stringify({ms:q.map(t=>X.SB_STEPS.map(s=>X.sbTokenMs(t,s))),lag:X.sbLag(q),
  steps:[1000,5000,9000].map(x=>X.sbCatchUpStep(x).level),trim:X.sbTrim(q).dropped,trim2:X.sbTrim(q,0).dropped}));"""
    out = json.loads(subprocess.run(["node", "-e", js, os.path.join(ROOT, "web", "signplayer.js"), json.dumps(queue)],
                                    capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    assert sum(out["ms"], []) == pytest.approx([cu.token_ms(t, s) for t in queue for s in cu.STEPS])
    assert out["lag"] == pytest.approx(cu.lag(queue))
    assert out["steps"] == [cu.step_for(x)["level"] for x in (1000, 5000, 9000)]
    assert out["trim"] == cu.trim(queue)[1] and out["trim2"] == cu.trim(queue, 0)[1]


def test_a_live_recording_replays_with_its_real_arrival_times(tmp_path, monkeypatch):
    sys.path.insert(0, os.path.join(ROOT, "server"))
    import app
    monkeypatch.setattr(app.time, "monotonic", iter([100.0, 101.5, 104.0]).__next__)
    r = app.LiveRecord(enabled=True)
    r.path = tmp_path / "live_test.srt"
    r.add("καλημέρα σε όλους")
    r.add("σήμερα   μιλάμε για πίνακες")
    assert cu.from_srt(str(r.path)) == [(0.0, 1500.0, "καλημέρα σε όλους"), (1500.0, 4000.0, "σήμερα μιλάμε για πίνακες")]


def test_demo_windows_are_30_to_60_seconds_and_do_not_overlap():
    import best_window
    import matcher
    cues = [(i * 5000.0, i * 5000.0 + 5000, "καλημέρα σε όλους σήμερα ξεκινάμε το μάθημα") for i in range(40)]
    picked = best_window.best(matcher.SignLibrary(), cues, top=3)
    assert len(picked) == 3
    spans = [(cues[i][0], cues[j][1]) for _, i, j in picked]
    assert all(30000 <= e - s <= 60000 for s, e in spans)
    assert all(a[1] <= b[0] or b[1] <= a[0] for k, a in enumerate(spans) for b in spans[k + 1:])


def test_a_window_of_misheard_words_and_names_counts_as_unclean():
    import best_window
    import matcher
    lib = matcher.SignLibrary()
    assert best_window.clean_share(lib, "Ο προγραμματισμός είναι το μέλλον και τα πάντα τρέχουν με υπολογιστές") > 0.9
    assert best_window.clean_share(lib, "Λέωνε τι κάνεις είναι το σήμερο πρωτογενναίο Άγγελε") < 0.7


def test_worklist_ranks_spelled_words_and_skips_names_numbers_and_english(tmp_path):
    import matcher
    import worklist
    lib_file = tmp_path / "library.json"
    poses_dir = tmp_path / "poses"
    poses_dir.mkdir()
    lib_file.write_text(json.dumps({"signs": [
        {"id": "mathima", "gloss": "ΜΑΘΗΜΑ", "words": ["μάθημα"]},
    ]}), encoding="utf-8")
    (poses_dir / "mathima.json").write_text(json.dumps({"fps": 25, "frames": [{}] * 25}), encoding="utf-8")
    lib = matcher.SignLibrary(lib_file)
    cost, forms, _, _ = worklist.rank(
        lib,
        ["ο προγραμματισμός και το μάθημα με τον Κωνσταντίνο σε C και 32 bytes", "προγραμματισμός"],
    )
    assert cost and max(cost, key=cost.get) == next(k for k in cost if "προγραμματισμ" in "".join(forms[k]))
    assert not any(w in ("μάθημα", "κωνσταντίνο", "bytes", "32", "c") for k in forms for w in forms[k])


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the player's own code")
def test_short_signs_get_a_minimum_visible_time():
    short = {"type": "sign", "word": "1000", "gloss": "1000", "pose": "/poses/1000.json", "ms": 480, "tempo": 1.3}
    longer = dict(short, ms=1600)
    tr = cu.TRANSITION_MS
    assert cu.token_ms(short, cu.STEPS[0]) == pytest.approx(500 + 150 + tr)   # 0.48 s -> 0.5 s + hold (+ travel)
    assert cu.token_ms(longer, cu.STEPS[0]) == pytest.approx(1600 / 1.3 + tr)  # normal signs: in-sentence tempo
    assert cu.token_ms(short, cu.STEPS[2]) == pytest.approx(480 / 1.8 + tr)   # catching up: no slowing, tempo capped
    js = """
const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.X={sbTokenMs,SB_STEPS};',c);
const t=JSON.parse(process.argv[2]);console.log(JSON.stringify(c.X.SB_STEPS.map(s=>c.X.sbTokenMs(t,s))));"""
    out = json.loads(subprocess.run(["node", "-e", js, os.path.join(ROOT, "web", "signplayer.js"), json.dumps(short)],
                                    capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    assert out == pytest.approx([cu.token_ms(short, s) for s in cu.STEPS])


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the player's own code")
def test_trimmed_content_words_become_visible_captions_and_groups_agree_with_js():
    heavy = [(i * 2500 + 1500, i * 2500, [spell("μαθηματικα"), spell("πληροφορικη"), dict(SIGN)]) for i in range(12)]
    out = cu.simulate(heavy, cu.NewRule())
    assert not any(k == "dropped" for k, _, _ in out), "NewRule must never silently drop content words"
    assert any(k in ("caption", "catchup_caption") for k, _, _ in out)
    # Check JS sbCaptionGroupMs and sbTrim.droppedTokens match Python
    js = """
const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.X={sbCaptionGroupMs,sbTrim,SB_STEPS};',c);
const X=c.X;
const q=[{type:'spell',word:'αααααααααα',letters:Array(10).fill({ch:'Α'}),seg:1},
         {type:'spell',word:'ββββββββββ',letters:Array(10).fill({ch:'Β'}),seg:1},
         {type:'sign',word:'γ',gloss:'Γ',pose:'/p.json',ms:1000,seg:2}];
const tr=X.sbTrim(q);
console.log(JSON.stringify({
  grp:[1,2,3,6].map(n=>X.SB_STEPS.map(s=>X.sbCaptionGroupMs(n,s))),
  droppedWords:tr.droppedTokens.map(t=>t.word)
}));"""
    res = json.loads(subprocess.run(["node", "-e", js, os.path.join(ROOT, "web", "signplayer.js")],
                                    capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    assert sum(res["grp"], []) == pytest.approx([cu.caption_group_ms(n, s) for n in (1, 2, 3, 6) for s in cu.STEPS])
    assert res["droppedWords"] == ["αααααααααα", "ββββββββββ"]



def _signs(seg, ids, key=(), ms=6000):
    return [dict(SIGN, id=i, word=i, seg=seg, ms=ms, **({"key": "number"} if i in key else {})) for i in ids]


def test_bulk_condensing_takes_repeats_first_and_only_when_it_is_enough():
    q = _signs(1, ["a", "b", "a"])                               # 18.9 s: past the drop mark
    assert cu.lag(q) > cu.CATCHUP["drop"]
    out, n = cu.condense([], q)
    assert n == 2 and cu.lag(out) <= cu.CATCHUP["keep"]
    assert [t["id"] for t in out if t.get("condensed")] == ["a", "a"]   # the repeat first, then the oldest
    out, _ = cu.condense([], q, recent=["b"])                   # b was signed a moment ago: it goes first
    assert [t["id"] for t in out if t.get("condensed")] == ["b", "a"]
    assert all(t["type"] == "caption" and t["word"] for t in out if t.get("condensed"))
    assert cu.trim(q) == (cu.condense([], q)[0], 0)              # enough: nothing dropped


def test_key_signs_are_never_condensed_and_not_enough_means_no_condensing():
    q = _signs(1, ["five", "six", "a"], key={"five", "six"})
    assert cu.condense([], q) == (q, 0)                          # one plain sign cannot bring it back: untouched


def test_a_sign_nobody_said_is_left_out_not_captioned():
    q = [dict(SIGN, id="me", word="", seg=1, ms=6000)] + _signs(1, ["a", "b"])
    out, n = cu.condense([], q)
    assert n and all(t.get("word") for t in out) and len(out) == len(q) - 1


def test_condensing_is_not_needed_when_on_time():
    q = _signs(1, ["a", "b"], ms=1000)
    assert cu.condense([], q) == (q, 0)


def test_far_behind_a_repeat_plays_as_a_caption_but_a_key_sign_does_not():
    far = cu.STEPS[2]
    assert cu.condensable(dict(SIGN, id="a", word="a"), far, ["a"])
    assert not cu.condensable(dict(SIGN, id="a", word="a"), cu.STEPS[1], ["a"])     # only at the top step
    assert not cu.condensable(dict(SIGN, id="a", word="a", key="number"), far, ["a"])
    assert not cu.condensable(dict(SIGN, id="a", word="a"), far, ["b"])             # new information: signed


@pytest.mark.skipif(not shutil.which("node"), reason="needs Node to run the player's own code")
def test_condensing_agrees_with_the_player():
    cases = [(_signs(1, ["a", "b", "a"]), ["b"]), (_signs(1, ["a", "b", "a"]), []),
             ([dict(SIGN, id="me", word="", seg=1, ms=6000)] + _signs(1, ["a", "b"]), []),
             (_signs(1, ["five", "six", "a"], key={"five", "six"}) + _signs(2, ["c"]), [])]
    js = """
const fs=require('fs'),vm=require('vm');const c={};vm.createContext(c);
vm.runInContext(fs.readFileSync(process.argv[1],'utf8')+';globalThis.X={sbTrim,sbCondensable,SB_STEPS};',c);
const X=c.X, cases=JSON.parse(process.argv[2]);
console.log(JSON.stringify({trim:cases.map(([q,r])=>{const o=X.sbTrim(q,null,r);return [o.queue.map(t=>[t.id,!!t.condensed]),o.dropped];}),
  cond:X.SB_STEPS.map(s=>X.sbCondensable({type:'sign',pose:'/p',id:'a',word:'a'},s,['a']))}));"""
    res = json.loads(subprocess.run(["node", "-e", js, os.path.join(ROOT, "web", "signplayer.js"), json.dumps(cases)],
                                    capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    for (q, r), (ids, dropped) in zip(cases, res["trim"]):
        out, d = cu.trim(q, None, r)
        assert ids == [[t["id"], bool(t.get("condensed"))] for t in out] and dropped == d
    assert res["cond"] == [cu.condensable(dict(SIGN, id="a", word="a"), s, ["a"]) for s in cu.STEPS]
