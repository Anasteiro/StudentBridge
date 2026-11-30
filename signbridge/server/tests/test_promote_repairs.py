"""Tests for tools/promote_repairs.py: safe promotion with backup and source verification."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import promote_repairs  # noqa: E402


def _pose(sid, source, repaired=None, frames=2):
    d = {"id": sid, "fps": 25, "source": source, "frames": [{}] * frames}
    if repaired:
        d["repaired"] = repaired
    return json.dumps(d)


def test_promote_backs_up_copies_only_repaired_with_matching_source(tmp_path):
    src_signs = tmp_path / "lane" / "signs"
    dst_signs = tmp_path / "live" / "server" / "signs"
    (src_signs / "poses").mkdir(parents=True)
    (dst_signs / "poses").mkdir(parents=True)

    rep = {"tool": "repair_poses-1", "ops": ["stabilize_bones"]}
    # 1. Valid repaired pose with matching source -> MUST promote + backup original
    (src_signs / "poses" / "ok_fix.json").write_text(_pose("ok_fix", "dictasign:gsl_1", repaired=rep, frames=10), encoding="utf-8")
    (dst_signs / "poses" / "ok_fix.json").write_text(_pose("ok_fix", "dictasign:gsl_1", frames=5), encoding="utf-8")
    # 2. Unrepaired pose -> MUST skip
    (src_signs / "poses" / "plain.json").write_text(_pose("plain", "dictasign:gsl_2", frames=10), encoding="utf-8")
    (dst_signs / "poses" / "plain.json").write_text(_pose("plain", "dictasign:gsl_2", frames=5), encoding="utf-8")
    # 3. Repaired pose whose source changed -> MUST refuse
    (src_signs / "poses" / "diff_src.json").write_text(_pose("diff_src", "source_A", repaired=rep, frames=10), encoding="utf-8")
    (dst_signs / "poses" / "diff_src.json").write_text(_pose("diff_src", "source_B", frames=5), encoding="utf-8")
    # 4. Repaired pose missing from target -> MUST skip
    (src_signs / "poses" / "only_src.json").write_text(_pose("only_src", "source_C", repaired=rep, frames=10), encoding="utf-8")

    # Dry-run touches nothing
    dry = promote_repairs.promote(src_signs, dst_signs, dry_run=True, timestamp="20261124-150000")
    assert [p["id"] for p in dry["promoted"]] == ["ok_fix"]
    assert len(json.loads((dst_signs / "poses" / "ok_fix.json").read_text(encoding="utf-8"))["frames"]) == 5
    assert not (tmp_path / "live" / "server" / "backups").exists()

    # Real promote backs up target first, then updates only ok_fix
    res = promote_repairs.promote(src_signs, dst_signs, dry_run=False, timestamp="20261124-150001")
    assert [p["id"] for p in res["promoted"]] == ["ok_fix"]
    assert [m["id"] for m in res["skipped_source_mismatch"]] == ["diff_src"]
    assert res["skipped_missing_target"] == ["only_src"]
    assert res["skipped_not_repaired"] == 1

    backup = tmp_path / "live" / "server" / "backups" / "promote-20261124-150001"
    assert (backup / "poses" / "ok_fix.json").exists()
    assert len(json.loads((backup / "poses" / "ok_fix.json").read_text(encoding="utf-8"))["frames"]) == 5
    assert (backup / "promoted_manifest.json").exists()

    # Target updated for ok_fix only; plain & diff_src untouched
    assert len(json.loads((dst_signs / "poses" / "ok_fix.json").read_text(encoding="utf-8"))["frames"]) == 10
    assert len(json.loads((dst_signs / "poses" / "plain.json").read_text(encoding="utf-8"))["frames"]) == 5
    assert len(json.loads((dst_signs / "poses" / "diff_src.json").read_text(encoding="utf-8"))["frames"]) == 5
