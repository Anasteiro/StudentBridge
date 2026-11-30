"""Unit tests for tools/sts_pipeline.py chunked/resumable tracking and batch selection (no private data needed)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for p in (str(ROOT / "tools"), str(ROOT / "tools" / "eval"), str(ROOT / "server")):
    if p not in sys.path:
        sys.path.insert(0, p)

import sts_pipeline as SP  # noqa: E402
from serve import safe_name  # noqa: E402


def _fake_plan(tmp_path: Path) -> dict:
    sts_dir = tmp_path / "sts_videos"
    sts_dir.mkdir()
    entries = []
    specs = [
        ("k_sent", "καλημέρα τι κάνεις", "exclude_sentence", 9, "Προτάσεις/sent.mp4"),
        ("k_keep", "υπάρχω", "keep_existing", 0, "Γενικά/keep.mp4"),
        ("k_t3_mw", "καλό βράδυ", "import_multi_word", 3, "Γενικά/mw3.mp4"),
        ("k_t2_en", "cpu", "import_english_or_latin", 2, "Τεχνολογία/cpu.mp4"),
        ("k_t1_q", "βάση", "replace_quarantined", 1, "Μαθηματικά/base.mp4"),
        ("k_t1_u", "διάλεξη", "fill_unrecorded", 1, "Εκπαίδευση/lec.mp4"),
        ("k_t2_g", "όριο", "import_single_greek", 2, "Μαθηματικά/limit.mp4"),
        ("k_t2_deg", "90°", "import_other", 2, "Μαθηματικά/deg90.mp4"),
        ("k_t3_g", "πέτρα", "import_single_greek", 3, "Γενικά/stone.mp4"),
    ]
    for key, word, action, tier, rel in specs:
        vp = sts_dir / rel
        vp.parent.mkdir(parents=True, exist_ok=True)
        vp.write_bytes(b"fake-mp4")
        e = {
            "key": key,
            "word": word,
            "action": action,
            "tier": tier,
            "chosen": {"category": rel.split("/")[0], "rel_path": rel, "alt_forms": []},
        }
        if action in ("replace_quarantined", "fill_unrecorded"):
            e["existing"] = {"id": f"ex_{key}"}
        entries.append(e)
    return {"sts_dir": str(sts_dir), "entries": entries}


def test_select_batch_all_actions_priority_and_exclusions(tmp_path):
    plan = _fake_plan(tmp_path)
    got = SP.select_batch(plan, limit=0, all_actions=True, stratified=False)
    actions = [e["action"] for e in got]
    assert "exclude_sentence" not in actions
    assert "keep_existing" not in actions
    assert len(got) == 7
    # Strict Tier 1 -> Tier 2 -> Tier 3 order
    tiers = [e["tier"] for e in got]
    assert tiers == sorted(tiers)
    assert tiers[:2] == [1, 1]
    assert tiers[-2:] == [3, 3]
    # Offset + limit slice cleanly
    sliced = SP.select_batch(plan, limit=2, all_actions=True, stratified=False, offset=2)
    assert [e["key"] for e in sliced] == [got[2]["key"], got[3]["key"]]


def test_select_batch_promotes_tier0_priority_lemmas_first(tmp_path):
    plan = _fake_plan(tmp_path)
    prio_file = tmp_path / "demo_spelled.json"
    prio_file.write_text(json.dumps([
        {"lemma": "όριο", "spelled_times": 42},
        {"lemma": "πέτρα", "spelled_times": 99},
    ], ensure_ascii=False), encoding="utf-8")
    prio = SP.load_priority_lemmas(prio_file)
    got = SP.select_batch(plan, limit=0, all_actions=True, stratified=False, priority_lemmas=prio)
    # Tier 0 entries come BEFORE Tier 1, ordered by spelled_times descending (πέτρα 99 -> όριο 42)
    assert got[0]["word"] == "πέτρα" and got[0]["tier"] == 0
    assert got[1]["word"] == "όριο" and got[1]["tier"] == 0
    assert got[2]["tier"] == 1


def test_chunked_tracking_resumes_and_skips_done(tmp_path):
    plan = _fake_plan(tmp_path)
    batch = SP.select_batch(plan, limit=0, all_actions=True, stratified=False)
    items, _ = SP.build_track_items(batch, Path(plan["sts_dir"]))
    assert len(items) == 7

    run_dir = tmp_path / "sts_run_track"
    calls = []

    def fake_runner_stop_after_one(rd: Path, kind: str, total: int, *, use_gpu: bool, timeout_s: int):
        job = json.loads((rd / "job.json").read_text(encoding="utf-8"))
        calls.append([it["id"] for it in job["items"]])
        # Write first 2 items of first chunk then simulate an interruption on the 3rd
        for it in job["items"][:2]:
            (rd / "raw" / safe_name(it["id"])).write_text(json.dumps({"ok": True, "id": it["id"]}), encoding="utf-8")
        raise KeyboardInterrupt("simulated stop")

    try:
        SP.run_chunked_tracking(
            run_dir, items, {"fps": 25}, chunk_size=3, use_gpu=False,
            runner=fake_runner_stop_after_one, vram_checker=lambda _m: 8192,
        )
    except KeyboardInterrupt:
        pass

    assert SP.count_completed_tracks(run_dir, items) == 2
    assert len(calls) == 1 and len(calls[0]) == 3

    # Resume with full fake runner: must skip the 2 already completed items and finish the remaining 5 in chunks of 3 (3 + 2)
    resume_calls = []
    vram_checks = []

    def fake_runner_ok(rd: Path, kind: str, total: int, *, use_gpu: bool, timeout_s: int):
        job = json.loads((rd / "job.json").read_text(encoding="utf-8"))
        resume_calls.append([it["id"] for it in job["items"]])
        for it in job["items"]:
            (rd / "raw" / safe_name(it["id"])).write_text(json.dumps({"ok": True, "id": it["id"]}), encoding="utf-8")
        return 0.1

    prog = SP.run_chunked_tracking(
        run_dir, items, {"fps": 25}, chunk_size=3, use_gpu=True, min_vram_mb=4096,
        runner=fake_runner_ok, vram_checker=lambda m: (vram_checks.append(m) or 6000),
    )
    assert prog["status"] == "done"
    assert prog["done"] == 7 and prog["remaining"] == 0
    assert prog["initial_done"] == 2 and prog["newly_done"] == 5
    # Exact chunk sizes: 3 then 2, none of the first 2 ids repeated
    assert [len(c) for c in resume_calls] == [3, 2]
    done_earlier = set(calls[0][:2])
    assert not (done_earlier & set(resume_calls[0] + resume_calls[1]))
    # GPU VRAM checked before every chunk
    assert vram_checks == [4096, 4096]
    # Re-running again does 0 chunks
    again_calls = []
    prog2 = SP.run_chunked_tracking(
        run_dir, items, {"fps": 25}, chunk_size=3, use_gpu=False,
        runner=lambda *a, **kw: again_calls.append(a), vram_checker=lambda _m: 8192,
    )
    assert prog2["done"] == 7 and again_calls == []


def test_chunked_tracking_skips_stuck_video_after_two_stalls(tmp_path):
    plan = _fake_plan(tmp_path)
    batch = SP.select_batch(plan, limit=3, all_actions=True, stratified=False)
    items, _ = SP.build_track_items(batch, Path(plan["sts_dir"]))
    run_dir = tmp_path / "sts_stuck"
    bad_id = items[0]["id"]

    def flaky_runner(rd: Path, kind: str, total: int, *, use_gpu: bool, timeout_s: int):
        job = json.loads((rd / "job.json").read_text(encoding="utf-8"))
        if job["items"][0]["id"] == bad_id:
            raise SystemExit("track stalled for 180s")
        for it in job["items"]:
            (rd / "raw" / safe_name(it["id"])).write_text(json.dumps({"ok": True, "id": it["id"]}), encoding="utf-8")
        return 0.1

    prog = SP.run_chunked_tracking(
        run_dir, items, {"fps": 25}, chunk_size=2, use_gpu=False,
        runner=flaky_runner, vram_checker=lambda _m: 8192,
    )
    assert prog["status"] == "done" and prog["done"] == 3
    bad_rec = json.loads((run_dir / "raw" / safe_name(bad_id)).read_text(encoding="utf-8"))
    assert bad_rec["ok"] is False
    ok_rec = json.loads((run_dir / "raw" / safe_name(items[1]["id"])).read_text(encoding="utf-8"))
    assert ok_rec["ok"] is True
