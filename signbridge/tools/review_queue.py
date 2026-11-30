"""Pending signs, most useful first, with an automatic TECHNICAL pre-filter. Phase 4.

    python tools/review_queue.py                    list: frequent words first, each with its checks
    python tools/review_queue.py --approve-clean    approve the versions that pass EVERY check (asks first)

Order: how often the sign's words occur in your lecture transcripts (transcripts/*.srt) and in the GSL
Dataset sentences; then the feeder's dataset score.

A pending version is "clean" only if ALL hold:
  * the word has NO version that plays yet (a new word): a recording that already plays is never replaced
    automatically - those wait for you to compare at /review;
  * the feeder raised no doubt, at least 2 takes agree, dataset score >= 0.5;
  * 3D arms were reconstructed (arm_model lift3d), 8..150 frames;
  * a hand is present in >= 90 % of frames, and no wrist jumps more than 0.5 shoulder widths between frames.
Approval is technical only: the linguistic field stays "unverified" and the review log says it was the
pre-filter ("by": "prefilter"). Undo any of them at /review (reject or needs correction).
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

MIN_SCORE, MIN_HANDS, MAX_JUMP = 0.5, 0.9, 0.5


def word_counts():
    from matcher import normalize
    c = collections.Counter()
    for f in (ROOT / "transcripts").glob("*.srt"):
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.strip() and not line.strip().isdigit() and "-->" not in line:
                c.update(normalize(w) for w in re.findall(r"\w+", line))
    pairs = ROOT / "server" / "data" / "gsl_pairs.json"
    if pairs.exists():
        for p in json.loads(pairs.read_text(encoding="utf-8"))["pairs"]:
            c.update(normalize(w) for w in re.findall(r"\w+", p["text"]))
    return c


def motion_checks(clip):
    frames = clip.get("frames") or []
    fails = []
    if not 8 <= len(frames) <= 150:
        fails.append(f"{len(frames)} frames")
    if (clip.get("arm_model") or {}).get("method") != "lift3d-1":
        fails.append("no 3D arms")
    hands = sum(1 for f in frames if (f.get("h") or {}).get("Right") or (f.get("h") or {}).get("Left"))
    if frames and hands / len(frames) < MIN_HANDS:
        fails.append(f"hands in {hands}/{len(frames)} frames")
    for side in ("Right", "Left"):
        prev = None
        for f in frames:
            t = ((f.get("a") or {}).get(side) or {}).get("t")
            if t and prev and sum((x - y) ** 2 for x, y in zip(t, prev)) ** 0.5 > MAX_JUMP:
                fails.append(f"{side} wrist jumps")
                break
            prev = t
    return fails


def queue(signs_dir: Path):
    import lexicon
    from matcher import normalize
    lex = lexicon.load(signs_dir)
    lib = {e["id"]: e for e in json.loads((signs_dir / "library.json").read_text(encoding="utf-8"))["signs"]}
    counts = word_counts()
    rows = []
    for sid, rec in lex["signs"].items():
        plays = lexicon.active_file(rec) is not None
        for v in rec.get("versions", []):
            if v.get("status") != "pending":
                continue
            q = v.get("quality") or {}
            fails = []
            if plays:
                fails.append("word already plays: compare by hand")
            doubt = q.get("doubtful")
            if (doubt.get("value") if isinstance(doubt, dict) else doubt) or q.get("doubts"):
                fails.append("feeder doubt")
            if (q.get("agreeing_takes") or 0) < 2:
                fails.append("< 2 agreeing takes")
            if (q.get("dataset_score") or 0) < MIN_SCORE:
                fails.append(f"score {q.get('dataset_score')}")
            try:
                clip = json.loads((signs_dir / v["file"]).read_text(encoding="utf-8"))
                fails += motion_checks(clip)
            except (OSError, ValueError):
                fails.append("file unreadable")
            words = (lib.get(sid) or {}).get("words") or [sid]
            freq = max(counts.get(normalize(w), 0) for w in words)
            rows.append({"id": sid, "gloss": (lib.get(sid) or {}).get("gloss", sid), "version": v["version"],
                         "freq": freq, "score": q.get("dataset_score"), "clean": not fails, "why_not": fails})
    rows.sort(key=lambda r: (-r["freq"], -(r["score"] or 0)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--signs", default=str(ROOT / "server" / "signs"))
    ap.add_argument("--approve-clean", action="store_true")
    ap.add_argument("--yes", action="store_true", help="do not ask (for scripts)")
    ap.add_argument("--top", type=int, default=40)
    a = ap.parse_args()
    signs_dir = Path(a.signs)
    rows = queue(signs_dir)
    clean = [r for r in rows if r["clean"]]
    print(f"pending versions: {len(rows)}; clean (pass every check): {len(clean)}")
    for r in rows[:a.top]:
        print(f"  {r['gloss']:<24} v{r['version']:<3} freq {r['freq']:<5} {'CLEAN' if r['clean'] else '; '.join(r['why_not'])}")
    if not a.approve_clean or not clean:
        return
    if not a.yes and input(f"Approve {len(clean)} clean versions (technical approval only)? [y/N] ").strip().lower() != "y":
        print("Nothing changed.")
        return
    import lexicon
    for r in clean:
        lexicon.review(signs_dir, r["id"], r["version"], "approve",
                       note="automatic technical pre-filter (tools/review_queue.py); linguistically unverified",
                       by="prefilter")
    print(f"Approved {len(clean)}. Undo any at /review.")


if __name__ == "__main__":
    main()
