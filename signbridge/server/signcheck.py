"""Broken-sign checker: finds recordings the avatar should never play, and quarantines them.

    python signcheck.py                       check server/signs, write signs/meta/quarantine.json + a report
    python signcheck.py --library DIR --report out.md
    python signcheck.py --dry-run             report only, quarantine nothing

Each pose recording (signs/poses/<id>.json, frames of {"h": {side: 21x3 hand landmarks}, "a": {side: arm target}})
is checked for faults you can SEE on the avatar, all computed from the file alone:
  unreadable      not JSON / no frames / no fps
  not-finite      NaN or infinity in a frame (the avatar's hand flies off or vanishes)
  too-short       under 0.25 s: unreadable flash (letters are still poses and are exempt)
  bones-stretch   a finger bone changing length through the clip (a real hand can't): tracking failure
  impossible-hand fingers bent past 120 degrees or backwards in many frames (tools/eval/metrics.py rule)
  jump            the wrist teleports more than 1.5 hand-lengths between two frames
  frozen          nothing moves at all (a sign, not a letter, needs motion)
  hand-flicker    a hand present in some frames and missing in most (it blinks in and out)
Severity: "broken" = never play it (quarantined; the sign falls back to fingerspelling or its word card, exactly as
if nothing were recorded), "warn" = plays, listed for review. Thresholds are deliberately loose: they catch
obvious failures, they don't judge whether a sign is CORRECT (only a Deaf signer can).
The quarantine is honoured by matcher.SignLibrary; SB_QUARANTINE=off turns that off.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIGNS = HERE / "signs"
SEGMENTS = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (0, 9), (9, 10), (10, 11), (11, 12),
            (0, 13), (13, 14), (14, 15), (15, 16), (0, 17), (17, 18), (18, 19), (19, 20)]   # as tools/eval/metrics.py
JOINTS = [(0, 5, 6), (5, 6, 7), (6, 7, 8), (0, 9, 10), (9, 10, 11), (10, 11, 12), (0, 13, 14), (13, 14, 15),
          (14, 15, 16), (0, 17, 18), (17, 18, 19), (18, 19, 20), (1, 2, 3), (2, 3, 4)]
LIMITS = {
    "min_s": 0.25,             # shorter than a quarter second can't be read
    "bone_cv_warn": 0.12, "bone_cv_broken": 0.30,   # coefficient of variation of bone lengths (real hand ~0.02)
    "bad_hand_warn": 0.15, "bad_hand_broken": 0.40,  # share of hand frames with an impossible finger joint
    "jump": 1.5,               # wrist move between consecutive frames, in hand lengths (wrist->middle knuckle)
    "frozen": 1e-4,            # total motion below this (model units) = nothing moves
    "flicker": 0.5,            # a hand missing in more than half the frames where it appears at all
}


def _finite(x) -> bool:
    if isinstance(x, (int, float)):
        return math.isfinite(x)
    if isinstance(x, dict):
        return all(_finite(v) for v in x.values())
    if isinstance(x, (list, tuple)):
        return all(_finite(v) for v in x)
    return True


def _pts(h):
    return [h[i:i + 3] for i in range(0, 63, 3)] if isinstance(h, list) and len(h) == 63 else None


def _d(a, b):
    return math.dist(a, b)


def _angle(u, v):
    nu, nv = math.hypot(*u), math.hypot(*v)
    if nu < 1e-9 or nv < 1e-9:
        return 0.0
    c = max(-1.0, min(1.0, sum(x * y for x, y in zip(u, v)) / (nu * nv)))
    return math.degrees(math.acos(c))


def _impossible(P) -> bool:
    # the 120-degree fold rule of tools/eval/metrics.implausible_joints (the backwards-bend part needs numpy)
    for a, j, c in JOINTS:
        u = [P[j][k] - P[a][k] for k in range(3)]
        v = [P[c][k] - P[j][k] for k in range(3)]
        if _angle(u, v) > 120:
            return True
    return False


def check_pose(data, *, letter: bool = False) -> dict:
    """One recording -> {"verdict": ok|warn|broken|unchecked, "reasons": [...], "stats": {...}}."""
    reasons, stats = [], {}

    def flag(sev, why):
        reasons.append((sev, why))

    frames = data.get("frames") if isinstance(data, dict) else None
    fps = data.get("fps") if isinstance(data, dict) else None
    if not frames or not isinstance(frames, list) or not fps:
        return {"verdict": "broken", "reasons": ["unreadable: no frames or fps"], "stats": {}}
    if not _finite(frames):
        flag("broken", "not-finite: NaN/infinity in the motion")
    dur = len(frames) / float(fps)
    stats["seconds"] = round(dur, 3)
    if not letter and dur < LIMITS["min_s"]:
        flag("broken", f"too-short: {dur:.2f} s")
    has_hands = any(isinstance(f, dict) and f.get("h") for f in frames)
    if not has_hands and not any(isinstance(f, dict) and f.get("a") for f in frames):
        return {"verdict": "unchecked", "reasons": ["format without hand/arm points (e.g. rotations): not checked"],
                "stats": stats}
    sides = sorted({s for f in frames if isinstance(f, dict) for s in (f.get("h") or {})})
    total_motion = 0.0
    for side in sides:
        seq = [_pts((f.get("h") or {}).get(side)) if isinstance(f, dict) else None for f in frames]
        present = [P for P in seq if P]
        missing = len(seq) - len(present)
        if present and missing / len(seq) > LIMITS["flicker"] and len(present) >= 2:
            flag("warn", f"hand-flicker: {side} hand missing in {missing}/{len(seq)} frames")
        if not present:
            continue
        # bone lengths
        cvs = []
        for a, b in SEGMENTS:
            ls = [_d(P[a], P[b]) for P in present]
            m = sum(ls) / len(ls)
            if m > 1e-9 and len(ls) > 1:
                cvs.append(math.sqrt(sum((x - m) ** 2 for x in ls) / len(ls)) / m)
        cv = max(cvs) if cvs else 0.0
        stats[f"bone_cv_{side}"] = round(cv, 3)
        if cv > LIMITS["bone_cv_broken"]:
            flag("broken", f"bones-stretch: {side} finger bones change length by {cv:.0%}")
        elif cv > LIMITS["bone_cv_warn"]:
            flag("warn", f"bones-stretch: {side} finger bones change length by {cv:.0%}")
        bad = sum(_impossible(P) for P in present) / len(present)
        stats[f"bad_hand_{side}"] = round(bad, 3)
        if bad > LIMITS["bad_hand_broken"]:
            flag("broken", f"impossible-hand: {side} fingers bent impossibly in {bad:.0%} of frames")
        elif bad > LIMITS["bad_hand_warn"]:
            flag("warn", f"impossible-hand: {side} fingers bent impossibly in {bad:.0%} of frames")
        size = sorted(_d(P[0], P[9]) for P in present)[len(present) // 2] or 1e-6
        prev = None
        worst = 0.0
        for P in seq:
            if P and prev:
                worst = max(worst, _d(P[0], prev[0]) / size)
                total_motion += sum(_d(P[i], prev[i]) for i in (0, 4, 8, 12, 16, 20))
            prev = P if P else prev
        stats[f"jump_{side}"] = round(worst, 2)
        if worst > LIMITS["jump"]:
            flag("broken", f"jump: {side} wrist teleports {worst:.1f} hand-lengths in one frame")
    for side in sorted({s for f in frames if isinstance(f, dict) for s in (f.get("a") or {})}):
        prev = None
        for f in frames:
            p = (f.get("a") or {}).get(side) if isinstance(f, dict) else None
            if isinstance(p, list) and prev is not None:
                total_motion += _d(p, prev)
            prev = p if isinstance(p, list) else prev
    stats["motion"] = round(total_motion, 5)
    if not letter and len(frames) > 2 and total_motion < LIMITS["frozen"]:
        flag("warn", "frozen: nothing moves in this recording")
    verdict = "broken" if any(s == "broken" for s, _ in reasons) else "warn" if reasons else "ok"
    return {"verdict": verdict, "reasons": [w for _, w in reasons], "stats": stats}


def check_library(signs_dir: Path) -> dict:
    poses = Path(signs_dir) / "poses"
    out = {"version": 1, "made": time.strftime("%Y-%m-%d %H:%M"), "checked": 0, "broken": {}, "warn": {}, "ok": 0,
           "unchecked": 0}
    for p in sorted(poses.glob("*.json")) if poses.exists() else []:
        sid = p.stem
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            r = check_pose(data, letter=sid.startswith("letter-"))
        except (OSError, ValueError) as e:
            r = {"verdict": "broken", "reasons": [f"unreadable: {e.__class__.__name__}"], "stats": {}}
        out["checked"] += 1
        if r["verdict"] in ("broken", "warn"):
            out[r["verdict"]][sid] = {"reasons": r["reasons"], "stats": r["stats"]}
        else:
            out[r["verdict"]] += 1
    return out


def report_md(res: dict) -> str:
    lines = [f"# Sign check, {res['made']}", "",
             f"Checked {res['checked']} recordings: **{len(res['broken'])} broken** (quarantined, never played), "
             f"{len(res['warn'])} to review, {res['ok']} ok, {res['unchecked']} in a format this tool can't check.",
             "", "These checks catch recordings that LOOK broken on the avatar. They can't tell whether a sign is "
             "correct ΕΝΓ: only a Deaf signer can.", ""]
    for sev, title in (("broken", "Broken: quarantined"), ("warn", "To review")):
        lines += [f"## {title}", ""]
        if not res[sev]:
            lines += ["none", ""]
            continue
        lines += ["| sign | why |", "|---|---|"]
        for sid, r in sorted(res[sev].items()):
            lines.append(f"| `{sid}` | {'; '.join(r['reasons'])} |")
        lines.append("")
    return "\n".join(lines)


def load_quarantine(signs_dir: Path) -> set[str]:
    """Ids the player must never play. Empty when there is no check yet or SB_QUARANTINE=off."""
    if os.environ.get("SB_QUARANTINE", "on").lower() == "off":
        return set()
    f = Path(signs_dir) / "meta" / "quarantine.json"
    try:
        return set(json.loads(f.read_text(encoding="utf-8")).get("broken", {}))
    except (OSError, ValueError):
        return set()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--library", default=str(SIGNS))
    ap.add_argument("--report", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    res = check_library(Path(a.library))
    md = report_md(res)
    report = Path(a.report) if a.report else Path(a.library) / "meta" / "signcheck_report.md"
    report.parent.mkdir(parents=True, exist_ok=True)
    report.write_text(md, encoding="utf-8")
    if not a.dry_run:
        (Path(a.library) / "meta" / "quarantine.json").write_text(json.dumps(res, ensure_ascii=False, indent=1),
                                                                  encoding="utf-8")
    print(md.split("\n\n")[1])
    print(f"Report: {report}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
