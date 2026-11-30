"""A copy of everything you have recorded, so a bad run can be undone in a minute.

    python tools/backup_signs.py                 keep a copy of the signs as they are now
    python tools/backup_signs.py --list          what copies exist
    python tools/backup_signs.py --restore       put the newest copy back
    python tools/backup_signs.py --restore NAME  put that copy back

Copied: server/signs/library.json (the vocabulary), lexicon.json (Phase 1: statuses and provenance), every recording in server/signs/poses and every video
clip in server/signs/clips (signs recorded as video play from there).
Restoring never deletes a NEWER recording that is not in the copy; it puts back what the copy holds,
and keeps a fresh copy of the current state first, so a restore can itself be undone.
"""
import argparse
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


LEXICON_FILES = ("lexicon.json", "lexicon.prev.json")


def paths(root):
    signs = os.path.join(root, "server", "signs")
    return signs, os.path.join(signs, "library.json"), os.path.join(signs, "poses"), os.path.join(root, "server", "backups")


def _copy_dir(src, dest, keep=lambda f: True):
    """Copies the files of one folder (not sub-folders). Returns how many."""
    if not os.path.isdir(src):
        return 0
    os.makedirs(dest, exist_ok=True)
    n = 0
    for f in os.listdir(src):
        if os.path.isfile(os.path.join(src, f)) and keep(f):
            shutil.copy2(os.path.join(src, f), os.path.join(dest, f))
            n += 1
    return n


def save(root, tag=""):
    _, lib, poses, backups = paths(root)
    name = time.strftime("%Y%m%d_%H%M%S") + (f"_{tag}" if tag else "")
    dest = os.path.join(backups, name)
    os.makedirs(os.path.join(dest, "poses"), exist_ok=True)
    if os.path.exists(lib):
        shutil.copy2(lib, os.path.join(dest, "library.json"))
    for extra in LEXICON_FILES:               # the Phase 1 quality-gate metadata
        src = os.path.join(paths(root)[0], extra)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dest, extra))
    n = _copy_dir(poses, os.path.join(dest, "poses"), lambda f: f.endswith(".json"))
    _copy_dir(os.path.join(paths(root)[0], "clips"), os.path.join(dest, "clips"))
    return name, n


def listing(root):
    backups = paths(root)[3]
    if not os.path.isdir(backups):
        return []
    out = []
    for name in sorted(os.listdir(backups)):
        d = os.path.join(backups, name, "poses")
        out.append((name, len(os.listdir(d)) if os.path.isdir(d) else 0))
    return out


def restore(root, name=None):
    _, lib, poses, backups = paths(root)
    names = [n for n, _ in listing(root)]
    if not names:
        raise SystemExit("Δεν υπάρχει κανένα αντίγραφο ακόμα.")
    name = name or names[-1]
    if name not in names:
        raise SystemExit(f"Δεν βρήκα αντίγραφο «{name}». Υπάρχουν: {', '.join(names)}")
    save(root, "before_restore")
    src = os.path.join(backups, name)
    os.makedirs(poses, exist_ok=True)
    if os.path.exists(os.path.join(src, "library.json")):
        shutil.copy2(os.path.join(src, "library.json"), lib)
    for extra in LEXICON_FILES:
        if os.path.exists(os.path.join(src, extra)):
            shutil.copy2(os.path.join(src, extra), os.path.join(paths(root)[0], extra))
    n = _copy_dir(os.path.join(src, "poses"), poses)
    _copy_dir(os.path.join(src, "clips"), os.path.join(paths(root)[0], "clips"))
    return name, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--restore", nargs="?", const="", default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--root", default=ROOT)
    a = ap.parse_args()
    if a.list:
        for name, n in listing(a.root) or [("(κανένα)", 0)]:
            print(f"  {name}   {n} νοήματα")
        return
    if a.restore is not None:
        name, n = restore(a.root, a.restore or None)
        print(f"Επαναφέρθηκε το αντίγραφο {name}: {n} νοήματα. Ξεκίνα ξανά τον server για να το δει.")
        return
    name, n = save(a.root, a.tag)
    print(f"Αντίγραφο {name}: {n} νοήματα + η βιβλιοθήκη -> server\\backups\\{name}")


if __name__ == "__main__":
    main()
