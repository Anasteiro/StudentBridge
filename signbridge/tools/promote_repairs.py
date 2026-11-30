"""Promote mechanically repaired poses from a worktree signs/ copy to a target signs/ install.

Copies ONLY poses that:
  1. Have a non-empty `repaired` metadata dict, AND
  2. Exist in the target directory with the EXACT same `source` field (never changes provenance).

Before modifying any target file, backs up every target file to:
  <target_signs_dir>/../backups/promote-<YYYYMMDD-HHMMSS>/poses/<id>.json  (gitignored).

Usage:
    python tools/promote_repairs.py --from <lane signs dir> --to <live signs dir> --dry-run
    python tools/promote_repairs.py --from <lane signs dir> --to <live signs dir>
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path


def promote(src_signs: Path, dst_signs: Path, *, dry_run: bool = False, timestamp: str | None = None) -> dict:
    src_poses = Path(src_signs) / "poses"
    dst_poses = Path(dst_signs) / "poses"
    if not src_poses.is_dir():
        raise FileNotFoundError(f"Source poses folder not found: {src_poses}")
    if not dst_poses.is_dir():
        raise FileNotFoundError(f"Target poses folder not found: {dst_poses}")

    stamp = timestamp or time.strftime("%Y%m%d-%H%M%S")
    backup_dir = Path(dst_signs).parent / "backups" / f"promote-{stamp}"
    backup_poses = backup_dir / "poses"

    result = {
        "dry_run": dry_run,
        "from": str(src_signs),
        "to": str(dst_signs),
        "backup_dir": str(backup_dir),
        "promoted": [],
        "skipped_not_repaired": 0,
        "skipped_missing_target": [],
        "skipped_source_mismatch": [],
    }

    candidates = []
    for p in sorted(src_poses.glob("*.json")):
        if p.stem.startswith("letter-"):
            result["skipped_not_repaired"] += 1
            continue
        try:
            src_data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            result["skipped_not_repaired"] += 1
            continue
        rep = src_data.get("repaired")
        if not isinstance(rep, dict) or not rep:
            result["skipped_not_repaired"] += 1
            continue
        dst_file = dst_poses / p.name
        if not dst_file.exists():
            result["skipped_missing_target"].append(p.stem)
            continue
        try:
            dst_data = json.loads(dst_file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            result["skipped_source_mismatch"].append({"id": p.stem, "from_source": src_data.get("source"), "to_source": "<unreadable>"})
            continue
        if src_data.get("source") != dst_data.get("source"):
            result["skipped_source_mismatch"].append({
                "id": p.stem,
                "from_source": src_data.get("source"),
                "to_source": dst_data.get("source"),
            })
            continue
        candidates.append((p, dst_file, src_data.get("source"), rep))

    if not dry_run and candidates:
        backup_poses.mkdir(parents=True, exist_ok=True)
        for src_file, dst_file, source, rep in candidates:
            shutil.copy2(dst_file, backup_poses / dst_file.name)
            shutil.copy2(src_file, dst_file)
            result["promoted"].append({"id": src_file.stem, "source": source, "ops": rep.get("ops", [])})
        (backup_dir / "promoted_manifest.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    else:
        for src_file, _, source, rep in candidates:
            result["promoted"].append({"id": src_file.stem, "source": source, "ops": rep.get("ops", [])})

    return result


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Promote mechanically repaired poses with backup and source-match checks.")
    ap.add_argument("--from", dest="src", required=True, type=Path, help="Source signs/ directory (worktree copy)")
    ap.add_argument("--to", dest="dst", required=True, type=Path, help="Target signs/ directory (live install)")
    ap.add_argument("--dry-run", action="store_true", help="Report what would be promoted without modifying files")
    a = ap.parse_args(argv)

    res = promote(a.src, a.dst, dry_run=a.dry_run)
    mode = "DRY-RUN" if a.dry_run else "PROMOTED"
    print(f"[{mode}] {len(res['promoted'])} poses eligible/copied | "
          f"skipped (not repaired): {res['skipped_not_repaired']} | "
          f"skipped (source mismatch): {len(res['skipped_source_mismatch'])} | "
          f"skipped (missing in target): {len(res['skipped_missing_target'])}")
    if res["skipped_source_mismatch"]:
        print("  Source mismatches (refused):")
        for m in res["skipped_source_mismatch"]:
            print(f"    - {m['id']}: from={m['from_source']!r} vs to={m['to_source']!r}")
    if not a.dry_run and res["promoted"]:
        print(f"  Backup saved to: {res['backup_dir']}")
    print("\nNext step — re-run signcheck on the target install to regenerate quarantine.json:")
    print(f"  server\\.venv\\Scripts\\python.exe server\\signcheck.py --library \"{a.dst}\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
