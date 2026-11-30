"""Golden-path check against the RUNNING StudentBridge: walks the demo the way a judge will see it,
times every step and flags what would embarrass us on the projector. Read-only (never changes the profile or the
library), standard library only, talks to 127.0.0.1 only.

    python platform/tools/demo_check.py [--lesson ID] [--out report.md] [--question "..."]...

Exit code 0 = no FAIL. Numbers it prints may go into the pitch only via a committed report (principle 3, docs/PRINCIPLES.md).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.request

PLATFORM = "http://127.0.0.1:8100"
SIGN = "http://127.0.0.1:8000"
ORIGIN = {"Origin": PLATFORM}                  # the platform's own page (APIs refuse the connector's origin)
PAGES = ["/", "/library", "/clearnotes", "/settings", "/insights", "/privacy", "/how"]
OFF_TOPIC = "Ποια είναι η πρωτεύουσα της Αυστραλίας;"     # must NOT be answered from a linear-algebra lecture

# Text that must never reach a projector (raw PDF extraction, icon fonts, replacement characters, Whisper ghosts).
JUNK = [
    (re.compile(r"/[a-z]+(-[a-z]+)+\b"), "icon token (e.g. /hand-point-right)"),
    (re.compile(r"\(cid:\d+\)"), "PDF glyph id"),
    (re.compile("�"), "replacement character"),
    (re.compile(r"΄[Α-Ω]"), "detached Greek accent"),
    (re.compile(r"(?i)υπότιτλοι|subtitles by|amara\.org|ευχαριστώ που παρακολουθήσατε"), "Whisper ghost line"),
]


def http(method: str, url: str, body: dict | None = None, timeout: float = 120.0):
    """(status, parsed json or text, seconds). Never through a proxy."""
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json", **ORIGIN} if body is not None else dict(ORIGIN)
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    t = time.perf_counter()
    try:
        with opener.open(req, timeout=timeout) as r:
            raw, status = r.read(), r.status
    except urllib.error.HTTPError as e:
        raw, status = e.read(), e.code
    except Exception as e:                                       # not running, timeout
        return 0, str(e), time.perf_counter() - t
    dt = time.perf_counter() - t
    try:
        return status, json.loads(raw), dt
    except ValueError:
        return status, raw.decode("utf-8", "replace"), dt


def junk_in(texts) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for s in texts:
        for rx, what in JUNK:
            m = rx.search(s or "")
            if m:
                found.setdefault(what, [])
                if len(found[what]) < 3:
                    a = max(0, m.start() - 25)
                    found[what].append((s[a:m.end() + 25]).replace("\n", " "))
    return found


def fmt_time(seconds: float | None) -> str:
    if seconds is None:
        return "–"
    s = int(seconds)
    return f"{s // 60}:{s % 60:02d}"


class Report:
    def __init__(self):
        self.rows: list[tuple[str, str, str, str]] = []      # (verdict, step, measured, note)
        self.details: list[str] = []

    def add(self, verdict: str, step: str, measured: str = "", note: str = ""):
        self.rows.append((verdict, step, measured, note))

    @property
    def fails(self) -> int:
        return sum(1 for r in self.rows if r[0] == "FAIL")

    def markdown(self, title: str) -> str:
        n = {v: sum(1 for r in self.rows if r[0] == v) for v in ("PASS", "WARN", "FAIL")}
        out = [f"# Demo check · {title}", "",
               f"{time.strftime('%Y-%m-%d %H:%M')} · PASS {n['PASS']} · WARN {n['WARN']} · FAIL {n['FAIL']}", "",
               "| | Step | Measured | Note |", "|---|---|---|---|"]
        out += [f"| {v} | {s} | {m} | {note} |" for v, s, m, note in self.rows]
        if self.details:
            out += ["", "## Details", ""] + self.details
        return "\n".join(out) + "\n"


def pick_lesson(rep: Report, wanted: str | None) -> str | None:
    st, lessons, dt = http("GET", PLATFORM + "/api/lessons")
    if st != 200:
        rep.add("FAIL", "Lessons list", f"{dt:.2f} s", f"HTTP {st}: {str(lessons)[:80]}")
        return None
    lessons = lessons if isinstance(lessons, list) else lessons.get("lessons", [])
    if not lessons:
        rep.add("FAIL", "Lessons list", f"{dt:.2f} s", "no lesson: open a lecture from Library first")
        return None
    with_caps = [x for x in lessons if x.get("captions_resource_id")]
    lid = wanted or (with_caps or lessons)[0]["id"]
    rep.add("PASS", "Lessons list", f"{dt:.2f} s", f"{len(lessons)} lessons, {len(with_caps)} with captions")
    return lid


def check(lesson: str | None, questions: list[str]) -> tuple[Report, str]:
    rep = Report()
    title = "no lesson"

    # 1. Everything is up --------------------------------------------------------------------------------------
    st, status, dt = http("GET", PLATFORM + "/api/status", timeout=10)
    if st != 200:
        rep.add("FAIL", "Platform :8100", "", "not running: start.bat")
        return rep, title
    llm_on = status.get("llm") == "on"
    rep.add("PASS" if llm_on else "WARN", "Local AI (Ollama)", status.get("llm_model", "") if llm_on else "off",
            "" if llm_on else "adapted notes and written answers fall back to the original / passages")
    st, sign, _ = http("GET", PLATFORM + "/api/sign/status", timeout=10)
    sign_ok = st == 200 and sign.get("available")
    rep.add("PASS" if sign_ok else "FAIL", "SignBridge :8000", "available" if sign_ok else "down",
            "" if sign_ok else "no signer in the demo: start.bat")
    for p in PAGES:
        st, body, dt = http("GET", PLATFORM + p, timeout=20)
        ok = st == 200 and 'lang="el"' in str(body)
        rep.add("PASS" if ok and dt < 1 else ("WARN" if ok else "FAIL"), f"Page {p}", f"{dt:.2f} s",
                "" if ok else f"HTTP {st} or missing lang=\"el\"")

    # 2. The lecture opens in the study space ------------------------------------------------------------------
    lid = pick_lesson(rep, lesson)
    if not lid:
        return rep, title
    st, _, dt = http("GET", f"{PLATFORM}/workspace/{lid}", timeout=20)
    rep.add("PASS" if st == 200 else "FAIL", "Workspace page", f"{dt:.2f} s")
    st, c, dt = http("GET", f"{PLATFORM}/api/lessons/{lid}/content", timeout=120)
    if st != 200:
        rep.add("FAIL", "Lesson content", f"{dt:.2f} s", f"HTTP {st}")
        return rep, title
    L = c["lesson"]
    title = L.get("title", lid)
    rep.add("PASS" if dt < 3 else ("WARN" if dt < 10 else "FAIL"), "Lesson content (cold or warm)", f"{dt:.2f} s",
            f"{len(c['cues'])} caption cues, {len(c['materials'])} files, {len(c['blocks'])} blocks")
    video = L.get("video") or {}
    if video.get("src"):
        left = (video.get("expires") or 0) - time.time()
        rep.add("PASS" if left > 1800 or not video.get("expires") else "WARN", "Lecture video address",
                f"{int(left // 60)} min left" if video.get("expires") else "no expiry",
                "streams from the university: needs internet on stage")
    else:
        rep.add("FAIL", "Lecture video address", "", "no video in this lesson")
    rep.add("PASS" if L.get("lecturers") else "WARN", "Lecturer credited",
            ", ".join(L.get("lecturers") or []) or "none", "" if L.get("lecturers") else "credit the lecturer on screen")
    shown = re.sub(r"\s*\(μέρος \d+\)\s*$", "", title) if L.get("part") else title   # as the workspace shows it
    if re.search(r"\((μέρος|part) \d+\)|^(Δευ|Τρί|Τετ|Πέμ|Παρ|Σάβ|Κυρ)\b", shown):
        rep.add("WARN", "Lesson title", shown, "reads like a file/part name, not a lecture topic")
    if len(c["cues"]):
        dur = max(x["end"] for x in c["cues"])
        rep.add("PASS", "Captions", f"{len(c['cues'])} cues, {fmt_time(dur)}")
    else:
        rep.add("FAIL", "Captions", "0", "no captions → no signer, no sync, no Ρώτα τη διάλεξη moments")
    hidden = [m for m in c["materials"] if m.get("hidden")]
    shown = [m for m in c["materials"] if not m.get("hidden")]
    leak = [m["title"] for m in shown if re.search(r"(?i)grade|βαθμ|λίστα|αμ\b|attendance|παρουσ", m["title"])]
    rep.add("FAIL" if leak else "PASS", "Personal files kept off the projector",
            f"{len(hidden)} hidden", "visible: " + ", ".join(leak) if leak else "")
    primary = [m for m in c["materials"] if m.get("primary")]
    rep.add("PASS" if primary else "WARN", "Slides that belong to this lecture",
            ", ".join(m["title"] for m in primary) or "none", f"alignment {c['alignment'].get('method')}, "
            f"coverage {c['alignment'].get('coverage')}")
    rep.add("PASS", "Files in the study space", f"{len(primary)} lecture decks shown, {len(shown) - len(primary)} collapsed",
            "the workspace collapses the rest under «Άλλα αρχεία του μαθήματος» (UX)")

    pids = {m["id"] for m in primary} or {m["id"] for m in shown[:1]}
    pblocks = [b for b in c["blocks"] if b.get("material") in pids]
    junk = junk_in([b.get("text", "") for b in pblocks] + [b2 for b in pblocks for b2 in (b.get("items") or [])
                                                            if isinstance(b2, str)])
    junk_caps = junk_in([x["text"] for x in c["cues"]])
    for label, j in (("Notes text (primary decks)", junk), ("Caption text", junk_caps)):
        rep.add("WARN" if j else "PASS", label, f"{sum(len(v) for v in j.values())} samples" if j else "clean",
                "; ".join(j) if j else "")
        for what, samples in j.items():
            rep.details.append(f"- {label} · {what}: " + " | ".join(f"«{s}»" for s in samples))

    # 3. One lesson, every student (4 profiles) ----------------------------------------------------------------
    sample = next((b for b in pblocks if b.get("kind") not in ("heading", "title")
                   and len((b.get("text") or "").split()) >= 25), None)
    if sample:
        st, cmp_, dt = http("POST", PLATFORM + "/api/adapt/compare", {"text": sample["text"]}, timeout=180)
        if st == 200:
            states = {r["profile"]: r["status"] for r in cmp_["results"]}
            kept = [p for p, s in states.items() if s == "kept"]
            rep.add("PASS" if not kept else "WARN", "4 profiles side by side", f"{dt:.1f} s",
                    ", ".join(f"{p}: {s}" for p, s in states.items()) +
                    (" (guard kept the original: honest, but less impressive on the pitch screen)" if kept else ""))
        else:
            rep.add("FAIL", "4 profiles side by side", f"{dt:.1f} s", f"HTTP {st}")
    else:
        rep.add("WARN", "4 profiles side by side", "", "no paragraph of ≥ 25 words in the primary decks")

    # 4. Ρώτα τη διάλεξη ---------------------------------------------------------------------------------------
    qs = questions or [_question_from(c)]
    for q in [q for q in qs if q]:
        st, a, dt = http("POST", f"{PLATFORM}/api/lessons/{lid}/ask", {"question": q}, timeout=180)
        if st != 200:
            rep.add("FAIL", f"Ask: {q}", f"{dt:.1f} s", f"HTTP {st}")
            continue
        times = [fmt_time(x.get("start")) for x in a.get("citations", []) if x.get("start") is not None]
        good = a["mode"] == "answer" or (a["mode"] == "passages" and not llm_on)
        rep.add("PASS" if good and dt < 20 else "WARN", f"Ask: {q}", f"{dt:.1f} s · {a['mode']}",
                f"{len(a.get('citations', []))} sources" + (f", jumps to {', '.join(times[:3])}" if times else "")
                + (f" · {a['note']}" if a.get("note") else ""))
        rep.details.append(f"- Ask «{q}» → {a['mode']}: {a.get('answer', '')[:300]}")
    st, a, dt = http("POST", f"{PLATFORM}/api/lessons/{lid}/ask", {"question": OFF_TOPIC}, timeout=180)
    # Owner: off-topic questions get a GENERAL answer, always labelled (mode "general" + its note), never
    # passed off as the lecture's; with the model off an honest "not found" is also fine.
    honest = st == 200 and ((a["mode"] == "general" and not a.get("citations") and "Γενική" in a.get("note", ""))
                            or a["mode"] in ("none", "passages"))
    rep.add("PASS" if honest else "FAIL", "Ask off-topic (labelled, never as the lecture)",
            f"{dt:.1f} s · {a.get('mode') if st == 200 else st}",
            "general answer, labelled" if honest and a.get("mode") == "general" else
            "says it is not in this lecture" if honest else "an off-topic answer presented as the lecture's")

    # 5. Signer on real lecture speech -------------------------------------------------------------------------
    if sign_ok and c["cues"]:
        text = " ".join(x["text"] for x in c["cues"][40:60])
        st, m, dt = http("POST", SIGN + "/api/match", {"text": text}, timeout=60)
        if st == 200:
            cov = m.get("coverage")
            kinds: dict[str, int] = {}
            for t in m.get("tokens", []):
                kinds[t.get("type", "?")] = kinds.get(t.get("type", "?"), 0) + 1
            rep.add("PASS" if dt < 2 else "WARN", "Signer plan for 20 caption lines", f"{dt:.2f} s",
                    f"coverage {cov}; tokens " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())))
        else:
            rep.add("FAIL", "Signer plan", f"{dt:.2f} s", f"HTTP {st}")

    # 6. Lecturer view: check my slides ------------------------------------------------------------------------
    if primary:
        st, chk, dt = http("GET", f"{PLATFORM}/api/lecturer/check/{primary[0]['id']}", timeout=120)
        if st == 200:
            rep.add("PASS" if dt < 5 else "WARN", "Lecturer: check my slides", f"{dt:.1f} s",
                    f"{chk.get('pages')} pages, " + ", ".join(f"{k} {v}" for k, v in (chk.get("counts") or {}).items()))
        else:
            rep.add("FAIL", "Lecturer: check my slides", f"{dt:.1f} s", f"HTTP {st}")
    return rep, title


def _question_from(content: dict) -> str:
    """A natural question about the lecture's most talked-about heading, so the check works on any lecture."""
    # PDF slides carry no heading blocks: a slide's title is the first short line of its page.
    primary = {m["id"] for m in content["materials"] if m.get("primary")}
    firsts, seen = [], set()
    for b in content["blocks"]:
        key = (b.get("material"), b.get("section"))
        if b.get("material") in primary and key not in seen:
            seen.add(key)
            firsts.append(b)
    heads = [b["text"].strip() for b in content["blocks"] if b.get("kind") == "heading"] + \
            [b["text"].strip() for b in firsts]
    heads = [h for h in heads if 1 <= len(h.split()) <= 6 and not re.search(r"\d|Διάλεξη|Σελίδα|[=∈×→]", h)]
    speech = " ".join(x["text"] for x in content["cues"]).lower()
    best = max(heads, key=lambda h: sum(speech.count(w.lower()) for w in h.split() if len(w) > 4), default="")
    return (best if best.endswith(";") else f"Τι είπε ο διδάσκων για: {best};") if best else ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lesson")
    ap.add_argument("--question", action="append", default=[])
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    rep, title = check(a.lesson, a.question)
    md = rep.markdown(title)
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(md)
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(md)
    return 1 if rep.fails else 0


if __name__ == "__main__":
    sys.exit(main())
