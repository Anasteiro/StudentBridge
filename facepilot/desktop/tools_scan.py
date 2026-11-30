"""Privacy scan of a folder before it ships: fail if any binary carries a known analytics/telemetry client.
    python tools_scan.py <folder>        exit 1 + list when something is found
Why: MediaPipe 0.10.35+ hides a Google analytics logger in its native library (SPEC §10)."""
from __future__ import annotations

import sys
from pathlib import Path

MARKERS = (b"clearcut", b"play.googleapis.com", b"firebaselogging", b"google-analytics.com", b"app-measurement.com")
SUFFIXES = (".dll", ".pyd", ".so", ".exe", ".dylib")


def scan(folder: Path) -> list[tuple[str, str]]:
    found = []
    for p in sorted(Path(folder).rglob("*")):
        if p.is_file() and p.suffix.lower() in SUFFIXES:
            data = p.read_bytes()
            for m in MARKERS:
                if m in data:
                    found.append((str(p.relative_to(folder)), m.decode()))
    return found


def main(argv=None) -> int:
    folder = Path((argv or sys.argv[1:] or ["."])[0])
    hits = scan(folder)
    for f, m in hits:
        print(f"  {f}: {m}")
    print("privacy scan:", "FAILED" if hits else "clean", f"({folder})")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
