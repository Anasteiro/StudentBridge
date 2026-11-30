"""Give orphaned recordings to the entries they belong to - only where a person approved it.

    python tools/recover_orphans.py                 show what WOULD happen (changes nothing)
    python tools/recover_orphans.py --apply         do it (a backup is taken first)

The list is server/signs/meta/recovery_phase0.json. Only mappings with "status": "approved" are used.

With the Phase 1 lexicon (server/signs/lexicon.json) the copy becomes a PENDING version of the sign: it does
not play until you approve it on the review page, and `--undo` rejects it again (nothing is deleted).

    python tools/recover_orphans.py --undo          reject every version this list recovered

Safety rules, all enforced here:
  * the orphan is COPIED, never moved or deleted: poses/ds-84.json stays where it is;
  * an entry that already has a recording (or a video clip) is never overwritten;
  * the target must exist in the vocabulary, the source must exist on disk;
  * the copy records where it came from ("recovered_from", "recovery_evidence", "recovered_at");
  * a full backup (tools/backup_signs.py) is taken before the first file is written.
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)
import matcher  # noqa: E402
import backup_signs  # noqa: E402
import lexicon  # noqa: E402
import lexicon_migrate  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

DEFAULT_LIST = os.path.join(ROOT, "server", "signs", "meta", "recovery_phase0.json")


def plan(root: str, mapping_file: str):
    """What would happen to each mapping: (mapping, action, reason). Reads only."""
    signs = os.path.join(root, "server", "signs")
    lib_path = os.path.join(signs, "library.json")
    if not os.path.exists(lib_path):
        lib_path = os.path.join(signs, "library.core.json")
    entries = {e["id"] for e in matcher.with_plan(json.load(open(lib_path, encoding="utf-8"))["signs"],
                                                  os.path.join(signs, "meta", "lecture_plan.json"))}
    clips = set(os.listdir(os.path.join(signs, "clips"))) if os.path.isdir(os.path.join(signs, "clips")) else set()
    lex = lexicon.load(signs)
    out = []
    for m in json.load(open(mapping_file, encoding="utf-8"))["mappings"]:
        src = os.path.join(signs, "poses", f"{m['from']}.json")
        dst = os.path.join(signs, "poses", f"{m['to']}.json")
        if m.get("status") != "approved":
            out.append((m, "skip", f"status is '{m.get('status')}', not approved"))
        elif not os.path.exists(src):
            out.append((m, "skip", "source recording not found (already recovered, or another computer)"))
        elif m["to"] not in entries:
            out.append((m, "skip", f"no entry '{m['to']}' in the vocabulary"))
        elif lex is not None:
            rec = lex["signs"].get(m["to"]) or {"versions": []}
            if any((v.get("provenance", {}).get("recovered_from") or {}).get("value") == m["from"] for v in rec["versions"]):
                out.append((m, "skip", "already recovered (a version of this sign came from it)"))
            elif lexicon.active_file(rec):
                out.append((m, "skip", "the sign already plays a recording - not touched"))
            else:
                out.append((m, "copy", "approved; will be added as a PENDING version (plays only after your review)"))
        elif os.path.exists(dst) or any(c.startswith(m["to"] + ".") for c in clips):
            out.append((m, "skip", "the entry already has a recording - never overwritten"))
        else:
            out.append((m, "copy", "approved, entry has no recording"))
    return out


def apply(root: str, mapping_file: str, say=print):
    steps = plan(root, mapping_file)
    todo = [s for s in steps if s[1] == "copy"]
    if not todo:
        return steps, None
    backup = backup_signs.save(root, "before_recovery")[0]
    poses = os.path.join(root, "server", "signs", "poses")
    signs = os.path.join(root, "server", "signs")
    if lexicon.load(signs) is not None:
        for m, _, _ in todo:
            src = json.load(open(os.path.join(poses, f"{m['from']}.json"), encoding="utf-8"))
            clip = dict(src, recovered_from=m["from"], recovery_evidence=m.get("evidence", ""),
                        recovered_at=time.strftime("%Y-%m-%d"))
            prov = lexicon_migrate.provenance_of(src, f"{m['from']}.json")
            prov["recovered_from"] = lexicon.fact(m["from"], "recorded", "tools/recover_orphans.py")
            prov["recovery_evidence"] = lexicon.fact(m.get("evidence"), "recorded", "recovery_phase0.json")
            v, created = lexicon.add_recording(signs, m["to"], clip, prov, {}, created_by="recover_orphans",
                                               note="recovered orphan; not approved")
            with lexicon.transaction(signs) as lx:
                o = lx["orphans"].get(f"poses/{m['from']}.json")
                if o is not None and "recovery" in o:
                    o["recovery"]["applied"] = {"to": m["to"], "version": v["version"], "at": lexicon.now()}
            say(f"  copied {m['from']} -> {m['to']} as pending v{v['version']}")
        return steps, backup
    for m, _, _ in todo:
        clip = json.load(open(os.path.join(poses, f"{m['from']}.json"), encoding="utf-8"))
        clip.update(id=m["to"], recovered_from=m["from"], recovery_evidence=m.get("evidence", ""),
                    recovered_at=time.strftime("%Y-%m-%d"))
        dst = os.path.join(poses, f"{m['to']}.json")
        tmp = dst + ".part"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(clip, f, ensure_ascii=False, separators=(",", ":"))
        os.replace(tmp, dst)
        say(f"  copied {m['from']} -> {m['to']}")
    return steps, backup


def undo(root: str, mapping_file: str, say=print):
    """Reject every version that this recovery list added (Phase 1 lexicon). Files are kept."""
    signs = os.path.join(root, "server", "signs")
    lex = lexicon.load(signs)
    if lex is None:
        raise SystemExit("No lexicon: undo works with the Phase 1 lexicon only (Phase 0 copies: restore a backup).")
    froms = {m["from"]: m["to"] for m in json.load(open(mapping_file, encoding="utf-8"))["mappings"]}
    n = 0
    for sid, rec in lex["signs"].items():
        for v in rec["versions"]:
            src = (v.get("provenance", {}).get("recovered_from") or {}).get("value")
            if src in froms and froms[src] == sid and v["status"] not in ("rejected",):
                lexicon.review(signs, sid, v["version"], "reject", note="recovery undone")
                say(f"  rejected {sid} v{v['version']} (from {src})")
                n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--undo", action="store_true")
    ap.add_argument("--list", default=DEFAULT_LIST)
    ap.add_argument("--root", default=ROOT)
    a = ap.parse_args()
    if a.undo:
        n = undo(a.root, a.list)
        print(f"{n} recovered versions rejected (files kept).")
        return
    if a.apply:
        steps, backup = apply(a.root, a.list)
        if backup:
            print(f"Backup taken first: server\\backups\\{backup}")
    else:
        steps = plan(a.root, a.list)
        print("Dry run - nothing is changed. Add --apply to do it.\n")
    for m, action, why in steps:
        print(f"  {action:5} {m['from']:>8} -> {m['to']:<10} {why}")


if __name__ == "__main__":
    main()
