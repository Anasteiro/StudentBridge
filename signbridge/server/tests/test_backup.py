"""Keeping a copy of the signs, and putting it back."""
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import backup_signs as B  # noqa: E402


def world(tmp, lib, poses):
    os.makedirs(os.path.join(tmp, "server", "signs", "poses"), exist_ok=True)
    open(os.path.join(tmp, "server", "signs", "library.json"), "w").write(json.dumps(lib))
    for name, body in poses.items():
        open(os.path.join(tmp, "server", "signs", "poses", name), "w").write(json.dumps(body))


def read(tmp, *parts):
    return json.load(open(os.path.join(tmp, "server", "signs", *parts)))


def test_a_copy_can_be_put_back_and_never_deletes_newer_work():
    tmp = tempfile.mkdtemp()
    try:
        world(tmp, {"signs": ["before"]}, {"a.json": {"v": 1}})
        name, n = B.save(tmp, "test")
        assert n == 1 and name in [x for x, _ in B.listing(tmp)]
        world(tmp, {"signs": []}, {"a.json": {"v": 2}, "new.json": {"v": 9}})   # a bad run
        back, n = B.restore(tmp)
        assert back == name and n == 1
        assert read(tmp, "library.json") == {"signs": ["before"]}
        assert read(tmp, "poses", "a.json") == {"v": 1}
        assert read(tmp, "poses", "new.json") == {"v": 9}                        # not in the copy: left alone
        assert any("before_restore" in x for x, _ in B.listing(tmp))             # the restore can be undone too
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_restoring_a_name_that_does_not_exist_says_so():
    tmp = tempfile.mkdtemp()
    try:
        world(tmp, {"signs": []}, {"a.json": {"v": 1}})
        B.save(tmp)
        try:
            B.restore(tmp, "20200101_000000")
            assert False, "should refuse"
        except SystemExit as e:
            assert "20200101" in str(e)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
