"""Phase 0: the library audit reads only, and recovery copies only what a person approved."""
import hashlib
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "tools"))
import audit_library as A  # noqa: E402
import recover_orphans as R  # noqa: E402


def project(tmp, entries, poses, plan=None):
    signs = os.path.join(tmp, "server", "signs")
    os.makedirs(os.path.join(signs, "poses"))
    os.makedirs(os.path.join(signs, "meta"))
    json.dump({"signs": entries}, open(os.path.join(signs, "library.json"), "w", encoding="utf-8"), ensure_ascii=False)
    json.dump(plan or {"new": []}, open(os.path.join(signs, "meta", "lecture_plan.json"), "w", encoding="utf-8"))
    for k, v in poses.items():
        json.dump(v, open(os.path.join(signs, "poses", f"{k}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    return signs


def tree_hash(folder):
    h = hashlib.sha256()
    for root, _, files in sorted(os.walk(folder)):
        for f in sorted(files):
            h.update(f.encode())
            h.update(open(os.path.join(root, f), "rb").read())
    return h.hexdigest()


FR = [{"b": {}, "h": {}}]
ENTRIES = [
    {"id": "big", "gloss": "ΜΕΓΑΛΟ", "words": ["μεγάλος", "μεγάλο"]},
    {"id": "do", "gloss": "ΚΑΝΩ", "words": ["κάνω"]},
    {"id": "grade", "gloss": "ΒΑΘΜΟΣ", "words": ["βαθμός"]},
]
POSES = {
    "do": {"id": "do", "source": "dataset:do/kanw.webm", "frames": FR},
    "ds-84": {"id": "ds-84", "gloss": "ΜΕΓΑΛΟΣ", "source": "dictasign:gsl_84", "hamnosys": "x", "frames": FR * 2},
    "ds-216": {"id": "ds-216", "gloss": "ΒΑΘΜΟΣ", "source": "dictasign:gsl_216", "frames": FR * 3},
    "Kanw": {"id": "Kanw", "source": "Kanw.webm", "created": "2026-11-15T19:13:41Z", "frames": FR * 4},
}


def test_audit_finds_orphans_and_never_writes():
    tmp = tempfile.mkdtemp()
    try:
        signs = project(tmp, ENTRIES, POSES)
        before = tree_hash(signs)
        r = A.audit(signs, os.path.join(signs, "meta", "lecture_plan.json"))
        assert tree_hash(signs) == before                       # read-only
        c = r["counts"]
        assert (c["library_json_entries"], c["playable_entries"], c["orphan_recordings"]) == (3, 1, 3)
        o = {x["file"]: x for x in r["orphans"]}
        assert o["poses/ds-84.json"]["claimed_by"]["id"] == "big"
        assert "NO recording" in o["poses/ds-84.json"]["finding"]
        # a file name is never enough: it is only offered for review
        assert [x["id"] for x in o["poses/Kanw.json"]["candidates"]] == ["do"]
        assert o["poses/Kanw.json"]["proposal"].startswith("review")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_greeklish_th_is_read_both_ways():
    assert A.skeleton_greek("πανεπιστήμιο") in A.skeleton_latin("Panepisthmio")
    assert A.skeleton_greek("καθε") in A.skeleton_latin("kathe")
    assert A.skeleton_greek("στοιχείο") in A.skeleton_latin("stoixeio")


def test_recovery_copies_only_approved_and_never_overwrites():
    tmp = tempfile.mkdtemp()
    try:
        signs = project(tmp, ENTRIES, POSES)
        mapping = os.path.join(tmp, "map.json")
        json.dump({"mappings": [
            {"from": "ds-84", "to": "big", "status": "approved", "evidence": "concept 84 = big"},
            {"from": "ds-216", "to": "grade", "status": "rejected"},
            {"from": "Kanw", "to": "do", "status": "approved"},          # target already has a recording
            {"from": "ds-999", "to": "big", "status": "approved"},       # source missing
        ]}, open(mapping, "w", encoding="utf-8"))
        dry = R.plan(tmp, mapping)
        assert [a for _, a, _ in dry] == ["copy", "skip", "skip", "skip"]
        assert not os.path.exists(os.path.join(signs, "poses", "big.json"))   # dry run wrote nothing
        do_before = open(os.path.join(signs, "poses", "do.json"), "rb").read()
        steps, backup = R.apply(tmp, mapping, say=lambda *_: None)
        assert backup and os.path.isdir(os.path.join(tmp, "server", "backups", backup))
        big = json.load(open(os.path.join(signs, "poses", "big.json"), encoding="utf-8"))
        assert big["id"] == "big" and big["recovered_from"] == "ds-84" and big["frames"] == FR * 2
        assert os.path.exists(os.path.join(signs, "poses", "ds-84.json"))           # original kept
        assert not os.path.exists(os.path.join(signs, "poses", "grade.json"))       # rejected: untouched
        assert open(os.path.join(signs, "poses", "do.json"), "rb").read() == do_before  # never overwritten
        assert [a for _, a, _ in R.plan(tmp, mapping)][0] == "skip"                 # running again does nothing
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_shipped_recovery_list_is_well_formed():
    data = json.load(open(R.DEFAULT_LIST, encoding="utf-8"))
    for m in data["mappings"]:
        assert m["status"] in ("approved", "rejected", "review")
        assert m["evidence"]
    assert {m["from"] for m in data["mappings"] if m["status"] == "rejected"} == {"ds-216"}
