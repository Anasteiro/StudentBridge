"""tools/register_unlisted.py: library signs with a recording the lexicon never listed become playable, nothing else."""
import json
import os
import sys
from pathlib import Path

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "tools"))
import lexicon as L  # noqa: E402
import matcher  # noqa: E402
import register_unlisted as R  # noqa: E402

FR = [{"a": {"Right": {"t": [0.2, 0.1, 0.4]}}}] * 5


def make(tmp_path: Path) -> Path:
    s = tmp_path / "signs"
    (s / "poses").mkdir(parents=True)
    (s / "meta").mkdir()
    lib = [{"id": i, "gloss": i.upper(), "words": [i]} for i in ("old", "sts", "broken", "bare")]
    (s / "library.json").write_text(json.dumps({"signs": lib}), encoding="utf-8")
    for i in ("old", "sts", "broken"):
        (s / "poses" / f"{i}.json").write_text(json.dumps({"id": i, "fps": 25, "frames": FR,
                                                           "source": "Spread the Sign (team-internal)"}), encoding="utf-8")
    (s / "meta" / "quarantine.json").write_text(json.dumps({"broken": {"broken": {"reasons": ["x"]}}}), encoding="utf-8")
    with L.transaction(s, create=True) as lx:     # a lexicon that knows "old" only (as after the November promotions)
        lx["signs"]["old"] = {"versions": [{"version": 1, "file": "poses/old.json", "sha256": L.sha256_file(s / "poses/old.json"),
                                            "status": "unreviewed", "linguistic": "unverified"}],
                              "active_version": 1, "review": []}
        lx["signs"]["sts"] = {"versions": [], "active_version": None, "review": []}
    return s


def test_dry_run_changes_nothing(tmp_path):
    s = make(tmp_path)
    before = L.path_for(s).read_bytes()
    assert R.main(["--signs", str(s)]) == 0
    assert L.path_for(s).read_bytes() == before


def test_only_unlisted_unquarantined_recordings_are_registered(tmp_path):
    s = make(tmp_path)
    assert [sid for sid, _ in R.unlisted(s)] == ["sts"]
    R.main(["--signs", str(s), "--apply"])
    lx = L.load(s)
    v = lx["signs"]["sts"]["versions"][0]
    assert v["status"] == "unreviewed" and v["file"] == "poses/sts.json"
    assert v["provenance"]["licence"]["value"] == "spread-the-sign"
    assert "broken" not in lx["signs"] or not lx["signs"]["broken"].get("versions")
    assert lx["signs"]["old"]["versions"][0]["file"] == "poses/old.json"           # untouched
    assert list((s.parent / "backups").glob("register_*/lexicon.json"))            # backup taken
    assert R.unlisted(s) == []                                                    # idempotent
    pose, _ = matcher.media_for("sts", lx, s / "poses", set())
    assert pose == "/poses/sts.json"                                              # it plays now
