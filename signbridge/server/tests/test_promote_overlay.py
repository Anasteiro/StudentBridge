"""Gate-passed Spread the Sign signs are promoted with a backup; nothing else is touched (STS-4 → live)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import promote_overlay as P  # noqa: E402


def setup(tmp_path):
    signs = tmp_path / "server" / "signs"
    (signs / "poses").mkdir(parents=True)
    (signs / "library.json").write_text(json.dumps({"signs": [{"id": "old", "gloss": "ΠΑΛΙΟ", "words": ["παλιό"]}]}), "utf-8")
    (signs / "poses" / "old.json").write_text('{"id": "old", "source": "dataset:x"}', "utf-8")
    ov = tmp_path / "overlay"
    ov.mkdir()
    for i, src in (("g-a", "Spread the Sign (team-internal)"), ("g-b", "Spread the Sign (team-internal)"),
                   ("g-c", "dataset:other"), ("old", "Spread the Sign (team-internal)")):
        (ov / f"{i}.json").write_text(json.dumps({"id": i, "gloss": i.upper(), "words": [i], "source": src}), "utf-8")
    report = {"results": [{"id": "g-a", "word": "α", "gate_passed": True}, {"id": "g-b", "word": "β", "gate_passed": False},
                          {"id": "g-c", "word": "γ", "gate_passed": True}, {"id": "old", "word": "παλιό", "gate_passed": True}]}
    return signs, ov, report


def test_dry_run_changes_nothing_and_lists_only_gate_passed_sts(tmp_path):
    signs, ov, report = setup(tmp_path)
    before = (signs / "library.json").read_text("utf-8")
    ch = P.plan(ov, report, signs)
    assert [(c["id"], c["action"]) for c in ch] == [("g-a", "add"), ("g-c", "skip"), ("old", "replace")]
    assert (signs / "library.json").read_text("utf-8") == before


FR = [{"a": {"Right": {"t": [0.3, -0.2, 0.1]}}}] * 3


def setup_with_lexicon(tmp_path):
    """'old' already plays (version 1 in the lexicon); 'g-a' is a new word. Poses carry frames, as real ones do."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import lexicon as L
    import lexicon_migrate as M
    signs, ov, report = setup(tmp_path)
    old = {"id": "old", "source": "dataset:x", "frames": FR, "fps": 25}
    (signs / "poses" / "old.json").write_text(json.dumps(old), "utf-8")
    for i in ("g-a", "old"):
        d = json.loads((ov / f"{i}.json").read_text("utf-8"))
        d["frames"] = [{"a": {"Right": {"t": [0.1 * (k + 1), 0.0, 0.0]}}} for k in range(4)]
        (ov / f"{i}.json").write_text(json.dumps(d), "utf-8")
    with L.transaction(signs, create=True) as lx:
        lx["signs"]["old"] = {"versions": [M.version_one(signs, "poses/old.json", old, None, L.now(), "test", "")],
                              "active_version": 1, "review": []}
    return signs, ov, report, L


def test_apply_adds_versions_through_the_lexicon_and_never_overwrites(tmp_path):
    signs, ov, report, L = setup_with_lexicon(tmp_path)
    before_old = (signs / "poses" / "old.json").read_bytes()
    backup = P.apply(P.plan(ov, report, signs), signs)
    assert (backup / "library.json").exists() and (backup / "lexicon.json").exists()
    assert (signs / "poses" / "old.json").read_bytes() == before_old                 # nothing overwritten
    lex = L.load(signs)
    new = lex["signs"]["g-a"]                                                         # new word: plays, unreviewed
    assert new["active_version"] == 1 and new["versions"][0]["status"] == "unreviewed"
    assert new["versions"][0]["file"] == "poses/g-a.v1.json"
    old = lex["signs"]["old"]                                                         # already plays: waits for review
    assert old["active_version"] == 1 and old["versions"][1]["status"] == "pending"
    lib = json.loads((signs / "library.json").read_text("utf-8"))
    assert [s["id"] for s in lib["signs"]] == ["old", "g-a"]
    assert not [e for e in L.check(signs) if e["code"] == "changed_file"]            # checksums stay valid
    (signs / "poses" / "old.json").write_text("{\"frames\": [1]}", "utf-8")         # what the old promotion did
    assert [e for e in L.check(signs) if e["code"] == "changed_file"]               # ... is caught
    assert not (signs / "poses" / "g-b.json").exists() and not list((signs / "poses").glob("g-c*"))
