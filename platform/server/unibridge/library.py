"""StudentBridge content library: one place for courses and material, whatever way they arrived.

Every way in (demo data, manual upload, the eClass browser connector, a future LTI launch or official API) ends up
here as the same two things: a Course and its Resources. The rest of the platform (ClearNotes, SignBridge,
FacePilot) only ever talks to this library, never to eClass or any other source directly.

    CourseMapper      -> map_course(): (source, institution, external id) -> one internal course, no duplicates
    ResourceImporter  -> import_file(): checks, de-duplicates by content hash, keeps versions, records provenance
    status_of()       -> tells the connector what is new / changed / already here, BEFORE anything is downloaded

Storage is local: SQLite + files under server/data/library. Nothing leaves this computer.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

SOURCES = {
    "demo": "Δοκιμαστικό περιεχόμενο",
    "upload": "Ανέβασμα από εμένα",
    "eclass_browser": "eClass",
    "delos_browser": "Delos",
    "lti": "Σύνδεση LTI",
}

# What may be imported, and how each type must start (magic bytes), so a renamed .exe is never stored as a .pdf.
ALLOWED = {
    ".pdf": [b"%PDF"],
    ".pptx": [b"PK\x03\x04"], ".docx": [b"PK\x03\x04"],
    ".txt": None, ".md": None, ".vtt": None, ".srt": None,
}
MAX_BYTES = 40 * 1024 * 1024
_SAFE = re.compile(r"[^\w.\- ()Ͱ-Ͽἀ-῿]+")


class ImportRefused(ValueError):
    """The file was not stored; the message is shown to the student as is."""


def safe_name(name: str) -> str:
    name = Path(str(name).replace("\\", "/")).name.strip() or "file"
    stem, suf = Path(name).stem, Path(name).suffix.lower()
    return (_SAFE.sub("_", stem)[:120] or "file") + suf


def check_file(name: str, data: bytes) -> str:
    suf = Path(name).suffix.lower()
    if suf not in ALLOWED:
        raise ImportRefused(f"Ο τύπος {suf or '(χωρίς κατάληξη)'} δεν υποστηρίζεται ακόμα.")
    if not data:
        raise ImportRefused("Το αρχείο είναι άδειο.")
    if len(data) > MAX_BYTES:
        raise ImportRefused(f"Το αρχείο ξεπερνά τα {MAX_BYTES // 2**20} MB.")
    magic = ALLOWED[suf]
    if magic and not any(data.startswith(m) for m in magic):
        raise ImportRefused("Το περιεχόμενο δεν ταιριάζει με τον τύπο του αρχείου.")
    if magic is None:
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            try:
                data.decode("cp1253")
            except UnicodeDecodeError:
                raise ImportRefused("Το αρχείο κειμένου δεν διαβάζεται.") from None
    return suf


@dataclass
class Course:
    id: str
    source: str
    institution: str
    external_id: str
    title: str
    url: str
    updated: float
    resources: int = 0


SCHEMA = """
create table if not exists courses(
  id text primary key, source text not null, institution text not null, external_id text not null,
  title text not null, url text default '', created real, updated real,
  unique(source, institution, external_id));
create table if not exists resources(
  id text primary key, course_id text not null references courses(id) on delete cascade,
  source text not null, section text default '', title text not null, filename text not null,
  source_url text default '', kind text default 'file', remote_date text default '', remote_size text default '',
  sha256 text default '', size integer default 0, path text default '', note text default '',
  created real, updated real, versions integer default 1);
create unique index if not exists res_src on resources(course_id, source_url) where source_url <> '';
create table if not exists tokens(hash text primary key, label text, created real, last_used real);
create table if not exists pair_codes(code text primary key, expires real);
create table if not exists course_meta(
  source text not null, institution text not null, external_id text not null,
  instructors text default '[]', links text default '[]', uniflix text default '', updated real,
  primary key(source, institution, external_id));
"""


class Library:
    def __init__(self, root: Path):
        self.root = Path(root)
        self.files = self.root / "library"
        self.files.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.db = sqlite3.connect(self.root / "library.sqlite", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("pragma foreign_keys=on")
        self.db.executescript(SCHEMA)

    # ---- CourseMapper ------------------------------------------------------------------------------------------
    def map_course(self, source: str, institution: str, external_id: str, title: str, url: str = "") -> str:
        if source not in SOURCES:
            raise ValueError(source)
        now = time.time()
        with self._lock, self.db:
            row = self.db.execute("select id from courses where source=? and institution=? and external_id=?",
                                  (source, institution, external_id)).fetchone()
            if row:
                self.db.execute("update courses set title=?, url=coalesce(nullif(?,''),url), updated=? where id=?",
                                (title or external_id, url, now, row["id"]))
                return row["id"]
            cid = uuid.uuid4().hex[:12]
            self.db.execute("insert into courses values(?,?,?,?,?,?,?,?)",
                            (cid, source, institution, external_id, title or external_id, url, now, now))
            return cid

    # ---- course facts the connector saw on the course home page (lecturers, video links) -------------------------
    def set_course_meta(self, source: str, institution: str, external_id: str, *, instructors=None, links=None) -> None:
        """Lecturer names and Uniflix links seen on the eClass course page. Public course facts, no student data."""
        clean = lambda xs, n, ln: [str(x).strip()[:ln] for x in (xs or []) if str(x).strip()][:n]  # noqa: E731
        with self._lock, self.db:
            self.db.execute("""insert into course_meta(source, institution, external_id, instructors, links, updated)
                               values(?,?,?,?,?,?) on conflict(source, institution, external_id) do update set
                               instructors=excluded.instructors, links=excluded.links, updated=excluded.updated""",
                            (source, institution, external_id, json.dumps(clean(instructors, 12, 120), ensure_ascii=False),
                             json.dumps(clean(links, 20, 500)), time.time()))

    def set_uniflix(self, course_id: str, link: dict | None) -> None:
        """The Uniflix course this library course is linked to (or None to unlink)."""
        c = self.db.execute("select source, institution, external_id from courses where id=?", (course_id,)).fetchone()
        if not c:
            raise KeyError(course_id)
        with self._lock, self.db:
            self.db.execute("""insert into course_meta(source, institution, external_id, uniflix, updated)
                               values(?,?,?,?,?) on conflict(source, institution, external_id) do update set
                               uniflix=excluded.uniflix, updated=excluded.updated""",
                            (c["source"], c["institution"], c["external_id"],
                             json.dumps(link, ensure_ascii=False) if link else "", time.time()))

    def course_meta(self, course_id: str) -> dict:
        row = self.db.execute("""select m.* from courses c join course_meta m on m.source=c.source and
                                 m.institution=c.institution and m.external_id=c.external_id where c.id=?""",
                              (course_id,)).fetchone()
        if not row:
            return {"instructors": [], "links": [], "uniflix": None}
        return {"instructors": json.loads(row["instructors"] or "[]"), "links": json.loads(row["links"] or "[]"),
                "uniflix": json.loads(row["uniflix"]) if row["uniflix"] else None}

    def courses(self) -> list[dict]:
        rows = self.db.execute("""select c.*, count(r.id) as n from courses c left join resources r on r.course_id=c.id
                                  group by c.id order by c.source='demo', c.title""").fetchall()
        return [{"id": r["id"], "source": r["source"], "source_label": SOURCES[r["source"]],
                 "institution": r["institution"], "external_id": r["external_id"], "title": r["title"],
                 "url": r["url"], "updated": r["updated"], "resources": r["n"]} for r in rows]

    def course(self, cid: str) -> dict | None:
        c = next((c for c in self.courses() if c["id"] == cid), None)
        if c:
            c["items"] = [self._res(r) for r in self.db.execute(
                "select * from resources where course_id=? order by section, title", (cid,))]
        return c

    def delete_course(self, cid: str) -> bool:
        with self._lock, self.db:
            paths = [r["path"] for r in self.db.execute("select path from resources where course_id=?", (cid,))]
            n = self.db.execute("delete from courses where id=?", (cid,)).rowcount
        for p in paths:
            self._drop_file(p)
        return bool(n)

    # ---- ResourceImporter --------------------------------------------------------------------------------------
    def import_file(self, course_id: str, source: str, filename: str, data: bytes, *, title: str = "",
                    section: str = "", source_url: str = "", remote_date: str = "", remote_size: str = "") -> dict:
        name = safe_name(filename)
        suf = check_file(name, data)
        digest = hashlib.sha256(data).hexdigest()
        rel = f"{course_id}/{digest}{suf}"
        target = self.files / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            tmp = target.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(target)
        now = time.time()
        with self._lock, self.db:
            if not self.db.execute("select 1 from courses where id=?", (course_id,)).fetchone():
                raise ImportRefused("Άγνωστο μάθημα.")
            row = None
            if source_url:
                row = self.db.execute("select * from resources where course_id=? and source_url=?",
                                      (course_id, source_url)).fetchone()
            if row is None:
                row = self.db.execute("select * from resources where course_id=? and sha256=? and source_url=''",
                                      (course_id, digest)).fetchone() if not source_url else None
            if row is None:
                rid = uuid.uuid4().hex[:12]
                self.db.execute("""insert into resources(id,course_id,source,section,title,filename,source_url,kind,
                                   remote_date,remote_size,sha256,size,path,created,updated,versions)
                                   values(?,?,?,?,?,?,?,'file',?,?,?,?,?,?,?,1)""",
                                (rid, course_id, source, section, title or name, name, source_url, remote_date,
                                 remote_size, digest, len(data), rel, now, now))
                outcome = "new"
            else:
                rid = row["id"]
                if row["sha256"] == digest:
                    self.db.execute("update resources set remote_date=?, remote_size=?, section=?, updated=? "
                                    "where id=?", (remote_date, remote_size, section, now, rid))
                    outcome = "same"
                else:
                    old = row["path"]
                    self.db.execute("""update resources set title=?, filename=?, section=?, remote_date=?,
                                       remote_size=?, sha256=?, size=?, path=?, kind='file', note='', updated=?,
                                       versions=versions+1 where id=?""",
                                    (title or name, name, section, remote_date, remote_size, digest, len(data), rel,
                                     now, rid))
                    outcome = "updated"
                    if old and old != rel:
                        self._drop_file_if_unused(old)
        return {"id": rid, "outcome": outcome, "sha256": digest}

    def add_link(self, course_id: str, source: str, title: str, url: str, *, section: str = "", kind: str = "link",
                 note: str = "") -> dict:
        """A resource we only point to (restricted by the lecturer, a video stream, an external site)."""
        now = time.time()
        with self._lock, self.db:
            row = self.db.execute("select id from resources where course_id=? and source_url=?",
                                  (course_id, url)).fetchone()
            if row:
                self.db.execute("update resources set title=?, section=?, kind=?, note=?, updated=? where id=?",
                                (title, section, kind, note, now, row["id"]))
                return {"id": row["id"], "outcome": "same"}
            rid = uuid.uuid4().hex[:12]
            self.db.execute("""insert into resources(id,course_id,source,section,title,filename,source_url,kind,note,
                               created,updated) values(?,?,?,?,?,?,?,?,?,?,?)""",
                            (rid, course_id, source, section, title, title, url, kind, note, now, now))
            return {"id": rid, "outcome": "new"}

    def status_of(self, course_id: str | None, items: list[dict]) -> list[str]:
        """For each listed item {url, date, size}: 'new', 'changed' or 'same', without downloading anything."""
        out = []
        for it in items:
            row = None
            if course_id:
                row = self.db.execute("select remote_date, remote_size, kind from resources where course_id=? "
                                      "and source_url=?", (course_id, it.get("url", ""))).fetchone()
            if row is None:
                out.append("new")
            elif row["kind"] != "file":
                out.append("same")            # a link we already keep
            elif (it.get("date") or "") != (row["remote_date"] or "") or \
                    (it.get("size") or "") != (row["remote_size"] or ""):
                out.append("changed")
            else:
                out.append("same")
        return out

    def find_course(self, source: str, institution: str, external_id: str) -> str | None:
        row = self.db.execute("select id from courses where source=? and institution=? and external_id=?",
                              (source, institution, external_id)).fetchone()
        return row["id"] if row else None

    def resource(self, rid: str) -> dict | None:
        row = self.db.execute("select * from resources where id=?", (rid,)).fetchone()
        return self._res(row) if row else None

    def resource_bytes(self, rid: str) -> tuple[bytes, str] | None:
        row = self.db.execute("select path, filename from resources where id=? and kind='file'", (rid,)).fetchone()
        if not row or not row["path"]:
            return None
        p = (self.files / row["path"]).resolve()
        if self.files.resolve() not in p.parents or not p.exists():
            return None
        return p.read_bytes(), row["filename"]

    def delete_resource(self, rid: str) -> bool:
        with self._lock, self.db:
            row = self.db.execute("select path from resources where id=?", (rid,)).fetchone()
            n = self.db.execute("delete from resources where id=?", (rid,)).rowcount
        if row and row["path"]:
            self._drop_file_if_unused(row["path"])
        return bool(n)

    def delete_source(self, source: str) -> int:
        ids = [r["id"] for r in self.db.execute("select id from courses where source=?", (source,))]
        for cid in ids:
            self.delete_course(cid)
        return len(ids)

    # ---- connector pairing: the extension proves it was paired by the student on this computer -----------------
    def new_pair_code(self) -> str:
        import secrets
        code = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8))
        with self._lock, self.db:
            self.db.execute("delete from pair_codes where expires < ?", (time.time(),))
            self.db.execute("insert into pair_codes values(?,?)", (code, time.time() + 600))
        return code

    def redeem_pair_code(self, code: str, label: str) -> str | None:
        import secrets
        code = re.sub(r"[^A-Z0-9]", "", (code or "").upper())
        with self._lock, self.db:
            row = self.db.execute("select expires from pair_codes where code=?", (code,)).fetchone()
            if not row or row["expires"] < time.time():
                return None
            self.db.execute("delete from pair_codes where code=?", (code,))
            token = secrets.token_urlsafe(32)
            self.db.execute("insert into tokens values(?,?,?,?)",
                            (hashlib.sha256(token.encode()).hexdigest(), label[:80], time.time(), time.time()))
            return token

    def check_token(self, token: str) -> bool:
        if not token:
            return False
        h = hashlib.sha256(token.encode()).hexdigest()
        with self._lock, self.db:
            return self.db.execute("update tokens set last_used=? where hash=?", (time.time(), h)).rowcount == 1

    def revoke_tokens(self) -> int:
        with self._lock, self.db:
            return self.db.execute("delete from tokens").rowcount

    def tokens(self) -> list[dict]:
        return [dict(r) | {"hash": None} for r in self.db.execute("select label, created, last_used from tokens")]

    # ---- helpers -----------------------------------------------------------------------------------------------
    def _res(self, r: sqlite3.Row) -> dict:
        d = dict(r)
        d.pop("path", None)
        d["source_label"] = SOURCES.get(d["source"], d["source"])
        return d

    def _drop_file(self, rel: str) -> None:
        try:
            (self.files / rel).unlink()
        except OSError:
            pass

    def _drop_file_if_unused(self, rel: str) -> None:
        if not self.db.execute("select 1 from resources where path=?", (rel,)).fetchone():
            self._drop_file(rel)
