"""Lessons (SPEC §5) and caption-to-notes alignment (SPEC §6).

A lesson only groups library resources: the lecture's captions, its slides/notes and, optionally, a link to the
video. Files stay in the library. The video itself is never uploaded: a Delos/eClass video stays a link, and a video
file the student has on their computer is opened in the browser only (object URL), never sent to this server.

Alignment answers "which part of the notes is the lecturer talking about now?". Method `lexical-dp`: every notes
block is scored against a short window of captions by the share of its content words that are heard there, and a
monotonic dynamic programme picks the best order-preserving placement. A block whose best score is below
MIN_CONFIDENCE gets no time at all, so the UI never fakes a sync it doesn't have.
"""
from __future__ import annotations

import json
import re
import threading
import time
import unicodedata
import uuid
from pathlib import Path

MIN_CONFIDENCE = 0.35
WINDOW = 3                     # captions per scoring window
MAX_CUES, MAX_BLOCKS = 4000, 600

_TIME = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})")
_WORD = re.compile(r"[^\W\d_]+", re.UNICODE)
STOP = set("""και να το τα της την τον των του στο στη στην στον στα στις στους με για από που ότι οτι είναι ειναι
ένα ενα μια μία μας σας τους τις θα δεν δε μην αν ως σε οι η ο αυτό αυτο αυτή αυτη αυτά αυτα εδώ εδω εκεί εκει
λοιπόν λοιπον πολύ πολυ όπως οπως όταν οταν πως πώς τι τότε τοτε είμαστε ειμαστε έχει εχει έχουμε εχουμε κάτι
κατι όλα ολα ή the and of to in is that this""".split())


# ---------------------------------------------------------------------------------------------- captions

def parse_time(s: str) -> float | None:
    m = _TIME.search(s)
    if not m:
        return None
    h, mi, se, ms = m.groups()
    return int(h or 0) * 3600 + int(mi) * 60 + int(se) + int(ms.ljust(3, "0")) / 1000


def parse_cues(text: str) -> list[dict]:
    """WebVTT or SRT -> [{start, end, text}], in time order, auto-caption roll-up repeats removed."""
    cues: list[dict] = []
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    i = 0
    while i < len(lines) and len(cues) < MAX_CUES:
        line = lines[i]
        if "-->" in line:
            a, _, b = line.partition("-->")
            start, end = parse_time(a), parse_time(b)
            i += 1
            body = []
            while i < len(lines) and lines[i].strip():
                body.append(re.sub(r"<[^>]+>", "", lines[i]).strip())
                i += 1
            txt = " ".join(x for x in body if x)
            if start is not None and end is not None and txt:
                if cues and txt == cues[-1]["text"]:
                    cues[-1]["end"] = max(cues[-1]["end"], end)
                else:
                    cues.append({"start": round(start, 3), "end": round(max(end, start), 3), "text": txt})
        else:
            i += 1
    cues.sort(key=lambda c: c["start"])
    return cues


# ---------------------------------------------------------------------------------------------- alignment

def _fold(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower())
    return "".join(c for c in w if unicodedata.category(c) != "Mn").replace("ς", "σ")


_ENDINGS = sorted("ουσ εισ ων εσ οσ ου οι ασ ησ α ο η ε ι σ υ".split(), key=len, reverse=True)


def stem(folded: str) -> str:
    """Cheap Greek stemming: drop one inflection ending, keep at most 6 letters.
    γράφος / γράφου / γράφοι -> γραφ, ακμές / ακμών -> ακμ, κορυφές -> κορυφ."""
    for e in _ENDINGS:
        if folded.endswith(e) and len(folded) - len(e) >= 3:
            folded = folded[: -len(e)]
            break
    return folded[:6]


# Slides write numbers as digits, lecturers say them: "5 κορυφές" on the slide is "πέντε κορυφές" in the captions.
NUMBERS = dict(enumerate("μηδέν ένα δύο τρία τέσσερα πέντε έξι επτά οκτώ εννέα δέκα έντεκα δώδεκα δεκατρία "
                         "δεκατέσσερα δεκαπέντε δεκαέξι δεκαεπτά δεκαοκτώ δεκαεννέα είκοσι".split()))


def content_words(text: str) -> set[str]:
    """Stems of the meaningful words: accents folded, short and very common words dropped, small numbers as words."""
    out = set()
    for d in re.findall(r"(?<![\d.,])\d{1,2}(?![\d.,]\d)", text or ""):
        word = NUMBERS.get(int(d))
        if word and len(word) >= 4:
            out.add(stem(_fold(word)))
    for w in _WORD.findall(text or ""):
        f = _fold(w)
        if len(f) >= 4 and f not in STOP and w.lower() not in STOP:
            out.add(stem(f))
    return out


# Whisper artifacts seen on a real 1 h Greek lecture: stray foreign-script syllables glued to Greek words
# ("Noです", "разных", "διαινισμάτ들"), speaker-change marks ("Γραμμική Άλγεβρα >>:"), and the hint prompt echoed
# back during silence (the course title at 0:08, then 10 minutes of nothing). Greek and Latin are always kept.
_FOREIGN_SCRIPT = re.compile(r"[\u0400-\u04FF\u0590-\u05FF\u0600-\u06FF\u3040-\u30FF\u3400-\u9FFF\uAC00-\uD7AF]+")
_LETTERS = re.compile(r"[^\w]+")


def clean_caption_text(text: str) -> str:
    t = _FOREIGN_SCRIPT.sub("", text or "")
    t = re.sub(r">{2,}\s*:?", " ", t)
    return re.sub(r"\s+", " ", t).strip(" -:")


def _squash(s: str) -> str:
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").lower())
    return _LETTERS.sub("", "".join(c for c in s if unicodedata.category(c) != "Mn"))


def clean_captions(items: list[dict], prompt: str = "", quiet_after: float = 30.0) -> list[dict]:
    """[{start, end, text}] -> the same without the artifacts above. A caption that only repeats words of the
    prompt and is followed by `quiet_after` seconds of silence (or nothing) is the prompt echoed, not speech."""
    out = []
    p = _squash(prompt)
    for i, c in enumerate(items):
        text = clean_caption_text(c.get("text", ""))
        if not re.search(r"[^\W\d_]", text):
            continue
        nxt = items[i + 1]["start"] if i + 1 < len(items) else None
        quiet = nxt is None or nxt - c["end"] >= quiet_after
        if p and quiet and len(_squash(text)) >= 5 and _squash(text) in p:
            continue
        out.append({**c, "text": text})
    return out


def material_match(blocks: list[dict], cues: list[dict]) -> dict[str, float]:
    """How well each material (slide deck / notes file) matches what the lecturer says: TF-IDF cosine between the
    captions' content words and each material's, IDF over the materials. A course folder holds every week's slides;
    this finds the deck of THIS lecture, so alignment and the notes panel start there. {material id: 0..1}."""
    import math
    from collections import Counter
    by_mat: dict[str, Counter] = {}
    for b in blocks:
        by_mat.setdefault(b.get("material", ""), Counter()).update(content_words(b["text"]))
    if not by_mat or not cues:
        return {k: 0.0 for k in by_mat}
    spoken: Counter = Counter()
    for c in cues:
        spoken.update(content_words(c["text"]))
    n = len(by_mat)
    df = Counter(w for bag in by_mat.values() for w in bag)
    idf = {w: math.log(1 + n / df[w]) for w in df}

    def vec(bag: Counter) -> dict[str, float]:
        return {w: (1 + math.log(f)) * idf.get(w, math.log(1 + n)) for w, f in bag.items()}

    sv = vec(spoken)
    sn = math.sqrt(sum(x * x for x in sv.values())) or 1.0
    out = {}
    for mid, bag in by_mat.items():
        mv = vec(bag)
        mn = math.sqrt(sum(x * x for x in mv.values())) or 1.0
        out[mid] = round(sum(x * sv.get(w, 0.0) for w, x in mv.items()) / (mn * sn), 3)
    return out


def align(blocks: list[dict], cues: list[dict]) -> dict:
    """blocks: [{block_id, text}] in reading order; cues: from parse_cues. Returns the SPEC §6 shape (without
    lesson_id)."""
    blocks, cues = blocks[:MAX_BLOCKS], cues[:MAX_CUES]
    if not blocks or not cues:
        return {"method": "none", "blocks": [{"block_id": b["block_id"], "start": None, "end": None,
                                              "confidence": 0.0} for b in blocks], "coverage": 0.0}
    bw = [content_words(b["text"]) for b in blocks]
    cw = [content_words(c["text"]) for c in cues]
    windows = [set().union(*cw[j:j + WINDOW]) for j in range(len(cues))]

    def score(i: int, j: int) -> float:
        return len(bw[i] & windows[j]) / len(bw[i]) if bw[i] else 0.0

    n, m = len(blocks), len(cues)
    # f[i][j]: best total for blocks[:i] placed on cues[:j+1], order kept. Several blocks may share a cue.
    neg = float("-inf")
    prev = [0.0] * m
    choice = [[False] * m for _ in range(n)]  # True: block i placed at cue j (else: carried from j-1)
    for i in range(n):
        cur = [neg] * m
        for j in range(m):
            take = prev[j] + score(i, j)
            carry = cur[j - 1] if j else neg
            if take >= carry:
                cur[j], choice[i][j] = take, True
            else:
                cur[j] = carry
        prev = cur
    place = [0] * n
    j = m - 1
    for i in range(n - 1, -1, -1):
        while j > 0 and not choice[i][j]:
            j -= 1
        place[i] = j
    # The best window is often in the middle of the passage the block covers: start at the first caption that itself
    # says at least two of the block's words while its window is nearly as good as the best (not before the previous
    # aligned block), so the highlight arrives with the speech instead of a few sentences late.
    floor = 0
    for i in range(n):
        best = score(i, place[i])
        if best < MIN_CONFIDENCE:
            continue
        for j in range(floor, place[i]):
            if len(bw[i] & cw[j]) >= min(2, len(bw[i])) and score(i, j) >= max(MIN_CONFIDENCE, 0.7 * best):
                place[i] = j
                break
        floor = place[i]
    out = []
    for i, b in enumerate(blocks):
        conf = round(score(i, place[i]), 3)
        start = cues[place[i]]["start"] if conf >= MIN_CONFIDENCE else None
        out.append({"block_id": b["block_id"], "start": start, "end": None, "confidence": conf})
    # end of an aligned block = start of the next aligned block that starts later (or the last caption's end)
    last_end = cues[-1]["end"]
    for i, o in enumerate(out):
        if o["start"] is None:
            continue
        nxt = next((x["start"] for x in out[i + 1:] if x["start"] is not None and x["start"] > o["start"]), None)
        o["end"] = nxt if nxt is not None else last_end
    aligned = sum(1 for o in out if o["start"] is not None)
    return {"method": "lexical-dp", "blocks": out, "coverage": round(aligned / len(out), 3)}


_PAGE = re.compile(r"^Σελίδα (\d+)$")
_SLIDES = ("pdf", "pptx")


def _norm(s: str) -> str:
    return " ".join((s or "").split())


def _section_texts(sec) -> list[str]:
    out = []
    for b in sec.blocks:
        t = b.alt if b.kind == "image" else "\n".join(b.items) if b.kind == "list" else \
            "\n".join(" | ".join(r) for r in b.rows) if b.kind == "table" else b.text
        if _norm(t):
            out.append(_norm(t))
    return out


def build_steps(doc) -> tuple[set[int], dict[int, str]]:
    """Slides revealed step by step (Beamer overlays, animated builds exported to PDF) are one page per step.
    A page is a build step when ALL its text reappears on the next page (blocks may also grow: "Κάθε δέντρο" →
    "Κάθε δέντρο με n κορυφές…"). Returns (sections to skip, new title for each kept fullest page).
    Measured on the demo lecture (Γραμμική Άλγεβρα, 20 decks): 56 % of blocks were such repeats."""
    if getattr(doc, "source_type", "") not in _SLIDES:
        return set(), {}
    texts = [_section_texts(s) for s in doc.sections]
    skip: set[int] = set()
    for i in range(len(texts) - 1):
        nxt = "\n".join(texts[i + 1])
        if texts[i] and texts[i + 1] and all(t in nxt for t in texts[i]):
            skip.add(i)
    titles: dict[int, str] = {}
    i = 0
    while i < len(texts):
        if i in skip:
            j = i
            while j in skip:
                j += 1
            a, b = _PAGE.match(doc.sections[i].title or ""), _PAGE.match(doc.sections[j].title or "")
            if a and b:
                titles[j] = f"Σελίδες {a.group(1)}–{b.group(1)}"
            i = j + 1
        else:
            i += 1
    return skip, titles


def doc_blocks(doc) -> list[dict]:
    """A unibridge Document -> notes blocks with stable ids "s<section>-b<block>" (same numbering as render).
    Build steps of a slide are left out; the fullest step keeps its own ids and is titled with the page range."""
    out = []
    skip, titles = build_steps(doc)
    for si, sec in enumerate(doc.sections):
        if si in skip:
            continue
        for bi, b in enumerate(sec.blocks):
            if b.kind == "image":
                text, kind = b.alt, "image"
            elif b.kind == "list":
                text, kind = "\n".join(b.items), "list"
            elif b.kind == "table":
                text, kind = "\n".join(" | ".join(r) for r in b.rows), "table"
            else:
                text, kind = b.text, b.kind
            if not (text or "").strip():
                continue
            out.append({"block_id": f"s{si}-b{bi}", "section": titles.get(si) or sec.title or f"Ενότητα {si + 1}", "kind": kind,
                        "text": text, "items": list(b.items) if b.kind == "list" else [],
                        "literal": bool(getattr(b, "literal", False)), "level": getattr(b, "level", 2)})
    return out


# ---------------------------------------------------------------------------------------------- store

VIDEO_KINDS = ("none", "local", "url", "delos", "uniflix")


class LessonStore:
    """lessons.json in the data folder. A lesson is small: ids of library resources and an optional link."""

    EXTRA = ("uniflix_id", "date", "lecturers", "part", "seconds")

    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def update(self, lid: str, **fields) -> dict | None:
        with self._lock:
            items = self._load()
            for x in items:
                if x.get("id") == lid:
                    x.update({k: v for k, v in fields.items() if k in ("captions_resource_id", "captions_auto",
                                                                        "material_resource_ids", *self.EXTRA)})
                    self._save(items)
                    return x
        return None

    def fill_missing(self, lid: str, facts: dict) -> dict | None:
        """Fill lesson facts (EXTRA keys) that are empty; never overwrite what is already there."""
        with self._lock:
            items = self._load()
            for x in items:
                if x.get("id") == lid:
                    changed = False
                    for k, v in facts.items():
                        if k in self.EXTRA and v and not x.get(k):
                            x[k] = v
                            changed = True
                    if changed:
                        self._save(items)
                    return x
        return None

    def set_uniflix_video(self, lid: str, src: str, expires: int = 0, title: str = "") -> dict | None:
        """Store a freshly read playable address for a Uniflix lesson (they are signed and expire)."""
        if not src.startswith("https://"):
            return None
        with self._lock:
            items = self._load()
            for x in items:
                if x.get("id") == lid and x.get("video", {}).get("kind") == "uniflix":
                    x["video"]["src"] = src[:2000]
                    x["video"]["expires"] = int(expires or 0)
                    if title:
                        x["title"] = str(title).strip()[:200]
                    self._save(items)
                    return x
        return None

    def clear(self) -> int:
        with self._lock:
            n = len(self._load())
            self._save([])
            return n

    def by_uniflix(self, course_id: str, uniflix_id: str) -> dict | None:
        return next((x for x in self._load() if x.get("course_id") == course_id and x.get("uniflix_id") == uniflix_id),
                    None)

    def _load(self) -> list[dict]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def _save(self, items: list[dict]) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.path)

    def all(self) -> list[dict]:
        return sorted(self._load(), key=lambda x: -x.get("created", 0))

    def get(self, lid: str) -> dict | None:
        return next((x for x in self._load() if x.get("id") == lid), None)

    def create(self, *, title: str, course_id: str, captions_resource_id: str = "",
               material_resource_ids: list[str] | None = None, video: dict | None = None,
               extra: dict | None = None) -> dict:
        v = video if isinstance(video, dict) else {}
        kind = v.get("kind") if v.get("kind") in VIDEO_KINDS else "none"
        url = str(v.get("url") or "")
        if kind in ("url", "delos", "uniflix") and not re.match(r"https?://", url):
            kind, url = "none", ""
        src = str(v.get("src") or "")
        if kind != "uniflix" or not src.startswith("https://"):
            src = ""          # a playable address is only kept when the platform itself read it off Uniflix
        lesson = {"id": uuid.uuid4().hex[:12], "title": str(title).strip()[:200] or "Μάθημα",
                  "course_id": str(course_id), "video": {"kind": kind, "url": url[:2000],
                                                          "resource_id": str(v.get("resource_id") or ""),
                                                          **({"src": src[:2000]} if src else {})},
                  "captions_resource_id": str(captions_resource_id or ""),
                  "material_resource_ids": [str(x) for x in (material_resource_ids or [])][:20],
                  "created": time.time(), **{k: v for k, v in (extra or {}).items() if k in self.EXTRA}}
        with self._lock:
            items = self._load()
            items.append(lesson)
            self._save(items)
        return lesson

    def delete(self, lid: str) -> bool:
        with self._lock:
            items = self._load()
            keep = [x for x in items if x.get("id") != lid]
            if len(keep) == len(items):
                return False
            self._save(keep)
            return True

    def find(self, course_id: str, captions_resource_id: str) -> dict | None:
        return next((x for x in self._load() if x.get("course_id") == course_id
                     and x.get("captions_resource_id") == captions_resource_id), None)
