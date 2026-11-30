"""Share the sign library with the team: one zip out, one zip in.

The code lives on GitHub. The DATA does not: the recorded signs (server/signs) are large, they grow every
day, and part of them comes from datasets whose terms do not allow public redistribution (see docs/DATA.md).
So the person who owns the library makes a zip, and teammates install it.

    python tools/data_pack.py make               -> SignBridge_data_<date>.zip in the project folder
    python tools/data_pack.py install FILE.zip   -> puts the library in place (your current one is backed up first)
    python tools/data_pack.py info FILE.zip      -> what is inside, without installing

What goes in the zip: server/signs/ (library.json, lexicon.json, poses/, clips/, avatars/, meta/) and a
DATA_MANIFEST.json with counts and the licence notes. Never: settings.txt, keys, certificates, backups,
transcripts, downloaded models.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import json
import os
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIGNS = ROOT / "server" / "signs"
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

NEVER = ["*.key", "*.pem", "*.crt", "*.p12", "*.pfx", ".env", "settings.txt", "*.bak", "*.part", "*.log"]
LICENCE_NOTES = {
    "dictasign": "SignAvatars / Dicta-Sign derived (source 'dictasign:*'): non-commercial research only, "
                 "access by request. Team-internal use for this educational project only.",
    "spreadthesign": "Spread the Sign derived: the site publishes no reuse licence. Team-internal, never public.",
    "gsl": "GSL Dataset (NTUA/CERTH): CC BY 4.0, credit the authors.",
    "other": "Recorded by us or from sources listed in THIRD_PARTY.md.",
}


def _skip(name: str) -> bool:
    return any(fnmatch.fnmatch(name.lower(), p) for p in NEVER)


def _source_of(pose_file: Path) -> str:
    """Read the motion file's own "source" field (it comes AFTER the frames, so the whole file is parsed)."""
    try:
        src = str(json.loads(pose_file.read_text(encoding="utf-8")).get("source") or "").lower()
    except (OSError, ValueError, AttributeError):
        return "other"
    if src.startswith("dictasign"):
        return "dictasign"
    if "spreadthesign" in src or "spread the sign" in src or src.startswith("sts"):
        return "spreadthesign"
    if src.startswith("dataset:"):          # GSL Dataset (NTUA/CERTH) feeder output: kep / police / health
        return "gsl"
    return "other"


def manifest(signs: Path) -> dict:
    lib = {}
    try:
        lib = json.loads((signs / "library.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    entries = lib.get("signs", []) if isinstance(lib, dict) else lib
    poses = [p for p in (signs / "poses").glob("*.json")] if (signs / "poses").exists() else []
    statuses = {}
    try:
        lex = json.loads((signs / "lexicon.json").read_text(encoding="utf-8"))
        for s in (lex.get("signs") or {}).values() if isinstance(lex.get("signs"), dict) else []:
            for v in s.get("versions", []):
                statuses[v.get("status", "?")] = statuses.get(v.get("status", "?"), 0) + 1
    except (OSError, ValueError, AttributeError):
        pass
    sources = {}
    for p in poses:
        k = _source_of(p)
        sources[k] = sources.get(k, 0) + 1
    return {
        "made": dt.datetime.now().isoformat(timespec="seconds"),
        "library_signs": len(entries),
        "pose_files": len(poses),
        "letter_poses": sum(p.name.startswith("letter-") for p in poses),
        "clips": len(list((signs / "clips").glob("*"))) if (signs / "clips").exists() else 0,
        "version_statuses": statuses,
        "pose_sources": sources,
        "licence_notes": {k: LICENCE_NOTES[k] for k in sources},
        "rule": "Private to the SignBridge team. Do not publish, upload publicly or use commercially.",
    }


def readme(m: dict) -> str:
    src = "\n".join(f"| {k} | {n} | {LICENCE_NOTES[k]} |" for k, n in m["pose_sources"].items())
    return f"""# SignBridge sign library - made {m['made'][:10]}

**Private to the SignBridge team. Do not publish, re-upload publicly or use commercially.**

## What is inside
- `server/signs/library.json` - the vocabulary: {m['library_signs']} signs (gloss + Greek trigger words)
- `server/signs/lexicon.json` - the quality gate: every recorded version and its status
  (approved/unreviewed play; pending/rejected never play). Statuses: {m['version_statuses'] or 'n/a'}
- `server/signs/poses/` - {m['pose_files']} motion files (bone rotations per frame), incl. {m['letter_poses']} fingerspelling letters
- `server/signs/clips/` - {m['clips']} signs kept as short videos
- `server/signs/avatars/` - 3D characters (.vrm)
- `server/signs/meta/` - lecture plan, import records, Dicta-Sign/SignAvatars gloss list
- `DATA_MANIFEST.json` - the same numbers, machine-readable

## How to use it
1. Get the code: clone https://github.com/Anasteiro/StudentBridge and run `signbridge/server/setup.bat` once.
2. Do NOT unzip this by hand. Run `server/install_data.bat` (Mac: `install_data.command`) and drag this zip in.
   Your current `server/signs` is copied to `server/backups/` first.
3. Restart `server/start.bat`, open http://localhost:8000, type `βιβλιοθήκη`: the character should move.
4. Review new signs at http://localhost:8000/review . Only approved signs should be shown in a demo.
5. Recorded new signs? Run `server/share_data.bat` and tell the team before uploading a new zip.

## Where each sign came from (licences)
| Source | Motion files | Terms |
|---|---|---|
{src}

Every motion file has a `source` field, so restricted signs can be filtered out if this ever goes public.
GSL Dataset: credit Adaloglou, Kosmopoulos et al. (NTUA/CERTH, CC BY 4.0). More: docs/DATA.md in the repo.

## Not included (each PC gets these itself)
Speech/pose models (downloaded on first start), settings.txt and keys, raw source videos, backups, transcripts.
"""


def make(out: Path | None = None) -> Path:
    if not (SIGNS / "library.json").exists():
        sys.exit("No server/signs/library.json here - run start.bat once, or this PC has no library to share.")
    out = out or ROOT / f"SignBridge_data_{dt.date.today():%Y-%m-%d}.zip"
    man = manifest(SIGNS)
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(SIGNS.rglob("*")):
            if p.is_file() and not _skip(p.name):
                z.write(p, Path("server") / "signs" / p.relative_to(SIGNS))
                n += 1
        z.writestr("DATA_MANIFEST.json", json.dumps(man, ensure_ascii=False, indent=1))
        z.writestr("README_DATA.md", readme(man))
    mb = out.stat().st_size / 2**20
    print(f"Made {out.name}: {n} files, {mb:.0f} MB")
    print(f"  {man['library_signs']} signs in the library, {man['pose_files']} motion files, {man['clips']} clips")
    print(f"  sources: {man['pose_sources']}")
    print("Share it PRIVATELY with the team (see docs/DATA.md). Never on a public page.")
    return out


def _is_junk(name: str) -> bool:
    parts = name.split("/")
    return parts[0] == "__MACOSX" or any(p == ".DS_Store" or p.startswith("._") for p in parts)


def _open_pack(path: Path):
    """A data pack as {relative name: opener}, whichever way it reached this PC.

    Accepted: the zip exactly as `make` wrote it; the same zip re-compressed by Finder / Windows (everything inside one
    extra folder, plus macOS junk like __MACOSX); or that folder already unzipped (Safari and Finder unzip on their
    own). Returns (files, manifest). Exits with a plain message if it is none of these.
    """
    path = Path(str(path).strip().strip('"').strip("'")).expanduser()
    if not path.exists():
        sys.exit(f"Cannot find {path}. Drag the SignBridge_data_....zip into the window again.")
    files: dict = {}
    if path.is_dir():
        for f in path.rglob("*"):
            rel = f.relative_to(path).as_posix()
            if f.is_file() and not _is_junk(rel):
                files[rel] = (lambda f=f: open(f, "rb"))
    else:
        if not zipfile.is_zipfile(path):
            sys.exit(f"{path.name} is not a zip file.")
        z = zipfile.ZipFile(path)
        for n in z.namelist():
            if not n.endswith("/") and not _is_junk(n):
                files[n] = (lambda n=n: z.open(n))
    if "DATA_MANIFEST.json" not in files:
        # one wrapper folder (Finder "Compress", Windows "Send to > Compressed folder", or an unzipped copy)
        hits = [n for n in files if n.count("/") == 1 and n.endswith("/DATA_MANIFEST.json")]
        if len(hits) != 1:
            top = sorted({n.split("/")[0] for n in files})[:6]
            sys.exit("This is not a SignBridge data zip: DATA_MANIFEST.json was not found in it.\n"
                     f"  What I see inside: {', '.join(top) or 'nothing'}\n"
                     "  Use the original SignBridge_data_<date>.zip from the team (not one you re-made or edited).")
        prefix = hits[0][: -len("DATA_MANIFEST.json")]
        files = {n[len(prefix):]: o for n, o in files.items() if n.startswith(prefix)}
    with files["DATA_MANIFEST.json"]() as f:
        try:
            manifest_ = json.loads(f.read().decode("utf-8"))
        except ValueError:
            sys.exit("DATA_MANIFEST.json inside is damaged. Ask for the zip again.")
    return files, manifest_


def info(zip_path: Path) -> dict:
    return _open_pack(zip_path)[1]


def install(zip_path: Path) -> None:
    files, m = _open_pack(zip_path)
    names = list(files)
    bad = [n for n in names if not (n in ("DATA_MANIFEST.json", "README_DATA.md") or n.startswith("server/signs/"))
           or ".." in Path(n).parts or n.startswith("/")]
    if bad:
        sys.exit(f"Refusing: unexpected paths in the zip, e.g. {bad[0]}")
    if SIGNS.exists() and any(SIGNS.iterdir()):
        keep = ROOT / "server" / "backups" / f"signs_before_install_{dt.datetime.now():%Y%m%d_%H%M%S}"
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(SIGNS, keep)
        print(f"Your current library was copied to {keep.relative_to(ROOT)}")
    for n in names:
        if n.startswith("server/signs/"):
            target = ROOT / n
            target.parent.mkdir(parents=True, exist_ok=True)
            with files[n]() as src, open(target, "wb") as dst:
                shutil.copyfileobj(src, dst)
    print(f"Installed: {m.get('library_signs', '?')} signs, {m.get('pose_files', '?')} motion files (made {m.get('made', '?')}).")
    print("Restart start.bat to use them.")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("make"); a.add_argument("--out")
    b = sub.add_parser("install"); b.add_argument("zip")
    c = sub.add_parser("info"); c.add_argument("zip")
    x = ap.parse_args()
    if x.cmd == "make":
        make(Path(x.out) if x.out else None)
    elif x.cmd == "install":
        install(Path(x.zip))
    else:
        print(json.dumps(info(Path(x.zip)), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
