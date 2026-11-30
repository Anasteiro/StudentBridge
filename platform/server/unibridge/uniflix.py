"""Uniflix (uniflix.uoa.gr): the University of Athens' recorded lectures, matched to the student's eClass courses.

What this module does, and what it never does (SPEC §10):
- It reads only PUBLIC Uniflix pages: the course catalogue, a course's lecture list and a lecture's player page.
  No login, no cookies, no eClass data is sent; the only thing that leaves this computer is the page address.
- It can be switched off (shared profile: connections.uniflix). Switched off, nothing is requested.
- Pages are cached on this computer (catalogue 24 h, lecture lists 1 h) and requests are spaced, so a student's
  computer makes a handful of small requests a day.
- Uniflix metadata is for personal, non-commercial use (its terms): it is shown to this student only.

Matching an eClass course to a Uniflix course (best evidence first):
1. a Uniflix link the lecturer put inside the eClass course (the connector reads it in the student's own tab);
2. same title (course codes, years, accents, Ι/ΙΙ handled) AND at least one eClass lecturer teaching the Uniflix
   lectures (surnames compared in any order, short and full first names: Θανάσης = Αθανάσιος);
3. same title without lecturer evidence: shown as a suggestion the student confirms with one click.
A course whose title matches but whose lecturers are all different is never linked automatically: the same title
exists in several departments (e.g. Γραμμική Άλγεβρα in Informatics and in Mathematics).
"""
from __future__ import annotations

import hashlib
import html as htmllib
import json
import re
import threading
import time
import unicodedata
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable

from .lessons import stem

BASE = "https://uniflix.uoa.gr"
UA = "StudentBridge/1.0 (local accessibility tool; one student; https://github.com/Anasteiro/StudentBridge)"
ID = r"[0-9a-f]{24}"
ALLOWED = [re.compile(p) for p in (
    r"^/vod/courses$", r"^/vod/departments$", rf"^/vod/search\?(c|d)={ID}(&skip=\d{{1,4}})?$", rf"^/vod/player\?id={ID}$")]
TTL = {"courses": 24 * 3600, "departments": 24 * 3600, "search": 3600, "player": 20 * 60}   # player pages carry a signed video address valid ~1.5 h
MAX_BYTES = 6 * 1024 * 1024
MIN_GAP = 1.0          # seconds between two requests
MAX_PAGES = 8          # 8 x 50 = 400 lectures per course at most


class UniflixOff(Exception):
    """The student switched the Uniflix connection off."""


class UniflixError(Exception):
    pass


# ================================================================================================ fetching

class Fetcher:
    """GET of a few public Uniflix pages, cached on disk. `opener(url) -> bytes` is injectable for tests."""

    def __init__(self, cache_dir: Path, enabled: Callable[[], bool], opener: Callable[[str], bytes] | None = None,
                 clock: Callable[[], float] = time.time):
        self.dir = Path(cache_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.enabled, self.clock = enabled, clock
        self.opener = opener or self._urlopen
        self._lock = threading.Lock()
        self._last = 0.0

    @staticmethod
    def _urlopen(url: str) -> bytes:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html",
                                                   "Accept-Language": "el,en;q=0.5"})
        opener = urllib.request.build_opener(urllib.request.HTTPRedirectHandler())  # no cookie handler: no cookies
        with opener.open(req, timeout=20) as r:
            final = urllib.parse.urlsplit(r.geturl())
            if final.scheme != "https" or final.hostname != "uniflix.uoa.gr":
                raise UniflixError("Το Uniflix ανακατεύθυνε εκτός uniflix.uoa.gr.")
            data = r.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise UniflixError("Πολύ μεγάλη σελίδα.")
        return data

    def get(self, path: str, *, fresh: bool = False) -> str:
        if not any(p.match(path) for p in ALLOWED):
            raise ValueError(f"not a public Uniflix page this tool reads: {path}")
        kind = re.match(r"^/vod/(\w+)", path).group(1)
        f = self.dir / (hashlib.sha256(path.encode()).hexdigest()[:24] + ".html")
        if not fresh and f.exists() and self.clock() - f.stat().st_mtime < TTL[kind]:
            return f.read_text(encoding="utf-8")
        if not self.enabled():
            if f.exists():                      # switched off: old copies may still be shown, nothing is requested
                return f.read_text(encoding="utf-8")
            raise UniflixOff("Η σύνδεση με το Uniflix είναι κλειστή στις Ρυθμίσεις.")
        with self._lock:
            wait = MIN_GAP - (self.clock() - self._last)
            if wait > 0:
                time.sleep(wait)
            try:
                data = self.opener(BASE + path)
            except (UniflixError, ValueError):
                raise
            except Exception as e:  # network down, timeout, HTTP error: say so plainly
                if f.exists():
                    return f.read_text(encoding="utf-8")
                raise UniflixError("Το Uniflix δεν απάντησε. Έλεγξε τη σύνδεση στο internet.") from e
            finally:
                self._last = self.clock()
        text = data.decode("utf-8", errors="replace")
        tmp = f.with_suffix(".part")
        tmp.write_text(text, encoding="utf-8")
        tmp.replace(f)
        return text


# ================================================================================================ parsing

class _Blocks(HTMLParser):
    """Collects every <a href> with its text pieces (one piece per text node), plus media URLs.

    Each piece also gets the *labels* of the elements around it (class names and title attributes), so the real
    Uniflix markup, where every value sits in its own <span> (`span.supervisor-name`, `span[title=Διάρκεια]`), can
    be read by meaning instead of by position. `links[i]` and `marks[i]` describe the same link."""
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, list[str]]] = []
        self.marks: list[list[tuple[str, frozenset]]] = []
        self.media: list[str] = []
        self.inputs: dict[str, str] = {}
        self.tracks: list[tuple[str, str]] = []
        self.text: list[str] = []
        self._stack: list[tuple[str, list[str], list]] = []
        self._open: list[tuple[str, frozenset]] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self._stack.append((a["href"], [], []))
        if tag in ("video", "source") and a.get("src"):
            self.media.append(a["src"])
        if tag == "track" and a.get("src"):
            self.tracks.append((a["src"], a.get("srclang") or a.get("label") or ""))
        if tag == "input" and a.get("id") and a.get("value"):
            self.inputs[a["id"]] = a["value"]
        if tag not in self.VOID:
            labels = set((a.get("class") or "").split())
            if a.get("title"):
                labels.add(a["title"].strip())
            self._open.append((tag, frozenset(labels)))

    def handle_endtag(self, tag):
        if tag == "a" and self._stack:
            href, parts, marks = self._stack.pop()
            self.links.append((href, parts))
            self.marks.append(marks)
        for i in range(len(self._open) - 1, -1, -1):      # close up to the matching tag (forgiving HTML)
            if self._open[i][0] == tag:
                del self._open[i:]
                break

    def handle_data(self, data):
        t = re.sub(r"\s+", " ", data).strip()
        if not t:
            return
        self.text.append(t)
        labels = frozenset().union(*(lb for _, lb in self._open)) if self._open else frozenset()
        for _, parts, marks in self._stack:
            parts.append(t)
            marks.append((t, labels))


def _blocks(html: str) -> _Blocks:
    p = _Blocks()
    p.feed(html)
    p.close()
    while p._stack:                 # unclosed <a> at the end of a page
        href, parts, marks = p._stack.pop()
        p.links.append((href, parts))
        p.marks.append(marks)
    return p


def parse_catalogue(html: str) -> list[dict]:
    """/vod/courses -> [{id, title}] (titles repeat across departments; ids don't)."""
    out, seen = [], set()
    for href, parts in _blocks(html).links:
        m = re.search(rf"search\?c=({ID})(?:&|$)", href)
        title = htmllib.unescape(" ".join(parts)).strip()
        if m and title and m.group(1) not in seen:
            seen.add(m.group(1))
            out.append({"id": m.group(1), "title": title})
    return out


def parse_departments(html: str) -> list[dict]:
    out, seen = [], set()
    for href, parts in _blocks(html).links:
        m = re.search(rf"search\?d=({ID})(?:&|$)", href)
        title = " ".join(parts).strip()
        if m and title and m.group(1) not in seen:
            seen.add(m.group(1))
            out.append({"id": m.group(1), "title": title})
    return out


MONTHS = {"ιαν": 1, "φεβ": 2, "μαρ": 3, "απρ": 4, "μαϊ": 5, "μαι": 5, "μαΐ": 5, "ιουν": 6, "ιουλ": 7, "αυγ": 8,
          "σεπ": 9, "οκτ": 10, "νοε": 11, "δεκ": 12, "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
          "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
_DATE = re.compile(r"(\d{1,2})\s+([^\W\d_]{3,5})\.?\s+(\d{4})")
_DUR = re.compile(r"^(\d{1,2}):(\d{2}):(\d{2})(?:\.\d+)?$")
_NUM_TITLE = re.compile(r"^\d+\.\s*(.+)$")
_PART = re.compile(r"(?:Μέρος|Part)\s*(\d+)", re.I)


def _date(s: str) -> str:
    m = _DATE.search(s)
    if not m:
        return ""
    mon = MONTHS.get(m.group(2).lower()[:4]) or MONTHS.get(m.group(2).lower()[:3])
    return f"{int(m.group(3)):04d}-{mon:02d}-{int(m.group(1)):02d}" if mon else ""


_SEP = {"-", "–", "—", "|", "·"}
_WEEKDAY = re.compile(r"^(Δευ|Τρί|Τρι|Τετ|Πέμ|Πεμ|Παρ|Σάβ|Σαβ|Κυρ|Mon|Tue|Wed|Thu|Fri|Sat|Sun)\.?$", re.I)
_LABELS = {"Αίθουσα", "Διάρκεια", "Εμφανίσεις"}


def parse_lectures(html: str) -> tuple[list[dict], int]:
    """/vod/search?c=… -> ([{id, date, title, part, lecturers, course, department, room, seconds}], total).

    Reads both the live markup (one value per <span>, lecturer in `span.supervisor-name`, room and duration in
    `span[title=Αίθουσα|Διάρκεια]`) and the older flat markup ("1. Title", "Name - Course - Department")."""
    p = _blocks(html)
    out, seen = [], set()
    for (href, parts), marks in zip(p.links, p.marks):
        m = re.search(rf"player\?id=({ID})", href)
        if not m or m.group(1) in seen or not parts:
            continue
        seen.add(m.group(1))
        lec = {"id": m.group(1), "date": "", "title": "", "part": 0, "lecturers": [], "course": "",
               "department": "", "room": "", "seconds": 0}
        joined = " ".join(parts)
        lec["date"] = _date(joined)
        pm = _PART.search(joined)
        lec["part"] = int(pm.group(1)) if pm else 0
        # live markup: labelled spans
        sup = [i for i, (_, lb) in enumerate(marks) if "supervisor-name" in lb]
        for i in sup:
            lec["lecturers"] += [n for n in split_names(marks[i][0]) if n not in lec["lecturers"]]
        if sup:
            tail = []
            for t, lb in marks[sup[-1] + 1:]:
                if lb & _LABELS or "supervisor-name" in lb:
                    break
                if t not in _SEP:
                    tail.append(t)
            if tail:
                lec["course"] = tail[0] if len(tail) == 1 else " - ".join(tail[:-1])
                lec["department"] = tail[-1] if len(tail) > 1 else ""
        for t, lb in marks:
            if "Αίθουσα" in lb and not lec["room"] and t not in _SEP:
                lec["room"] = t
        for i, t in enumerate(parts):
            if re.fullmatch(r"\d{1,3}\.", t) and i + 1 < len(parts) and not lec["title"]:
                lec["title"] = parts[i + 1].strip()          # "4." and the title in separate spans
        # older flat markup (and anything the labels missed)
        for t in parts:
            d = _DUR.match(t)
            if d:
                lec["seconds"] = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + int(d.group(3))
            elif not lec["title"] and _NUM_TITLE.match(t):
                lec["title"] = _NUM_TITLE.match(t).group(1).strip()
            elif " - " in t and len(t.split(" - ")) >= 3 and not lec["lecturers"]:
                bits = [b.strip() for b in t.split(" - ")]
                lec["lecturers"] = split_names(bits[0])
                lec["department"] = bits[-1]
                lec["course"] = " - ".join(bits[1:-1])
            elif re.search(r"Αμφιθέατρο|Αίθουσα|Αμφ\.|Room|Εργαστήριο", t) and not lec["room"]:
                lec["room"] = t
        if not lec["title"]:
            lec["title"] = lec["course"] or next((t for t in parts if not _WEEKDAY.match(t) and not t.isdigit()
                                                  and not _DATE.search(t)), "")
        out.append(lec)
    tm = re.search(r"από\s+(\d[\d.]*)", " ".join(p.text[:400]))
    total = int(tm.group(1).replace(".", "")) if tm else len(out)
    return out, total


INTRO = re.compile(r"/dcn/support/|[Ii]ntro_?[Vv]ideo")


def parse_player(html: str, page_url: str) -> dict:
    """/vod/player?id=… -> {media: [urls], captions: [{url, lang}], licence, expires}.

    The live page names the lecture's file in `<input id="video_url">` (a signed address that works for about an
    hour and a half: `ts` + `e` seconds) and the university's short intro clip in `intro_url`. The lecture comes
    first; the intro clip is never offered as the lecture."""
    p = _blocks(html)
    media = []
    if p.inputs.get("video_url"):
        media.append(urllib.parse.urljoin(page_url, htmllib.unescape(p.inputs["video_url"])))
    media += [urllib.parse.urljoin(page_url, m) for m in p.media]
    # players often set the source from a script: any .mp4 / .m3u8 address in the page counts
    found = list(re.findall(r"""https?://[^\s"'<>\\]+?\.(?:mp4|m3u8|webm)(?:\?[^\s"'<>\\]*)?""", html))
    for u in re.findall(r"""["']((?:/|\.\./)[^\s"'<>\\]+?\.(?:mp4|m3u8|webm)(?:\?[^\s"'<>\\]*)?)["']""", html):
        found.append(urllib.parse.urljoin(page_url, u))
    found.sort(key=lambda u: (".m3u8" in u, u))          # a plain file first: it plays everywhere
    media += found
    media = [m for m in dict.fromkeys(htmllib.unescape(x) for x in media)
             if m.startswith("https://") and not INTRO.search(m)]
    caps = [{"url": urllib.parse.urljoin(page_url, u), "lang": lang} for u, lang in p.tracks]
    lic = next((h for h, _ in p.links if "creativecommons.org/licenses" in h), "")
    expires = 0
    if media:
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(media[0]).query)
        try:
            expires = int(q["ts"][0]) + int(q["e"][0])
        except (KeyError, ValueError, IndexError):
            expires = 0
    return {"media": media[:5], "captions": caps[:5], "licence": lic, "expires": expires}


# ================================================================================================ matching

def fold(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("ς", "σ")


_GR2LAT = str.maketrans({"α": "a", "β": "v", "γ": "g", "δ": "d", "ε": "e", "ζ": "z", "η": "i", "θ": "th", "ι": "i",
                         "κ": "k", "λ": "l", "μ": "m", "ν": "n", "ξ": "x", "ο": "o", "π": "p", "ρ": "r", "σ": "s",
                         "τ": "t", "υ": "y", "φ": "f", "χ": "ch", "ψ": "ps", "ω": "o"})


def latin(s: str) -> str:
    """One spelling for Greek and Latin-script names: Αυγερινός, Avgerinos, Augerinos -> avgerinos."""
    t = fold(s).translate(_GR2LAT)
    t = re.sub(r"ou", "u", t)
    t = t.replace("au", "av").replace("eu", "ev").replace("h", "")
    t = t.replace("y", "i").replace("ks", "x")
    return re.sub(r"[^a-z]", "", t)


ROMAN = {"i": "1", "ii": "2", "iii": "3", "iv": "4", "v": "5", "vi": "6", "ι": "1", "ιι": "2", "ιιι": "3", "ιν": "4",
         "α": "1", "β": "2", "γ": "3", "δ": "4", "1": "1", "2": "2", "3": "3", "4": "4", "5": "5", "6": "6"}
_TSTOP = set("και στη στην στο στον στα στις στους με για του της των τη την το τα η ο οι απο σε ενα μια of and the in "
             "to for an a".split())


def title_tokens(t: str) -> tuple[list[str], set[str]]:
    """(words, numbers): 'K04 Εισαγωγή στον Προγραμματισμό (2026)' -> (['εισαγωγ','προγραμματισμ'], set())."""
    t = re.sub(r"\((?:\d{4}(?:\s*[-–/]\s*\d{2,4})?|[^)]*εξάμηνο[^)]*)\)", " ", t or "", flags=re.I)  # (2026), (2025-26)
    t = re.sub(r"^\s*[A-Za-zΑ-Ωα-ω]{1,4}[\-\s]?\d{1,4}[A-Za-zΑ-Ωα-ω]?\s*[:.\-–]?\s+", "", t)       # K04, ΥΣ13, CS-101
    t = re.sub(r"[`΄'’]", "", t)          # Α' / Γ΄ : a numbering mark, not a word
    words, nums = [], set()
    for w in re.findall(r"[^\W_]+", t):
        f = fold(w)
        if f in ROMAN and (w.isupper() or w.isdigit() or len(w) == 1):
            nums.add(ROMAN[f])
        elif f not in _TSTOP and len(f) >= 2:
            words.append(stem(f) if len(f) >= 4 else f)                   # Προγραμματισμός/-ού/-ό: one word
    return words, nums


def title_score(a: str, b: str) -> float:
    wa, na = title_tokens(a)
    wb, nb = title_tokens(b)
    if not wa or not wb:
        return 0.0
    sa, sb = set(wa), set(wb)
    score = len(sa & sb) / len(sa | sb)
    if na != nb:                 # Ανάλυση Ι is not Ανάλυση ΙΙ
        score *= 0.3
    return round(score, 3)


# Short and full Greek first names, as eClass and Uniflix may write them differently.
NICK = {"θανασησ": "αθανασιοσ", "νασοσ": "αθανασιοσ", "βασιλησ": "βασιλειοσ", "βασοσ": "βασιλειοσ", "γιαννησ": "ιωαννησ",
        "γιωργοσ": "γεωργιοσ", "κωστασ": "κωνσταντινοσ", "ντινοσ": "κωνσταντινοσ", "νικοσ": "νικολαοσ",
        "μιχαλησ": "μιχαηλ", "δημητρησ": "δημητριοσ", "μιμησ": "δημητριοσ", "τακησ": "παναγιωτησ",
        "παναγιωτησ": "παναγιωτησ", "σταθησ": "ευσταθιοσ", "στελιοσ": "στυλιανοσ", "λευτερησ": "ελευθεριοσ",
        "μανωλησ": "εμμανουηλ", "μανοσ": "εμμανουηλ", "αλεκοσ": "αλεξανδροσ", "αλεξησ": "αλεξιοσ", "σπυροσ": "σπυριδων",
        "χαρησ": "χαραλαμποσ", "μπαμπησ": "χαραλαμποσ", "τασοσ": "αναστασιοσ", "σωτηρησ": "σωτηριοσ",
        "ηλιασ": "ηλιασ", "αντωνησ": "αντωνιοσ", "θοδωρησ": "θεοδωροσ", "θεοδωρησ": "θεοδωροσ", "πετροσ": "πετροσ",
        "κατερινα": "αικατερινη", "ρενα": "ειρηνη", "ελενα": "ελενη", "ντινα": "κωνσταντινα", "βιβη": "παρασκευη",
        "ποπη": "καλλιοπη", "τζενη": "ευγενια", "φωφω": "θεοφανω", "κικη": "κυριακη", "λενα": "ελενη"}
TITLES = re.compile(r"\b(καθ|καθηγ\w*|αναπλ\w*|επικ\w*|λεκτορ\w*|δρ|dr|prof\w*|assistant|associate|professor|lecturer|"
                    r"ε\.?δ\.?ι\.?π\.?|ε\.?τ\.?ε\.?π\.?)\b\.?", re.I)


def split_names(s: str) -> list[str]:
    s = re.sub(r"·.*$", "", s or "")                     # "Αυγερινός Θανάσης · Assistant Professor"
    return [n.strip() for n in re.split(r"\s*[,;/&]\s*|\s+και\s+|\s+and\s+", s) if len(n.strip()) > 2][:8]


def _person(name: str) -> list[str]:
    words = [fold(w) for w in re.findall(r"[^\W\d_]+", TITLES.sub(" ", name or "")) if len(w) >= 2]
    return [NICK.get(w, w) for w in words]


def same_person(a: str, b: str) -> float:
    """1.0 same full name (any order, any script, short or full first name), 0.7 same surname only, 0 otherwise."""
    pa, pb = _person(a), _person(b)
    if not pa or not pb:
        return 0.0
    la, lb = [latin(x) for x in pa], [latin(x) for x in pb]
    shared = [x for x in la if len(x) >= 4 and x in lb]
    if not shared:
        return 0.0
    rest_a = [x for x in la if x not in shared]
    rest_b = [x for x in lb if x not in shared]
    if not rest_a and not rest_b and len(shared) >= 2:
        return 1.0                        # every name matched, in whatever order
    if not rest_a or not rest_b:          # one side gave only a surname
        return 0.7
    first = any(x == y or (len(x) >= 3 and len(y) >= 3 and (x.startswith(y[:3]) or y.startswith(x[:3])))
                for x in rest_a for y in rest_b)
    return 1.0 if first else 0.0         # same surname, different first name: a different person


def lecturer_overlap(eclass_names: list[str], uniflix_names: list[str]) -> list[dict]:
    """Which eClass lecturers appear on Uniflix, with how sure we are."""
    out = []
    for e in eclass_names:
        best = max(((same_person(e, u), u) for u in uniflix_names), default=(0.0, ""))
        if best[0] >= 0.7:
            out.append({"eclass": e, "uniflix": best[1], "score": best[0]})
    return out


@dataclass
class Candidate:
    id: str
    title: str
    title_score: float
    department: str
    lecturers: list[str]
    matched: list[dict]
    lectures: int
    verdict: str              # "linked" | "match" | "suggest" | "other-lecturers"

    def as_dict(self) -> dict:
        return self.__dict__.copy()


class Uniflix:
    def __init__(self, fetcher: Fetcher):
        self.f = fetcher

    def catalogue(self) -> list[dict]:
        return parse_catalogue(self.f.get("/vod/courses"))

    def lectures(self, course_id: str, *, all_pages: bool = True) -> list[dict]:
        if not re.fullmatch(ID, course_id):
            raise ValueError(course_id)
        first, total = parse_lectures(self.f.get(f"/vod/search?c={course_id}"))
        out = list(first)
        skip = len(first)
        pages = 1
        while all_pages and first and skip < total and pages < MAX_PAGES:
            more, _ = parse_lectures(self.f.get(f"/vod/search?c={course_id}&skip={skip}"))
            if not more:
                break
            out.extend(more)
            skip += len(more)
            pages += 1
        uniq = {x["id"]: x for x in out}
        return sorted(uniq.values(), key=lambda x: (x["date"], x["part"], x["title"]), reverse=True)

    def player(self, lecture_id: str) -> dict:
        if not re.fullmatch(ID, lecture_id):
            raise ValueError(lecture_id)
        path = f"/vod/player?id={lecture_id}"
        return parse_player(self.f.get(path), BASE + path) | {"page": BASE + path}

    def match(self, title: str, instructors: list[str], links: list[str] = (), *, limit: int = 5) -> list[dict]:
        """Uniflix courses for one eClass course, best first, each with the evidence for it."""
        cands: list[Candidate] = []
        linked = []
        for u in links:
            m = re.search(rf"search\?c=({ID})", u)
            if m:
                linked.append(m.group(1))
        cat = self.catalogue()
        titles = {c["id"]: c["title"] for c in cat}
        scored = sorted(((title_score(title, c["title"]), c) for c in cat), key=lambda x: -x[0])
        pool = [c for s, c in scored if s >= 0.6][:6]
        for cid in linked:
            if cid not in [c["id"] for c in pool]:
                pool.insert(0, {"id": cid, "title": titles.get(cid, "")})
        for c in pool:
            try:
                lecs = self.lectures(c["id"], all_pages=False)
            except UniflixError:
                lecs = []
            names = list(dict.fromkeys(n for x in lecs for n in x["lecturers"]))
            depts = [x["department"] for x in lecs if x["department"]]
            dept = max(set(depts), key=depts.count) if depts else ""
            matched = lecturer_overlap(instructors, names)
            ts = title_score(title, c["title"] or (lecs[0]["course"] if lecs else ""))
            if c["id"] in linked:
                verdict = "linked"
            elif matched and ts >= 0.6:
                verdict = "match"
            elif instructors and names and ts >= 0.6:
                verdict = "other-lecturers"
            else:
                verdict = "suggest"
            cands.append(Candidate(c["id"], c["title"] or (lecs[0]["course"] if lecs else ""), ts, dept, names[:8],
                                   matched, len(lecs), verdict))
        rank = {"linked": 0, "match": 1, "suggest": 2, "other-lecturers": 3}
        cands.sort(key=lambda c: (rank[c.verdict], -c.title_score, -len(c.matched), -c.lectures))
        return [c.as_dict() for c in cands[:limit]]


def best(cands: list[dict]) -> dict | None:
    """The candidate to link without asking: a link from eClass, or the only title+lecturer match."""
    if cands and cands[0]["verdict"] == "linked":
        return cands[0]
    strong = [c for c in cands if c["verdict"] == "match" and c["title_score"] >= 0.85]
    return strong[0] if len(strong) == 1 else None


def my_lectures(lectures: list[dict], instructors: list[str]) -> list[dict]:
    """Mark each lecture as taught by one of the student's own lecturers (parallel sections share a course)."""
    out = []
    for x in lectures:
        mine = not instructors or not x["lecturers"] or bool(lecturer_overlap(instructors, x["lecturers"]))
        out.append(x | {"mine": mine})
    return out


def to_json(x) -> str:
    return json.dumps(x, ensure_ascii=False)
