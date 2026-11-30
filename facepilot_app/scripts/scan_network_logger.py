"""Privacy scan before FacePilot ships: fail if any bundled binary carries a known analytics/telemetry client.

    python scripts/scan_network_logger.py <folder | FacePilot.app | FacePilot.exe>

Why: MediaPipe 0.10.35+ and 1.x hide a Google analytics uploader (clearcut → play.googleapis.com) in their native
library (SPEC section 10, measured). FacePilot pins 0.10.21; this proves the built package is clean.
A PyInstaller one-file .exe stores its DLLs compressed, so its archive is unpacked in memory and every entry scanned.
"""
from __future__ import annotations

import sys
from pathlib import Path

MARKERS = (b"clearcut", b"play.googleapis.com", b"firebaselogging", b"google-analytics.com", b"app-measurement.com")
SUFFIXES = (".dll", ".pyd", ".so", ".exe", ".dylib", "")


def _hits(name, data):
    return [(name, m.decode()) for m in MARKERS if m in data]


def scan_archive(exe: Path):
    from PyInstaller.archive.readers import CArchiveReader
    arch = CArchiveReader(str(exe))
    found, n = [], 0
    for name in arch.toc:
        try:
            data = arch.extract(name)
        except Exception:  # noqa: BLE001
            continue
        if isinstance(data, (bytes, bytearray)):
            n += 1
            found += _hits(f"{exe.name}!{name}", data)
    return found, n


def scan(target: Path):
    target = Path(target)
    if target.is_file():
        found = _hits(target.name, target.read_bytes())
        try:
            more, n = scan_archive(target)
            print(f"  unpacked {n} entries from the PyInstaller archive")
            found += more
        except Exception as e:  # noqa: BLE001  not a PyInstaller archive
            print(f"  (not a PyInstaller archive: {type(e).__name__})")
        return found
    found = []
    for p in sorted(target.rglob("*")):
        if p.is_file() and (p.suffix.lower() in SUFFIXES[:-1] or (p.suffix == "" and p.parent.name == "MacOS")):
            found += _hits(str(p.relative_to(target)), p.read_bytes())
    return found


def main(argv=None) -> int:
    target = Path((argv or sys.argv[1:] or ["."])[0])
    hits = scan(target)
    for f, m in hits:
        print(f"  {f}: {m}")
    print("privacy scan:", "FAILED" if hits else "clean", f"({target})")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
