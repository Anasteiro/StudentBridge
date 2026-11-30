"""Phase 1: the lexicon writer - schema, atomic writes, the lock, versions, reviews, consistency."""
import json
import multiprocessing
import os
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import lexicon as L  # noqa: E402

FR = [{"b": {}, "h": {}}]


@pytest.fixture
def signs():
    tmp = Path(tempfile.mkdtemp())
    d = tmp / "server" / "signs"
    (d / "poses").mkdir(parents=True)
    (d / "library.json").write_text(json.dumps({"signs": [{"id": "do", "gloss": "ΚΑΝΩ", "words": ["κάνω"]}]},
                                               ensure_ascii=False), encoding="utf-8")
    with L.transaction(d, create=True):
        pass
    yield d
    shutil.rmtree(tmp, ignore_errors=True)


def add(d, sid="do", frames=FR, **kw):
    return L.add_recording(d, sid, {"fps": 25, "frames": frames}, {"source_kind": L.fact("test", "recorded", "test")},
                           created_by="test", **kw)


def test_new_recordings_are_pending_in_new_files_and_never_play(signs):
    v, created = add(signs)
    assert created and v["status"] == "pending" and v["file"] == "poses/do.v1.json"
    assert v["linguistic"] == "unverified"
    lx = L.load(signs)
    assert L.active_file(lx["signs"]["do"]) is None and L.sign_status(lx["signs"]["do"]) == "pending"
    again, created = add(signs)                       # the same motion twice is one version, not two
    assert not created and again["version"] == 1
    assert L.load(signs)["revision"] == lx["revision"]  # and nothing was written


def test_review_activates_and_rejection_falls_back(signs):
    add(signs, frames=FR)
    add(signs, frames=FR * 2)
    L.review(signs, "do", 1, "approve")
    assert L.active_file(L.load(signs)["signs"]["do"]) == "poses/do.v1.json"
    L.review(signs, "do", 2, "approve", note="better hands")
    assert L.active_file(L.load(signs)["signs"]["do"]) == "poses/do.v2.json"
    rec = L.review(signs, "do", 2, "reject")
    assert rec["active_version"] == 1                 # the other approved version plays again
    rec = L.review(signs, "do", 1, "needs_correction")
    assert rec["active_version"] is None              # nothing playable: the word is spelled
    assert (signs / "poses" / "do.v1.json").exists() and (signs / "poses" / "do.v2.json").exists()  # files kept
    actions = [r["action"] for r in rec["review"]]
    assert actions.count("approve") == 2 and "reject" in actions and "needs_correction" in actions
    with pytest.raises(L.LexiconError):
        L.review(signs, "do", 1, "make_verified")     # no such action; linguistic status cannot be set here


def test_validation_refuses_bad_structures():
    d = L.empty()
    d["signs"]["x"] = {"versions": [{"version": 1, "file": "../etc/passwd", "status": "approved", "linguistic": "unverified"}],
                       "active_version": 1}
    assert any("file" in e for e in L.validate(d))
    d["signs"]["x"]["versions"][0].update(file="poses/x.json", status="pending")
    assert any("may not play" in e for e in L.validate(d))
    d["signs"]["x"]["versions"][0].update(status="approved", linguistic="signer_verified")
    assert any("signer_verified" in e for e in L.validate(d))


def test_an_interrupted_write_leaves_the_old_lexicon(signs, monkeypatch):
    before = L.path_for(signs).read_bytes()
    real = os.replace

    def crash(src, dst):
        if str(dst).endswith(L.FILE_NAME):
            raise OSError("power cut")
        return real(src, dst)

    monkeypatch.setattr(os, "replace", crash)
    with pytest.raises(OSError):
        add(signs)
    monkeypatch.setattr(os, "replace", real)
    assert L.path_for(signs).read_bytes() == before          # untouched
    assert L.load(signs) is not None                          # still valid
    assert not list(signs.glob(".*.part"))                    # no temp files left
    issues = L.check(signs, {"do"})                           # the recording written before the crash is
    assert any(i["code"] == "stray_file" for i in issues)     # reported, and it does not play
    v, created = add(signs)                                   # retry works and does not reuse that file
    assert created and v["file"] == "poses/do.v2.json"


def test_a_failing_block_writes_nothing(signs):
    before = L.path_for(signs).read_bytes()
    with pytest.raises(RuntimeError):
        with L.transaction(signs) as lx:
            lx["signs"]["do"] = {"versions": [], "active_version": None}
            raise RuntimeError("boom")
    assert L.path_for(signs).read_bytes() == before


def test_invalid_data_is_never_written(signs):
    before = L.path_for(signs).read_bytes()
    with pytest.raises(L.LexiconError):
        with L.transaction(signs) as lx:
            lx["signs"]["bad id!"] = {"versions": []}
    assert L.path_for(signs).read_bytes() == before


def test_a_corrupt_file_falls_back_to_the_previous_good_copy(signs):
    add(signs)
    add(signs, frames=FR * 3)                                  # now lexicon.prev.json exists
    L.path_for(signs).write_text("{ broken", encoding="utf-8")
    data, warning = L.load_for_playback(signs)
    assert data is not None and "previous" in warning
    with pytest.raises(L.LexiconError):
        L.load(signs)                                          # writers refuse to build on a broken file


def _writer(d, i):
    L.add_recording(d, "do", {"fps": 25, "frames": FR * (i + 2)}, {}, created_by=f"p{i}")


def test_parallel_processes_lose_no_update(signs):
    ctx = multiprocessing.get_context("spawn")
    ps = [ctx.Process(target=_writer, args=(signs, i)) for i in range(6)]
    for p in ps:
        p.start()
    for p in ps:
        p.join(60)
    lx = L.load(signs)
    assert sorted(v["version"] for v in lx["signs"]["do"]["versions"]) == [1, 2, 3, 4, 5, 6]
    assert lx["revision"] == 1 + 6


_HOLDER = """
import sys, time
sys.path.insert(0, sys.argv[2])
import lexicon as L
with L._locked(sys.argv[1]):
    print("held", flush=True)
    time.sleep(60)
"""


def test_a_live_lock_makes_writers_wait_and_a_killed_holder_frees_it_at_once(signs):
    import subprocess
    p = subprocess.Popen([sys.executable, "-c", _HOLDER, str(signs), os.path.join(os.path.dirname(__file__), "..")],
                         stdout=subprocess.PIPE, text=True)
    assert p.stdout.readline().strip() == "held"
    with pytest.raises(L.LexiconError):                      # someone is writing: we wait, then give up
        with L._locked(signs, timeout=0.3):
            pass
    p.kill()                                                 # the writer dies mid-write (no clean exit)
    p.wait()
    import time as _t
    t0 = _t.time()
    v, created = add(signs)                                  # the very next writer proceeds - no stale lock
    assert created and _t.time() - t0 < 2.0


def test_check_finds_missing_and_changed_files(signs):
    v, _ = add(signs)
    p = signs / v["file"]
    p.write_text(p.read_text(encoding="utf-8").replace("25", "30"), encoding="utf-8")
    assert any(i["code"] == "changed_file" for i in L.check(signs, {"do"}))
    p.unlink()
    assert any(i["code"] == "missing_file" for i in L.check(signs, {"do"}))


def test_library_entry_is_added_atomically_with_the_recording(signs):
    add(signs, sid="new_sign", library_entry={"id": "new_sign", "gloss": "ΝΕΟ", "words": ["νέο"], "pack": "dataset"})
    lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in lib["signs"]] == ["do", "new_sign"]
    add(signs, sid="new_sign", frames=FR * 2, library_entry={"id": "new_sign", "gloss": "ΝΕΟ", "words": []})
    lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
    assert [e["id"] for e in lib["signs"]] == ["do", "new_sign"]   # not added twice
