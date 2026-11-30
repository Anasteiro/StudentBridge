"""Create server/signs/lexicon.json (Phase 1) - or undo it.

    python tools/migrate_lexicon.py                 show what would happen (changes nothing)
    python tools/migrate_lexicon.py --apply         do it: backup first, then write, then verify
    python tools/migrate_lexicon.py --rollback      move lexicon.json aside: everything plays as before Phase 1
    python tools/migrate_lexicon.py --signs DIR     work on another folder (a copy of your library)

What --apply guarantees, or it undoes itself:
  * a full backup is taken first (server/backups/<time>_before_lexicon);
  * library.json and every recording are left byte-for-byte unchanged (checked before and after);
  * exactly the same signs can play after the migration as before it (checked through the real matcher rules);
  * the new lexicon passes the schema check and the consistency check.
If any check fails, lexicon.json is moved aside again and the reason is printed.
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "server"))
sys.path.insert(0, HERE)
import lexicon as L  # noqa: E402
import lexicon_migrate as M  # noqa: E402
import matcher  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def entries_of(signs_dir: Path):
    lib = signs_dir / "library.json"
    if not lib.exists():
        lib = signs_dir / "library.core.json"
    raw = json.loads(lib.read_text(encoding="utf-8"))["signs"]
    return matcher.with_plan(raw, signs_dir / "meta" / "lecture_plan.json")


def tree_digest(signs_dir: Path) -> str:
    """One hash over library.json and every recording and clip (not the lexicon itself)."""
    h = hashlib.sha256()
    files = [signs_dir / "library.json"] + sorted((signs_dir / "poses").glob("*")) + \
        (sorted((signs_dir / "clips").glob("*")) if (signs_dir / "clips").is_dir() else [])
    for p in files:
        if p.is_file():
            h.update(p.name.encode())
            h.update(L.sha256_file(p).encode())
    return h.hexdigest()[:16]


def playable_ids(signs_dir: Path, lex):
    """Which signs can play, by the same rule matcher.SignLibrary uses (lex=None: the pre-Phase-1 rule)."""
    out = set()
    clips = {p.name for p in (signs_dir / "clips").iterdir()} if (signs_dir / "clips").is_dir() else set()
    for e in entries_of(signs_dir):
        pose, clip = matcher.media_for(e["id"], lex, signs_dir / "poses", clips)
        if pose or clip:
            out.add(e["id"])
    return out


def migrate(signs_dir: Path, apply=False, backup_root=None, say=print):
    if L.path_for(signs_dir).exists():
        raise SystemExit(f"{L.path_for(signs_dir)} already exists - nothing to migrate. (--rollback moves it aside.)")
    entries = entries_of(signs_dir)
    rec_file = Path(ROOT) / "server" / "signs" / "meta" / "recovery_phase0.json"
    recovery = json.loads(rec_file.read_text(encoding="utf-8")) if rec_file.exists() else None
    before_digest = tree_digest(signs_dir)
    before_play = playable_ids(signs_dir, None)
    data = M.build(signs_dir, entries, recovery)
    errs = L.validate(data)
    if errs:
        raise SystemExit("the migration produced an invalid lexicon (nothing written): " + "; ".join(errs[:5]))
    s = L.summary(data)
    say(f"  signs {s['signs']}: unreviewed {s['unreviewed']}, without recording {s['no_recording']}, "
        f"pending {s['pending']}; playable {s['playable']}; orphans listed {len(data['orphans'])}")
    say(f"  playable before: {len(before_play)}")
    if not apply:
        say("\nDry run - nothing written. Add --apply to do it (a backup is taken first).")
        return data, None
    import backup_signs
    root = backup_root or Path(signs_dir).parent.parent
    backup = backup_signs.save(str(root), "before_lexicon")[0]
    say(f"  backup: server/backups/{backup}")
    with L._locked(signs_dir):
        L._save(signs_dir, data)
    problems = []
    lex = L.load(signs_dir)
    after_play = playable_ids(signs_dir, lex)
    if after_play != before_play:
        problems.append(f"playable signs changed: lost {sorted(before_play - after_play)[:10]}, "
                        f"gained {sorted(after_play - before_play)[:10]}")
    if tree_digest(signs_dir) != before_digest:
        problems.append("library.json or a recording changed during the migration")
    errors = [c for c in L.check(signs_dir, {e['id'] for e in entries}) if c["level"] == "error"]
    if errors:
        problems.append(f"{len(errors)} consistency errors, first: {errors[0]['detail']}")
    if problems:
        aside = rollback(signs_dir, say=lambda *_: None)
        raise SystemExit("MIGRATION UNDONE (lexicon moved to " + str(aside) + "):\n  " + "\n  ".join(problems))
    say(f"  verified: same {len(after_play)} playable signs, library and recordings unchanged, no consistency errors")
    return data, backup


def rollback(signs_dir: Path, say=print):
    p = L.path_for(signs_dir)
    if not p.exists():
        say("No lexicon.json - nothing to roll back.")
        return None
    aside = signs_dir / f"lexicon.rolled-back.{time.strftime('%Y%m%d_%H%M%S')}.json"
    with L._locked(signs_dir):
        os.replace(p, aside)
    say(f"lexicon.json moved to {aside.name}. Everything that has poses/<id>.json plays again, as before Phase 1.")
    return aside


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--signs", default=os.path.join(ROOT, "server", "signs"))
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--rollback", action="store_true")
    a = ap.parse_args()
    signs = Path(a.signs)
    if a.rollback:
        rollback(signs)
        return
    migrate(signs, apply=a.apply)


if __name__ == "__main__":
    main()
