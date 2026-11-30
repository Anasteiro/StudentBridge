"""Downloads sign-language datasets from Zenodo (or any direct link) and unpacks them
into one folder, ready for the feeder page.  Standard library only.

  python fetch_data.py                      -> asks everything (recommended)
  python fetch_data.py --dest D:\\signdata   -> choose the folder
  python fetch_data.py --url <direct link>  -> any direct download link (e.g. from the SL-ReDu authors)

Safe to stop (Ctrl+C) and run again: finished files are skipped, half files resume.
"""
import argparse
import hashlib
import json
import shutil
import sys
import tarfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_RECORD = "3941811"          # GSL Dataset (CC BY 4.0)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36 SignBridge-fetch/1.1", "Accept": "*/*"}
GB = 1024 ** 3
FEEDER_PATH_FILE = HERE / "feeder_path.txt"


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024


def open_url(url, headers=None, timeout=60):
    # some university servers answer 404/403 for one spelling of the address only: also try http<->https
    alt = url.replace("http://", "https://", 1) if url.startswith("http://") else url.replace("https://", "http://", 1)
    last = None
    for u in (url, alt):
        try:
            req = urllib.request.Request(u, headers={**UA, **(headers or {})})
            return urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (403, 404):
                raise
        except urllib.error.URLError as e:
            last = e
    raise last


def record_files(record_id, api="https://zenodo.org"):
    """Returns (title, license, [ {name,size,md5,url} ])."""
    with open_url(f"{api}/api/records/{record_id}") as r:
        rec = json.load(r)
    meta = rec.get("metadata", {})
    lic = meta.get("license", {})
    lic = lic.get("id") if isinstance(lic, dict) else lic
    files = rec.get("files")
    if isinstance(files, dict):               # newer Zenodo layout
        entries = files.get("entries")
        if isinstance(entries, dict):
            files = list(entries.values())
        else:
            with open_url(f"{api}/api/records/{record_id}/files") as r:
                files = json.load(r).get("entries", [])
            if isinstance(files, dict):
                files = list(files.values())
    out = []
    for f in files or []:
        name = f.get("key") or f.get("filename") or f.get("name")
        links = f.get("links", {})
        url = links.get("self") or links.get("download") or f"{api}/records/{record_id}/files/{urllib.parse.quote(name)}?download=1"
        md5 = (f.get("checksum") or "").replace("md5:", "") or None
        out.append({"name": name, "size": int(f.get("size", 0)), "md5": md5, "url": url})
    return meta.get("title", f"zenodo {record_id}"), lic, out


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url, dest: Path, size=0, md5=None, tries=8):
    """Resumable download to dest. Returns True when dest is complete and verified."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and (not size or dest.stat().st_size == size):
        if not md5 or md5_of(dest) == md5:
            print(f"  already downloaded: {dest.name}")
            return True
    part = dest.with_name(dest.name + ".part")
    for attempt in range(1, tries + 1):
        have = part.stat().st_size if part.exists() else 0
        try:
            headers = {"Range": f"bytes={have}-"} if have else {}
            with open_url(url, headers) as r:
                if have and r.status != 206:      # server ignored Range -> start over
                    have = 0
                total = have + int(r.headers.get("Content-Length") or 0)
                total = total or size
                t0, done = time.time(), have
                with open(part, "ab" if have else "wb") as out:
                    while True:
                        chunk = r.read(1 << 20)
                        if not chunk:
                            break
                        out.write(chunk)
                        done += len(chunk)
                        rate = (done - have) / max(time.time() - t0, 0.001)
                        pct = f"{done * 100 / total:5.1f}%" if total else "  ?  "
                        print(f"\r  {dest.name}: {pct}  {human(done)} / {human(total)}  {human(rate)}/s   ", end="", flush=True)
            print()
            if size and part.stat().st_size != size:
                raise IOError(f"size {part.stat().st_size} != expected {size}")
            if md5 and md5_of(part) != md5:
                part.unlink()
                raise IOError("checksum mismatch, file removed")
            part.replace(dest)
            return True
        except (urllib.error.URLError, IOError, OSError, TimeoutError) as e:
            print(f"\n  problem ({e}); retry {attempt}/{tries} in {min(5 * attempt, 30)}s ...")
            time.sleep(min(5 * attempt, 30))
    return False


def safe_extract_zip(zpath: Path, target: Path):
    target.mkdir(parents=True, exist_ok=True)
    root = target.resolve()
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        for i, info in enumerate(z.infolist(), 1):
            out = (target / info.filename).resolve()
            if root != out and root not in out.parents:
                raise RuntimeError(f"unsafe path in archive: {info.filename}")
            if i % 200 == 0:
                print(f"\r  unpacking {i}/{len(names)} ...", end="", flush=True)
            z.extract(info, target)
    print(f"\r  unpacked {len(names)} files into {target}      ")


def safe_extract_tar(tpath: Path, target: Path):
    target.mkdir(parents=True, exist_ok=True)
    root = target.resolve()
    with tarfile.open(tpath) as t:
        members = t.getmembers()
        for m in members:
            out = (target / m.name).resolve()
            if root != out and root not in out.parents or m.issym() or m.islnk():
                raise RuntimeError(f"unsafe entry in archive: {m.name}")
        t.extractall(target, members=members)
    print(f"  unpacked {len(members)} files into {target}")


def unpack(path: Path, target: Path, keep):
    n = path.name.lower()
    if n.endswith(".zip"):
        safe_extract_zip(path, target)
    elif n.endswith((".tar", ".tar.gz", ".tgz", ".tar.bz2", ".tar.xz")):
        safe_extract_tar(path, target)
    elif n.endswith((".rar", ".7z")):
        print(f"  {path.name} needs 7-Zip to unpack (https://www.7-zip.org): right-click -> 7-Zip -> Extract to '{target}'.")
        return
    else:                                       # plain file (e.g. one video): move it next to the rest
        target.mkdir(parents=True, exist_ok=True)
        path.replace(target / path.name)
        return
    if not keep:
        path.unlink()


def pick_files(files, args):
    print("\nFiles in this dataset:")
    for i, f in enumerate(files, 1):
        print(f"  {i:2d}. {f['name']}   ({human(f['size'])})")
    total = sum(f["size"] for f in files)
    print(f"  total: {human(total)}")
    if args.all:
        return files
    if args.match:
        keys = [k.lower() for k in args.match]
        return [f for f in files if any(k in f["name"].lower() for k in keys)]
    print("\nWhich to download? Type numbers separated by commas (e.g. 1,3), a word that is in the name")
    print("(e.g. isolated), or 'all'.  Isolated single-sign videos are what the feeder needs.")
    ans = input("> ").strip()
    if ans.lower() == "all":
        return files
    chosen = []
    for part in ans.replace(" ", "").split(","):
        if part.isdigit() and 1 <= int(part) <= len(files):
            chosen.append(files[int(part) - 1])
        elif part:
            chosen += [f for f in files if part.lower() in f["name"].lower() and f not in chosen]
    return chosen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dest", help="folder for the data, e.g. D:\\signdata")
    ap.add_argument("--record", default=DEFAULT_RECORD, help="Zenodo record number (default: GSL Dataset)")
    ap.add_argument("--url", action="append", default=[], help="direct download link (repeatable)")
    ap.add_argument("--match", action="append", help="download only files whose name contains this (repeatable)")
    ap.add_argument("--all", action="store_true", help="download every file")
    ap.add_argument("--list", action="store_true", help="only list the files and exit")
    ap.add_argument("--keep", action="store_true", help="keep the .zip after unpacking")
    ap.add_argument("--yes", action="store_true", help="do not ask for confirmation")
    ap.add_argument("--api", default="https://zenodo.org", help=argparse.SUPPRESS)
    ap.add_argument("--no-direct", action="store_true", help="skip the Zenodo part (use with --url)")
    args = ap.parse_args()

    dest = args.dest or input("Folder for the data (e.g. D:\\signdata): ").strip().strip('"')
    if not dest:
        sys.exit("No folder given.")
    dest = Path(dest).expanduser()

    jobs = []   # (name, url, size, md5, subfolder)
    if not args.no_direct and not args.url:
        try:
            title, lic, files = record_files(args.record, args.api)
        except Exception as e:
            sys.exit(f"Could not read Zenodo record {args.record}: {e}\n"
                     f"Check your internet connection, or open https://zenodo.org/records/{args.record} in the browser,\n"
                     f"right-click a file's Download button -> Copy link, and run:  python fetch_data.py --url <link>")
        print(f"\n{title}\nLicense: {lic or 'see the Zenodo page'}  (credit the authors in the app and pitch)")
        if not files:
            sys.exit("This record lists no files.")
        chosen = pick_files(files, args)
        if args.list:
            return
        sub = f"zenodo-{args.record}"
        jobs += [(f["name"], f["url"], f["size"], f["md5"], sub) for f in chosen]
    for u in args.url:
        name = Path(urllib.parse.urlparse(u).path).name or "download.bin"
        jobs.append((urllib.parse.unquote(name), u, 0, None, "extra"))

    if not jobs:
        sys.exit("Nothing selected.")
    need = sum(j[2] for j in jobs)
    dest.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(dest).free
    print(f"\nTo download: {len(jobs)} file(s), {human(need) if need else 'size unknown'}.  Free space on that drive: {human(free)}.")
    if need and free < need * 2.1:
        print("WARNING: unpacking needs about twice the download size. Free more space or choose another drive.")
    if not args.yes and input("Start? [y/N] ").strip().lower() != "y":
        return

    failed = []
    for name, url, size, md5, sub in jobs:
        print(f"\n== {name}")
        target = dest / sub
        archive = dest / "_downloads" / name
        if not download(url, archive, size, md5):
            failed.append(name)
            continue
        try:
            unpack(archive, target, args.keep)
        except (RuntimeError, zipfile.BadZipFile, tarfile.TarError) as e:
            print(f"  could not unpack: {e}")
            failed.append(name)
            continue

    FEEDER_PATH_FILE.write_text(str(dest), encoding="utf-8")
    print("\n" + "=" * 60)
    if failed:
        print("These did not finish (run the same command again to resume):\n  " + "\n  ".join(failed))
    print(f"Data folder: {dest}")
    print("Next: run feeder.bat -> the page opens with this folder already filled in -> 1. Scan.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped. Run it again to resume.")
