"""Promote gate-passed Spread the Sign signs from an overlay folder into the live sign library (STS-4 → live).
Only signs with gate_passed = true in the gate report are touched; everything else stays quarantined in the overlay.
Dry run by default (prints what would change). --apply first copies library.json and lexicon.json to server/backups/promote_<time>/, then
adds each sign as a new lexicon version (see apply()); no pose file is overwritten. Every promoted pose must carry source "Spread the Sign (team-internal)"
(principle 4, docs/PRINCIPLES.md); data stays out of git (server/signs is ignored).

    python tools/promote_overlay.py --overlay server/signs/poses_sts_tier0_v2 --report server/signs/meta/runs/<gate>.json
    python tools/promote_overlay.py ... --signs ../../signbridge/server/signs --apply
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STS = "Spread the Sign"


def report_items(report: dict) -> list[dict]:
    for key in ("results", "signs", "items"):
        if isinstance(report.get(key), list):
            return report[key]
    return []


def plan(overlay: Path, report: dict, signs: Path) -> list[dict]:
    lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
    known = {s["id"] for s in lib["signs"]}
    out = []
    for it in report_items(report):
        if not it.get("gate_passed"):
            continue
        src = overlay / f"{it['id']}.json"
        if not src.exists():
            out.append({"id": it["id"], "word": it.get("word"), "action": "skip", "why": "pose missing in overlay"})
            continue
        pose = json.loads(src.read_text(encoding="utf-8"))
        if STS not in str(pose.get("source", "")):
            out.append({"id": it["id"], "word": it.get("word"), "action": "skip", "why": "source is not Spread the Sign"})
            continue
        live = signs / "poses" / f"{it['id']}.json"
        out.append({"id": it["id"], "word": it.get("word"), "gloss": pose.get("gloss"), "words": pose.get("words") or [],
                    "action": "replace" if live.exists() else "add", "in_library": it["id"] in known, "src": str(src)})
    return out


def apply(changes: list[dict], signs: Path) -> Path:
    """Promote through the lexicon (the only writer of lexicon.json), never by overwriting a pose in place.

    Until 6 Dec this copied the pose over poses/<id>.json and appended to library.json without telling the lexicon:
    new words never played (1,131 STS signs, see register_unlisted.py) and replaced ones broke the lexicon's checksum
    (lexicon.check: changed_file). Now each sign becomes a NEW version file (lexicon.add_recording):
      * a word with no playable recording: version 1, status "unreviewed" (plays, like every sign nobody has reviewed);
      * a word that already plays: the new version stays "pending" for a person to compare at /review, because a
        recording that plays is never replaced automatically (same rule as review_queue.py).
    """
    sys.path.insert(0, str(ROOT / "server"))
    import lexicon as L
    import lexicon_migrate as M
    backup = signs.parent / "backups" / f"promote_{dt.datetime.now():%Y%m%d_%H%M%S}"
    backup.mkdir(parents=True)
    shutil.copy2(signs / "library.json", backup / "library.json")
    if L.path_for(signs).exists():
        shutil.copy2(L.path_for(signs), backup / "lexicon.json")
    for c in changes:
        if c["action"] not in ("add", "replace"):
            continue
        pose = json.loads(Path(c["src"]).read_text(encoding="utf-8"))
        v, created = L.add_recording(signs, c["id"], pose, provenance=M.provenance_of(pose, Path(c["src"]).name),
                                     created_by="promote_overlay", note="Spread the Sign, passed the accuracy gate",
                                     library_entry={"id": c["id"], "gloss": c["gloss"], "words": c["words"], "pack": "sts"})
        c["version"] = v["version"]
        if not created:
            c["result"] = "same motion already stored"
            continue
        with L.transaction(signs) as lx:
            rec = lx["signs"][c["id"]]
            plays = any(x["status"] in L.PLAYABLE for x in rec["versions"] if x["version"] != v["version"])
            if plays:
                c["result"] = "pending: compare at /review"
                continue
            mine = L.version(rec, v["version"])
            mine["status"] = "unreviewed"
            rec["active_version"] = v["version"]
            L._log(rec, "migrated", v["version"], "pending", "unreviewed", "new word, passed the accuracy gate", by="system")
            c["result"] = "plays (unreviewed)"
    return backup


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--overlay", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--signs", default=str(ROOT / "server" / "signs"))
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    signs = Path(a.signs)
    changes = plan(Path(a.overlay), json.loads(Path(a.report).read_text(encoding="utf-8")), signs)
    for c in changes:
        print(f"{c['action']:8} {c['id']:14} {c.get('word') or ''}  {c.get('why', '')}")
    n = sum(c["action"] in ("add", "replace") for c in changes)
    print(f"{n} sign(s) to promote into {signs}" + ("" if a.apply else "  (dry run: add --apply to write)"))
    if a.apply and n:
        print("backup:", apply(changes, signs))
        for c in changes:
            if c.get("result"):
                print(f"  {c['id']:14} v{c.get('version')}  {c['result']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
