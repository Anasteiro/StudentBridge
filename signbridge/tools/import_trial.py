"""Bring the signs made in the trial copy into THIS project's library, as pending versions. Phase 4.

    python tools/import_trial.py ..\\signbridge_trial            dry run: says what would be imported
    python tools/import_trial.py ..\\signbridge_trial --apply    backup first, then import

Rules (Phase 1 gate kept):
  * Only versions the trial's feeder made (added_by "feeder") are taken.
  * Each becomes a NEW pending version here (lexicon.add_recording): it never plays until approved, never
    replaces or edits an existing version, and the same motion is never imported twice (motion hash), so
    running this again is safe.
  * New words get their library entry from the trial; existing entries are left alone.
  * --apply makes a backup of server/signs first (tools/backup_signs.py) and stops if that fails.
  * The trial copy is only read.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")


def plan(trial_signs: Path, here_signs: Path):
    import lexicon
    t_lex = json.loads((trial_signs / "lexicon.json").read_text(encoding="utf-8"))
    t_lib = {e["id"]: e for e in json.loads((trial_signs / "library.json").read_text(encoding="utf-8"))["signs"]}
    h_lex = lexicon.load(here_signs) if (here_signs / "lexicon.json").exists() else {"signs": {}}
    out = []
    for sid, rec in sorted(t_lex["signs"].items()):
        have = {v.get("motion_sha256") for v in (h_lex["signs"].get(sid) or {}).get("versions", [])}
        for v in rec.get("versions", []):
            if v.get("added_by") != "feeder":
                continue
            out.append({"id": sid, "trial_version": v["version"], "file": v["file"], "quality": v.get("quality") or {},
                        "provenance": v.get("provenance") or {}, "entry": t_lib.get(sid),
                        "already_here": v.get("motion_sha256") in have,
                        "word_is_new": sid not in h_lex["signs"]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trial", help="the trial copy's folder (e.g. ..\\signbridge_trial)")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    trial_signs = Path(a.trial).resolve() / "server" / "signs"
    here_signs = ROOT / "server" / "signs"
    if trial_signs == here_signs.resolve():
        sys.exit("That is this project, not the trial copy.")
    if not (trial_signs / "lexicon.json").exists():
        sys.exit(f"No lexicon in {trial_signs}")
    items = plan(trial_signs, here_signs)
    todo = [x for x in items if not x["already_here"]]
    print(f"trial feeder versions: {len(items)}; already here: {len(items) - len(todo)}; to import: {len(todo)} "
          f"({sum(x['word_is_new'] for x in todo)} new words, {sum(not x['word_is_new'] for x in todo)} new versions of known words)")
    if not a.apply:
        print("Dry run. Add --apply to import (a backup is made first).")
        return
    if not todo:
        return
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "backup_signs.py")])
    if r.returncode != 0:
        sys.exit("Backup failed: nothing imported.")
    import lexicon
    made = 0
    for x in todo:
        clip = json.loads((trial_signs / x["file"]).read_text(encoding="utf-8"))
        clip.pop("id", None)
        prov = dict(x["provenance"], imported_from={"value": f"trial:{x['id']} v{x['trial_version']}",
                                                     "basis": "recorded", "source": "tools/import_trial.py"})
        _, created = lexicon.add_recording(here_signs, x["id"], clip, prov, x["quality"], created_by="import-trial",
                                           library_entry=x["entry"],
                                           note=f"imported from the trial copy (v{x['trial_version']})")
        made += created
    print(f"Imported {made} pending versions. Review them at /review (filter: pending). Nothing plays until approved.")


if __name__ == "__main__":
    main()
