"""Download several lectures and save what Whisper heard, one text file each.

Nothing is measured here. This only gathers the raw material so that the matcher can be tuned on
some lectures and checked on another it has never seen.

    python tools/collect_transcripts.py LINK1 LINK2 LINK3 --out transcripts
"""
import argparse
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "server"))
import benchmark  # noqa: E402


def safe(title):
    """A title as a file name: letters and digits only, so nothing odd lands on the disk."""
    return re.sub(r"[^\w]+", "_", title, flags=re.UNICODE).strip("_")[:50] or "lecture"


def collect(links, out, fetch=None, listen=None):
    """Save one transcript per link; a link that fails is reported and skipped, never fatal."""
    fetch = fetch or benchmark.youtube_audio
    listen = listen or benchmark.read_audio
    os.makedirs(out, exist_ok=True)
    saved = []
    for i, link in enumerate(links, 1):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path, title = fetch(link, tmp)
                text, seconds = listen(path)
        except Exception as e:                      # one bad link must not lose the other two
            print(f"\n  link {i} FAILED: {e}\n")
            continue
        name = os.path.join(out, f"lecture{i}_{safe(title)}.txt")
        with open(name, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"  saved {name}  ({len(text.split())} words, {seconds:.0f}s of speech)")
        saved.append(name)
    return saved


def main():
    p = argparse.ArgumentParser()
    p.add_argument("links", nargs="+")
    p.add_argument("--out", default="transcripts")
    a = p.parse_args()
    saved = collect(a.links, a.out)
    print(f"\n  {len(saved)} of {len(a.links)} lectures saved in {a.out}")
    sys.exit(0 if saved else 1)


if __name__ == "__main__":
    main()
