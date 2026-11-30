"""Promote gate-passed Spread the Sign signs from an overlay folder into the live sign library (STS-4 → live).
Only signs with gate_passed = true in the gate report are touched; everything else stays quarantined in the overlay.
Dry run by default (prints what would change). --apply first copies library.json and every pose it will overwrite to
server/backups/promote_<time>/, then writes. Every promoted pose must carry source "Spread the Sign (team-internal)"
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
    backup = signs.parent / "backups" / f"promote_{dt.datetime.now():%Y%m%d_%H%M%S}"
    (backup / "poses").mkdir(parents=True)
    shutil.copy2(signs / "library.json", backup / "library.json")
    lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
    for c in changes:
        if c["action"] not in ("add", "replace"):
            continue
        live = signs / "poses" / f"{c['id']}.json"
        if live.exists():
            shutil.copy2(live, backup / "poses" / live.name)
        shutil.copy2(c["src"], live)
        if not c["in_library"]:
            lib["signs"].append({"id": c["id"], "gloss": c["gloss"], "words": c["words"], "pack": "sts"})
    tmp = signs / "library.json.tmp"
    tmp.write_text(json.dumps(lib, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(signs / "library.json")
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
    return 0


if __name__ == "__main__":
    sys.exit(main())
