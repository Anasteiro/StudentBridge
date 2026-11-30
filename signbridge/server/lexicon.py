"""The sign lexicon: which recording each sign plays, where it came from, and whether it may play.

This module is the ONLY code that writes server/signs/lexicon.json. Everything else asks it.

Why a separate file
-------------------
library.json (the words) and poses/*.json (the motion) keep their old format, so nothing that reads them
breaks, and Phase 0 code still runs on the same folder. lexicon.json adds, per sign:

  versions        every recording the sign has ever had. A correction is a NEW version in a NEW file
                  (poses/<id>.v<N>.json); no recording is ever overwritten or deleted by this module.
  status          per version: unreviewed (existed before the gate; plays), pending (new; does not play),
                  approved (you checked it; plays), rejected / needs_correction (never play).
  active_version  the version that plays. Only an unreviewed or approved version can be active.
  provenance      each fact with its basis: "recorded" (read from the file or the tool that made it),
                  "inferred" (derived by a stated rule) or "unknown". Missing facts stay unknown.
  linguistic      ALWAYS "unverified" unless a qualified GSL signer verified the sign. Nothing in SignBridge
                  sets it: technical approval by the owner is not linguistic verification.

Safety
------
  * one operating-system lock (on lexicon.lock) for every writer, across processes (server, feeder, importer,
    tools); the system frees it when its holder exits, even by a crash, so a dead writer never blocks the next;
  * each write: validate -> temp file -> flush + fsync -> atomic rename, and the previous good copy is kept
    as lexicon.prev.json. A crash leaves either the old or the new file, never half of one;
  * a recording file is written (atomically, never over an existing file) BEFORE the lexicon names it, so an
    interruption can leave at most an unregistered file - which never plays and which check() reports.

Why JSON and not SQLite: ~1,200 signs and a few writes a day; you can open, copy, back up and diff a JSON
file, every existing tool already speaks JSON, and the lock + atomic rename give the guarantees needed
here. SQLite would add a second storage format beside library.json and poses/ for no measurable gain.
"""
import contextlib
import copy
import datetime
import hashlib
import json
import os
import re
import threading
import time
from pathlib import Path

SCHEMA = 1
FILE_NAME = "lexicon.json"
PREV_NAME = "lexicon.prev.json"
LOCK_NAME = "lexicon.lock"

STATUSES = ("unreviewed", "pending", "approved", "rejected", "needs_correction")
PLAYABLE = frozenset({"unreviewed", "approved"})
ACTIONS = {"approve": "approved", "reject": "rejected", "needs_correction": "needs_correction"}
SYSTEM_ACTIONS = ("added", "migrated", "activated", "deactivated")
LINGUISTIC = ("unverified", "signer_verified")
BASIS = ("recorded", "inferred", "unknown")
SIGN_ID = re.compile(r"^[\w\-]{1,60}$")
FILE_RE = re.compile(r"^(poses|clips)/[\w\-.]{1,120}$")

LOCK_TIMEOUT_S = 20.0
_thread_lock = threading.RLock()


class LexiconError(Exception):
    pass


class NoChange(Exception):
    """Raised inside a transaction to leave the lexicon exactly as it was (nothing is written)."""


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def fact(value, basis: str, source: str = ""):
    """One provenance fact. basis: recorded / inferred / unknown. An unknown fact has value None."""
    if basis not in BASIS:
        raise ValueError(basis)
    if basis == "unknown":
        value = None
    out = {"value": value, "basis": basis}
    if source:
        out["from"] = source
    return out


UNKNOWN = {"value": None, "basis": "unknown"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def empty():
    return {"schema": SCHEMA, "revision": 0, "updated": now(), "signs": {}, "orphans": {}, "licences": {}}


# ---------------------------------------------------------------- validation
def validate(data) -> list:
    """Every problem with the structure, as text. An empty list means it may be written."""
    errs = []
    if not isinstance(data, dict):
        return ["the lexicon is not an object"]
    if data.get("schema") != SCHEMA:
        errs.append(f"schema is {data.get('schema')!r}, expected {SCHEMA}")
    if not isinstance(data.get("revision"), int) or data["revision"] < 0:
        errs.append("revision must be a whole number >= 0")
    for key in ("signs", "orphans", "licences"):
        if not isinstance(data.get(key), dict):
            errs.append(f"'{key}' must be an object")
    if errs:
        return errs
    files_seen = {}
    for sid, rec in data["signs"].items():
        where = f"sign {sid}"
        if not SIGN_ID.match(sid):
            errs.append(f"{where}: invalid id")
        if not isinstance(rec, dict) or not isinstance(rec.get("versions"), list):
            errs.append(f"{where}: needs a 'versions' list")
            continue
        nums = []
        for v in rec["versions"]:
            if not isinstance(v, dict):
                errs.append(f"{where}: a version is not an object")
                continue
            n = v.get("version")
            vw = f"{where} v{n}"
            if not isinstance(n, int) or n < 1:
                errs.append(f"{where}: version number {n!r} must be a whole number >= 1")
            nums.append(n)
            f = v.get("file")
            if not isinstance(f, str) or not FILE_RE.match(f) or ".." in f:
                errs.append(f"{vw}: file {f!r} must be poses/<name> or clips/<name>")
            elif f in files_seen and files_seen[f] != (sid, n):
                errs.append(f"{vw}: file {f} is already version {files_seen[f][1]} of {files_seen[f][0]}")
            else:
                files_seen[f] = (sid, n)
            if v.get("status") not in STATUSES:
                errs.append(f"{vw}: status {v.get('status')!r} is not one of {', '.join(STATUSES)}")
            if v.get("linguistic") not in LINGUISTIC:
                errs.append(f"{vw}: linguistic must be one of {LINGUISTIC}")
            elif v["linguistic"] == "signer_verified" and not (v.get("linguistic_by") and v.get("linguistic_at")):
                errs.append(f"{vw}: signer_verified needs linguistic_by and linguistic_at")
            sha = v.get("sha256")
            if sha is not None and not (isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha)):
                errs.append(f"{vw}: sha256 must be 64 hex characters")
            for k, fct in (v.get("provenance") or {}).items():
                if not isinstance(fct, dict) or fct.get("basis") not in BASIS:
                    errs.append(f"{vw}: provenance '{k}' needs a basis ({', '.join(BASIS)})")
        if len(set(nums)) != len(nums):
            errs.append(f"{where}: version numbers repeat")
        act = rec.get("active_version")
        if act is not None:
            av = next((v for v in rec["versions"] if isinstance(v, dict) and v.get("version") == act), None)
            if av is None:
                errs.append(f"{where}: active_version {act} does not exist")
            elif av.get("status") not in PLAYABLE:
                errs.append(f"{where}: active_version {act} is {av.get('status')}, which may not play")
        for r in rec.get("review") or []:
            if not isinstance(r, dict) or r.get("action") not in set(ACTIONS) | set(SYSTEM_ACTIONS):
                errs.append(f"{where}: review entry with unknown action {r!r:.80}")
    for f, o in data["orphans"].items():
        if not FILE_RE.match(f):
            errs.append(f"orphan {f}: invalid file name")
        if not isinstance(o, dict):
            errs.append(f"orphan {f}: must be an object")
    return errs


# ---------------------------------------------------------------- files
def path_for(signs_dir) -> Path:
    return Path(signs_dir) / FILE_NAME


def atomic_write_bytes(path: Path, data: bytes, exclusive: bool = False):
    """Write `data` to `path` so a crash leaves either the old file or the new one, never a mix.
    exclusive=True refuses to replace an existing file (recordings are never overwritten)."""
    path = Path(path)
    if exclusive and path.exists():
        raise LexiconError(f"{path.name} already exists; recordings are never overwritten")
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.part")
    try:
        with open(tmp, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        if exclusive and path.exists():
            raise LexiconError(f"{path.name} appeared while writing; not replaced")
        os.replace(tmp, path)
    finally:
        with contextlib.suppress(OSError):
            tmp.unlink()
    if hasattr(os, "O_DIRECTORY"):            # make the rename itself durable (Linux/macOS)
        with contextlib.suppress(OSError):
            fd = os.open(path.parent, os.O_DIRECTORY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)


def atomic_write_json(path: Path, obj, exclusive=False, indent=1):
    atomic_write_bytes(path, json.dumps(obj, ensure_ascii=False, indent=indent).encode("utf-8"), exclusive)


def _read_json(path: Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load(signs_dir):
    """The lexicon, validated; None when there is none yet. Raises LexiconError when it is broken."""
    p = path_for(signs_dir)
    if not p.exists():
        return None
    try:
        data = _read_json(p)
    except (OSError, ValueError) as e:
        raise LexiconError(f"{p.name} cannot be read: {e}")
    errs = validate(data)
    if errs:
        raise LexiconError(f"{p.name} is not valid: " + "; ".join(errs[:5]))
    return data


def load_for_playback(signs_dir):
    """(lexicon or None, warning or None). Never raises: a broken file falls back to the previous good copy,
    and with neither the caller gets None plus a warning (see matcher: then nothing new can play)."""
    try:
        return load(signs_dir), None
    except LexiconError as e:
        prev = Path(signs_dir) / PREV_NAME
        try:
            data = _read_json(prev)
            if not validate(data):
                return data, f"{e} - using the previous good copy ({PREV_NAME})"
        except (OSError, ValueError):
            pass
        return None, f"{e} - and no good previous copy"


# ---------------------------------------------------------------- the lock
def _try_lock(fd) -> bool:
    if os.name == "nt":
        import msvcrt
        os.lseek(fd, 0, os.SEEK_SET)
        try:
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            return True
        except OSError:
            return False
    import fcntl
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def _unlock(fd):
    with contextlib.suppress(OSError):
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN)


@contextlib.contextmanager
def _locked(signs_dir, timeout=None):
    """One writer at a time, across threads AND processes (the server, the feeder, the importer, tools).

    An operating-system lock on lexicon.lock (flock on macOS/Linux, msvcrt on Windows). The system releases it
    the moment its holder exits - even a crash or a killed process - so a dead writer never blocks the next.
    The file itself stays; it only says who held the lock last.
    """
    timeout = LOCK_TIMEOUT_S if timeout is None else timeout
    lock = Path(signs_dir) / LOCK_NAME
    with _thread_lock:
        fd = os.open(lock, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            start = time.time()
            while not _try_lock(fd):
                if time.time() - start > timeout:
                    raise LexiconError("the lexicon is busy (another program is writing); try again")
                time.sleep(0.05)
            try:
                with contextlib.suppress(OSError):
                    os.lseek(fd, 1, os.SEEK_SET)          # byte 0 is the locked byte on Windows
                    os.write(fd, json.dumps({"pid": os.getpid(), "at": time.time()}).encode() + b"\n" * 8)
                yield
            finally:
                _unlock(fd)
        finally:
            os.close(fd)


def _save(signs_dir, data):
    errs = validate(data)
    if errs:
        raise LexiconError("refused to write an invalid lexicon: " + "; ".join(errs[:5]))
    p = path_for(signs_dir)
    if p.exists():                                       # keep the last good copy
        atomic_write_bytes(Path(signs_dir) / PREV_NAME, p.read_bytes())
    atomic_write_json(p, data)


@contextlib.contextmanager
def transaction(signs_dir, create=False):
    """`with transaction(dir) as lx:` - change `lx`; it is validated and written atomically at the end.
    Nothing is written if the block raises. The data is re-read under the lock, so no update is lost."""
    with _locked(signs_dir):
        data = load(signs_dir)
        if data is None:
            if not create:
                raise LexiconError("there is no lexicon yet: run tools/migrate_lexicon.py first")
            data = empty()
        work = copy.deepcopy(data)
        try:
            yield work
        except NoChange:
            return
        work["revision"] = data["revision"] + 1
        work["updated"] = now()
        _save(signs_dir, work)


# ---------------------------------------------------------------- reading a sign
def sign_status(rec) -> str:
    """One word for a sign: the active version's status, else the most hopeful of the others."""
    if not rec or not rec.get("versions"):
        return "no_recording"
    act = rec.get("active_version")
    for v in rec["versions"]:
        if v["version"] == act:
            return v["status"]
    statuses = {v["status"] for v in rec["versions"]}
    for s in ("pending", "needs_correction", "rejected"):
        if s in statuses:
            return s
    return "no_recording"


def active_file(rec):
    """The file to play for this sign, or None (then the word is spelled)."""
    if not rec:
        return None
    act = rec.get("active_version")
    for v in rec.get("versions", []):
        if v["version"] == act and v["status"] in PLAYABLE:
            return v["file"]
    return None


def version(rec, n):
    v = next((v for v in rec.get("versions", []) if v["version"] == n), None)
    if v is None:
        raise LexiconError(f"version {n} does not exist")
    return v


def summary(data) -> dict:
    out = {s: 0 for s in STATUSES}
    out.update(no_recording=0, signs=0, playable=0, versions=0, pending_versions=0, linguistically_verified=0)
    for rec in (data or {}).get("signs", {}).values():
        out["signs"] += 1
        out["pending_versions"] += sum(v["status"] == "pending" for v in rec.get("versions", []))
        out[sign_status(rec)] = out.get(sign_status(rec), 0) + 1
        out["playable"] += active_file(rec) is not None
        out["versions"] += len(rec.get("versions", []))
        out["linguistically_verified"] += any(v.get("linguistic") == "signer_verified" for v in rec.get("versions", []))
    return out


# ---------------------------------------------------------------- writing
def _next_version(rec) -> int:
    return max([v["version"] for v in rec.get("versions", [])] + [0]) + 1


def _log(rec, action, version=None, before=None, after=None, note="", by="owner"):
    rec.setdefault("review", []).append({k: v for k, v in {
        "at": now(), "action": action, "version": version, "from": before, "to": after,
        "note": note or None, "by": by}.items() if v is not None})


def add_recording(signs_dir, sign_id, clip: dict, provenance: dict, quality: dict = None, created_by: str = "",
                  library_entry: dict = None, note: str = ""):
    """Store a NEW recording of `sign_id` as a pending version. Returns (version dict, created: bool).

    The file is poses/<id>.v<N>.json (never an existing file). If the same motion is already a version of
    this sign (same sha256), nothing is written and that version is returned with created=False.
    `library_entry`, when given and the id is new, is appended to library.json in the same locked step.
    """
    if not SIGN_ID.match(sign_id):
        raise LexiconError(f"invalid sign id {sign_id!r}")
    frames = clip.get("frames")
    if not isinstance(frames, list) or not frames:
        raise LexiconError("the recording is empty")
    signs_dir = Path(signs_dir)
    body = dict(clip, id=sign_id)
    raw = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    sha = hashlib.sha256(raw).hexdigest()
    mh = motion_hash(frames)
    result = {}
    with transaction(signs_dir) as lx:
        rec = lx["signs"].get(sign_id) or {"versions": [], "active_version": None, "review": []}
        same = next((v for v in rec["versions"] if v.get("motion_sha256") == mh), None)
        if same is not None:
            result["v"], result["created"] = copy.deepcopy(same), False
            raise NoChange()
        lx["signs"][sign_id] = rec
        n = _next_version(rec)
        rel = f"poses/{sign_id}.v{n}.json"
        while (signs_dir / rel).exists():          # a file left by an interrupted earlier write: never reuse it
            n += 1
            rel = f"poses/{sign_id}.v{n}.json"
        (signs_dir / "poses").mkdir(parents=True, exist_ok=True)
        atomic_write_bytes(signs_dir / rel, raw, exclusive=True)
        if library_entry is not None:
            _ensure_library_entry(signs_dir, library_entry)
        v = {"version": n, "file": rel, "sha256": sha, "motion_sha256": mh, "frames": len(frames),
             "fps": clip.get("fps"), "status": "pending", "linguistic": "unverified",
             "provenance": provenance or {}, "quality": quality or {}, "added_at": now(), "added_by": created_by}
        rec["versions"].append(v)
        _log(rec, "added", n, None, "pending", note, by=created_by or "system")
        result["v"], result["created"] = copy.deepcopy(v), True
    return result["v"], result["created"]


def motion_hash(frames) -> str:
    return hashlib.sha256(json.dumps(frames, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _ensure_library_entry(signs_dir: Path, entry: dict):
    """Append an entry to library.json if its id is not there (atomic; called under the lexicon lock)."""
    lib = signs_dir / "library.json"
    data = _read_json(lib) if lib.exists() else {"signs": []}
    if any(e.get("id") == entry["id"] for e in data["signs"]):
        return False
    data["signs"].append(entry)
    atomic_write_json(lib, data)
    return True


def review(signs_dir, sign_id, version_no, action, note="", by="owner"):
    """approve / reject / needs_correction one version. Returns the sign record after the change.

    approve  -> that version plays (it becomes the active one).
    reject / needs_correction -> it never plays; if it was playing, the newest other playable version takes
             over, otherwise the word is spelled. The recording file is kept either way.
    """
    if action not in ACTIONS:
        raise LexiconError(f"unknown action {action!r}; use one of {', '.join(ACTIONS)}")
    with transaction(signs_dir) as lx:
        rec = lx["signs"].get(sign_id)
        if rec is None:
            raise LexiconError(f"no sign {sign_id!r} in the lexicon")
        v = version(rec, int(version_no))
        before, after = v["status"], ACTIONS[action]
        v["status"] = after
        v["reviewed_at"], v["reviewed_by"] = now(), by
        _log(rec, action, v["version"], before, after, note, by)
        old = rec.get("active_version")
        if after in PLAYABLE:
            rec["active_version"] = v["version"]
        elif old == v["version"]:
            others = sorted((x for x in rec["versions"] if x["status"] in PLAYABLE), key=lambda x: -x["version"])
            rec["active_version"] = others[0]["version"] if others else None
        if rec.get("active_version") != old:
            _log(rec, "activated" if rec.get("active_version") else "deactivated",
                 rec.get("active_version"), old, rec.get("active_version"), "", by="system")
        return copy.deepcopy(rec)


# ---------------------------------------------------------------- consistency
def check(signs_dir, entry_ids=None, verify_hashes=True) -> list:
    """Every disagreement between the lexicon, the library and the files on disk.

    Each item: {"level": "error"|"warning"|"info", "code", "id", "detail"}. `entry_ids` = the ids the matcher
    knows (library.json + lecture plan); when given, unregistered and unknown ids are reported too.
    """
    signs_dir = Path(signs_dir)
    out = []

    def add(level, code, sid, detail):
        out.append({"level": level, "code": code, "id": sid, "detail": detail})

    try:
        data = load(signs_dir)
    except LexiconError as e:
        add("error", "lexicon_invalid", None, str(e))
        return out
    if data is None:
        add("info", "no_lexicon", None, "no lexicon.json: everything plays as before Phase 1 (run the migration)")
        return out
    referenced = set()
    for sid, rec in data["signs"].items():
        for v in rec["versions"]:
            referenced.add(v["file"])
            p = signs_dir / v["file"]
            if not p.exists():
                add("error", "missing_file", sid, f"v{v['version']} {v['file']} does not exist")
            elif verify_hashes and v.get("sha256") and sha256_file(p) != v["sha256"]:
                add("error", "changed_file", sid, f"v{v['version']} {v['file']} was changed after it was registered")
        if entry_ids is not None and sid not in entry_ids:
            add("warning", "unknown_id", sid, "in the lexicon but in neither library.json nor the lecture plan")
    referenced |= set(data["orphans"])
    for p in sorted((signs_dir / "poses").glob("*.json")) if (signs_dir / "poses").is_dir() else []:
        rel = f"poses/{p.name}"
        if rel in referenced or p.name.startswith("letter-"):
            continue
        stem = p.name[:-5]
        level = "warning"
        if entry_ids is not None and stem in entry_ids:
            add(level, "unregistered_recording", stem, f"{rel} belongs to a sign but is not in the lexicon, so it does not play")
        else:
            add(level, "stray_file", None, f"{rel} is not referenced by any sign")
    temps = list(signs_dir.glob(".*.part")) + (list((signs_dir / "poses").glob(".*.part")) if (signs_dir / "poses").is_dir() else [])
    if temps:
        add("info", "temp_files", None, f"{len(temps)} unfinished temporary file(s) from interrupted writes; "
                                         "harmless, never read - safe to delete")
    if entry_ids is not None:
        for sid in sorted(set(entry_ids) - set(data["signs"])):
            add("info", "no_record", sid, "sign has no lexicon record (no recording registered)")
    return out
