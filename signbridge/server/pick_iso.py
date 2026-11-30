"""Picks a balanced few clips per word from the GSL isolated list and unpacks ONLY those from the big .tar.gz.

Why: the whole isolated set is 25 GB; the feeder needs about 10 clips per word from different signers.

  python pick_iso.py --tar C:\\Users\\you\\Downloads\\GSL_isolated.tar.gz --csv C:\\Users\\you\\Downloads\\train_greek_iso.csv
  python pick_iso.py --csv train_greek_iso.csv --list-only        (no .tar.gz needed: shows what would be picked)

Options: --dest FOLDER (default C:\\signdata\\gsl_iso)   --per-gloss N (default 10)   --csv may be given several times.
Nothing is executed from the archive: files are only copied out, one flat file at a time, under names we build ourselves.
Safe to stop (Ctrl+C) and run again.   Standard library only.
"""
import argparse
import collections
import hashlib
import re
import sys
import tarfile
import time
from pathlib import Path

VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v"}
HERE = Path(__file__).resolve().parent


def base_gloss(g: str) -> str:
    """'ΕΓΩ(1)' -> 'ΕΓΩ' (the feeder drops the (…) markers too, so variants end up together)."""
    return re.sub(r"\([^)]*\)", "", g).strip() or g


def read_lists(csvs):
    rows = []
    for c in csvs:
        for line in Path(c).read_text(encoding="utf-8", errors="replace").splitlines():
            p = line.split("|")
            if len(p) >= 2 and p[0].strip() and "/" in p[0].replace("\\", "/"):
                rows.append((p[0].strip().replace("\\", "/"), p[1].strip()))
    return rows


def signer_of(path: str) -> str:
    m = re.search(r"signer[_\-]?(\d+)", path, re.I)
    return m.group(1) if m else "?"


def pick(rows, per):
    """Round-robin over signers (so no word comes from one person only), pseudo-randomly inside each signer."""
    groups = collections.defaultdict(list)
    for path, gloss in rows:
        groups[base_gloss(gloss)].append((path, gloss))
    chosen = []
    for word, items in sorted(groups.items()):
        by = collections.defaultdict(list)
        for it in items:
            by[signer_of(it[0])].append(it)
        for q in by.values():
            q.sort(key=lambda it: hashlib.sha1(it[0].encode()).hexdigest())
        queues = [q for _, q in sorted(by.items())]
        out = []
        while len(out) < per and any(queues):
            for q in queues:
                if q and len(out) < per:
                    out.append(q.pop(0))
        chosen += out
    return chosen, groups


class Counting:
    """File wrapper that counts compressed bytes read, for the progress line."""
    def __init__(self, f):
        self.f, self.n = f, 0

    def read(self, k=-1):
        b = self.f.read(k)
        self.n += len(b)
        return b


def safe_name(s: str) -> str:
    return re.sub(r"[^\w.\-]+", "_", s, flags=re.UNICODE)[:120]


def extract(tar_path, chosen, dest: Path):
    want = {p: g for p, g in chosen}
    keys = set(want)
    seen, files, t0, last = set(), 0, time.time(), 0
    size = Path(tar_path).stat().st_size
    raw = Counting(open(tar_path, "rb"))
    with tarfile.open(fileobj=raw, mode="r|gz") as tf:
        for m in tf:
            if not m.isfile():
                continue
            parts = [x for x in m.name.replace("\\", "/").split("/") if x not in ("", ".", "..")]
            if len(parts) < 2 or any("depth" in x.lower() for x in parts):
                continue
            leaf = parts[-1]
            stem, ext = (leaf.rsplit(".", 1) + [""])[:2] if "." in leaf else (leaf, "")
            hit = None
            for i in range(len(parts) - 1):
                a, b = parts[i], parts[i + 1]
                if i + 1 == len(parts) - 1:                      # b is the file itself: a video named like glossesNNNN.mp4
                    if "." + ext.lower() in VIDEO_EXT and f"{a}/{stem}" in keys:
                        hit = (f"{a}/{stem}", "video")
                elif i + 2 < len(parts) and f"{a}/{b}" in keys:  # a/b/ is a folder of pictures
                    hit = (f"{a}/{b}", "frames")
                if hit:
                    break
            if hit:
                key, kind = hit
                a, b = key.split("/")
                if kind == "frames":
                    out = dest / safe_name(a) / safe_name(b) / safe_name(leaf)
                else:                                            # video: same place as in the list (+ extension), so the feeder finds its word
                    out = dest / safe_name(a) / safe_name(leaf)
                if not out.exists():
                    out.parent.mkdir(parents=True, exist_ok=True)
                    f = tf.extractfile(m)
                    tmp = out.with_suffix(out.suffix + ".part")
                    with open(tmp, "wb") as w:
                        while True:
                            blk = f.read(1 << 20)
                            if not blk:
                                break
                            w.write(blk)
                    tmp.replace(out)
                    files += 1
                seen.add(key)
            if time.time() - last > 15:
                last = time.time()
                pct = 100 * raw.n / max(1, size)
                print(f"  {pct:5.1f}% of the archive read, {len(seen)}/{len(keys)} clips found, {files} files written")
    print(f"Done: {len(seen)}/{len(keys)} clips found, {files} files written, {time.time() - t0:.0f}s.")
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tar")
    ap.add_argument("--csv", action="append", required=True)
    ap.add_argument("--dest", default=r"C:\signdata\gsl_iso")
    ap.add_argument("--per-gloss", type=int, default=10)
    ap.add_argument("--list-only", action="store_true")
    a = ap.parse_args()
    rows = read_lists(a.csv)
    chosen, groups = pick(rows, a.per_gloss)
    few = sorted((w, len(v)) for w, v in groups.items() if len(v) < 5)
    print(f"{len(rows)} clips listed, {len(groups)} words -> picking {len(chosen)} clips (up to {a.per_gloss} per word, mixed signers).")
    if few:
        print(f"Words with fewer than 5 clips (will be weak): {len(few)}  e.g. " + ", ".join(f"{w}({n})" for w, n in few[:8]))
    dest = Path(a.dest)
    if a.list_only:
        return
    if not a.tar or not Path(a.tar).is_file():
        sys.exit("Give --tar with the path of GSL_isolated.tar.gz")
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "iso_selected.csv").write_text("\n".join(f"{p}|{g}" for p, g in chosen) + "\n", encoding="utf-8")
    seen = extract(a.tar, chosen, dest)
    missing = len({p for p, _ in chosen} - seen)
    if missing:
        print(f"WARNING: {missing} listed clips were not found inside the archive (names differ?). Check the file names.")
    print(f"\nFolder ready: {dest}\nNext: open the feeder page, put this folder in the path box, Scan, then Start.")


if __name__ == "__main__":
    main()
