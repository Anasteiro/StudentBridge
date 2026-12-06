"""Register library signs whose recording the quality gate (lexicon.json) does not know, so they can play.

Found on 6 Dec: the Spread the Sign promotions of 24-25 Nov (tools/promote_overlay.py) wrote poses and library entries
but never touched lexicon.json (last revision: 16 Nov). The matcher plays only what the lexicon lists, so 1,131 STS
signs that had passed the accuracy gate (signcheck + SA1 + SA2) were fingerspelled or captioned instead - in every
install of the data-final release.

    python tools/register_unlisted.py              show what WOULD change (changes nothing)
    python tools/register_unlisted.py --apply      register them (a backup of lexicon.json is taken first)

Rules: only a library entry whose lexicon record is missing or has NO versions; only its own poses/<id>.json, read and
hashed as it is; quarantined signs are skipped; status "unreviewed" (the status of every other playable sign that no
person has reviewed); provenance and licence from the file's own fields (lexicon_migrate.provenance_of).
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


def unlisted(signs: Path) -> list[tuple[str, dict]]:
    lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))["signs"]
    lex = L.load(signs) or {"signs": {}}
    quarantine = set(signcheck.load_quarantine(signs))    # the matcher's own rule: these never play
    out = []
    for e in lib:
        sid = e["id"]
        rec = lex["signs"].get(sid)
        if rec and rec.get("versions"):
            continue
        p = signs / "poses" / f"{sid}.json"
        if sid in quarantine or not p.is_file():
            continue
        try:
            pose = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if not isinstance(pose.get("frames"), list) or not pose["frames"]:
            continue
        out.append((sid, pose))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--signs", default=str(ROOT / "server" / "signs"))
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    signs = Path(a.signs)
    todo = unlisted(signs)
    kinds = {}
    for _, pose in todo:
        k = str(pose.get("source", "?")).split(":")[0][:30]
        kinds[k] = kinds.get(k, 0) + 1
    print(f"{len(todo)} sign(s) with a recording the lexicon does not list: {kinds}")
    if not a.apply:
        print("dry run: add --apply to register them as 'unreviewed'")
        return 0
    backup = signs.parent / "backups" / f"register_{time.strftime('%Y%m%d-%H%M%S')}"
    backup.mkdir(parents=True, exist_ok=True)
    shutil.copy2(L.path_for(signs), backup / "lexicon.json")
    stamp = L.now()
    with L.transaction(signs) as lx:
        for sid, pose in todo:
            rec = lx["signs"].get(sid) or {"versions": [], "active_version": None, "review": []}
            rec["versions"] = [M.version_one(signs, f"poses/{sid}.json", pose, None, stamp, "register_unlisted",
                                             "promoted without a lexicon entry")]
            rec["active_version"] = 1
            rec.setdefault("review", []).append({"at": stamp, "action": "migrated", "version": 1, "to": "unreviewed",
                                                 "by": "register_unlisted", "note": "in the library, passed the gate it "
                                                 "was promoted through, but never entered in the lexicon"})
            lx["signs"][sid] = rec
        lx.setdefault("licences", {}).setdefault("spread-the-sign", dict(M.LICENCES["spread-the-sign"]))
    print(f"registered {len(todo)}; backup of the old lexicon: {backup}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
