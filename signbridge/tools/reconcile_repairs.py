"""Put the lexicon back in step with mechanically repaired poses, without changing what plays.

tools/promote_repairs.py (24 Nov) copied repaired poses OVER poses/<id>.json, which the lexicon had registered with a
checksum. Since then lexicon.check reports changed_file for those signs (208 on this data, 206 of them repairs): the
repaired motion plays, but the lexicon describes motion that no longer exists, and the original recording is only in
the promotion backup.

For each changed_file sign whose ORIGINAL is in a backup with exactly the registered checksum:
  1. the repaired motion (what plays now) is stored as a new version, poses/<id>.v<N>.json, via lexicon.add_recording;
  2. the original goes back to poses/<id>.json, so version 1 verifies again;
  3. the new version becomes the active one, status "unreviewed": what plays does not change.
Anything else (no backup, or a backup with another checksum) is listed and left alone.

    python tools/reconcile_repairs.py --backup server/backups/promote-20261124-152836          dry run
    python tools/reconcile_repairs.py --backup ... --apply                                      (lexicon backed up first)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))
import lexicon as L  # noqa: E402
import lexicon_migrate as M  # noqa: E402
import signcheck  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def plan(signs: Path, backup_poses: Path | list[Path]) -> tuple[list[dict], list[dict]]:
    dirs = [backup_poses] if isinstance(backup_poses, Path) else list(backup_poses)
    lex = L.load(signs) or {"signs": {}}
    todo, left = [], []
    for e in L.check(signs):
        if e["code"] != "changed_file":
            continue
        sid = e["id"]
        rec = lex["signs"].get(sid) or {}
        live = L.active_file(rec)
        v = next((x for x in rec.get("versions", []) if x.get("file") == live), None)
        if not v and rec.get("versions"):
            v = rec["versions"][0]
            live = v.get("file")
        if not v or not live:
            left.append({"id": sid, "why": "no registered version"})
            continue
        cands = [d / Path(live).name for d in dirs if (d / Path(live).name).is_file()]
        if not cands:
            left.append({"id": sid, "why": "original not in the backup"})
            continue
        match = next((b for b in cands if L.sha256_file(b) == v["sha256"]), None)
        if not match:
            left.append({"id": sid, "why": "backup differs from the registered recording"})
        else:
            todo.append({"id": sid, "file": live, "version": v["version"], "backup": match})
    return todo, left


def apply(signs: Path, todo: list[dict]) -> Path:
    bk = signs.parent / "backups" / f"reconcile_{time.strftime('%Y%m%d-%H%M%S')}"
    (bk / "poses").mkdir(parents=True)
    shutil.copy2(L.path_for(signs), bk / "lexicon.json")
    for t in todo:
        cur = signs / t["file"]
        shutil.copy2(cur, bk / "poses" / cur.name)                       # the repaired file, as it was
        repaired = json.loads(cur.read_text(encoding="utf-8"))
        v, created = L.add_recording(signs, t["id"], repaired, provenance=M.provenance_of(repaired, cur.name),
                                     created_by="reconcile_repairs",
                                     note=f"reconciled change over v{t['version']}")
        shutil.copy2(t["backup"], cur)                                    # v1 verifies again
        should_activate = signcheck.check_pose(repaired).get("verdict") != "broken"
        with L.transaction(signs) as lx:
            rec = lx["signs"][t["id"]]
            new = L.version(rec, v["version"])
            if new["status"] == "pending":
                new["status"] = "unreviewed"
            before = rec.get("active_version")
            if before is not None or should_activate:
                rec["active_version"] = v["version"]
            L._log(rec, "migrated", v["version"], "pending", new["status"],
                   "repaired motion that already played; original restored as its own version", by="system")
            if rec.get("active_version") == v["version"] and before != v["version"]:
                L._log(rec, "activated", v["version"], before, v["version"], "", by="system")
        t["new_version"] = v["version"]
    return bk


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--signs", default=str(ROOT / "server" / "signs"))
    ap.add_argument("--backup", action="append", required=True, help="backup folder holding poses/ (repeatable)")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    signs = Path(a.signs)
    todo, left = plan(signs, [Path(b) / "poses" for b in a.backup])
    print(f"{len(todo)} sign(s) to reconcile; {len(left)} left alone")
    for x in left:
        print(f"  left: {x['id']}  {x['why']}")
    if not a.apply:
        print("dry run: add --apply to write (lexicon and the repaired files are backed up first)")
        return 0
    bk = apply(signs, todo)
    errs = [e for e in L.check(signs) if e["code"] == "changed_file"]
    print(f"backup: {bk}\nchanged_file errors now: {len(errs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
