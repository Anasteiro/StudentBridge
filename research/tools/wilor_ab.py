"""Evaluate WiLoR vs RTMW-only re-tracking on worst flagged STS clips (research tool).

Usage:
  1) Track both runs with tools/eval/run.py:
       python tools/eval/run.py track --subset eval_runs/wilor_sts_subset.json --run wilor_sts_base --rtmw --browser chrome
       python tools/eval/run.py track --subset eval_runs/wilor_sts_subset.json --run wilor_sts_wilor --rtmw --wilor --browser chrome
  2) Compare & replay both runs cleanly:
       python ../research/tools/wilor_ab.py --subset eval_runs/wilor_sts_subset.json --base wilor_sts_base --wilor wilor_sts_wilor
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import shutil
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parent
ROOT = RESEARCH.parent
SIGNBRIDGE = ROOT / "signbridge"
SERVER = SIGNBRIDGE / "server"
TOOLS = SIGNBRIDGE / "tools"
EVAL_DIR = TOOLS / "eval"

for _p in (str(SERVER), str(TOOLS), str(EVAL_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fidelity as F  # noqa: E402
import handshape as HS  # noqa: E402
import metrics as M  # noqa: E402
import run as R  # noqa: E402
import signcheck  # noqa: E402
import sts_pipeline as STS  # noqa: E402
import wilor as wilor_mod  # noqa: E402
from serve import safe_name  # noqa: E402


def track_subset(run_name: str, subset_items: list[dict], *, use_wilor: bool) -> dict:
    run_dir = R.RUNS / run_name
    cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": True, "rtmw": True, "wilor": bool(use_wilor)}
    items = [{"id": it["id"], "path": it["path"], "split": it.get("split", "dev")} for it in subset_items]
    R.write_job(run_dir, "track", cfg, items)
    print(f"[wilor_ab] Tracking {len(items)} clips -> {run_name} (wilor={use_wilor})", flush=True)
    try:
        STS.run_chrome_eval(run_dir, "track", len(items), use_gpu=True, timeout_s=900, min_vram_mb=4096, wilor=use_wilor)
    finally:
        if use_wilor:
            try:
                wilor_mod.stop()
            except Exception:
                pass
    return M.summarise(run_dir)


def eval_track_run(track_run: str, subset_items: list[dict], flagged_map: dict[str, dict]) -> dict:
    track_dir = R.RUNS / track_run
    summary_p = track_dir / "metrics" / "summary.json"
    track_summary = json.loads(summary_p.read_text(encoding="utf-8")) if summary_p.exists() else {}

    out_clips = track_dir / "built_clips"
    out_clips.mkdir(parents=True, exist_ok=True)
    rig_dir = R.RUNS / f"{track_run}_rig"

    built = {}
    sc_res = {}
    build_errs = {}

    for it in subset_items:
        sid = it["id"]
        rp = track_dir / "raw" / safe_name(sid)
        if not rp.exists():
            build_errs[sid] = "missing_raw"
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if not rec.get("ok"):
            build_errs[sid] = rec.get("error", "track_err")[:120]
            continue
        old_p = SERVER / "signs" / "poses" / f"{sid}.json"
        old = json.loads(old_p.read_text(encoding="utf-8")) if old_p.exists() else {}
        entry = {
            "word": it.get("gloss") or old.get("gloss") or sid,
            "chosen": {
                "category": old.get("category") or "Γενικά",
                "rel_path": old.get("original_file") or it["path"],
                "alt_forms": old.get("words") or [],
            },
        }
        clip, binfo = STS.build_clip_from_track(rec, entry, sid)
        if clip is None:
            build_errs[sid] = binfo.get("error", "build_failed")
            continue
        cp = out_clips / f"{sid}.json"
        cp.write_text(json.dumps(clip, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        sc_res[sid] = signcheck.check_pose(clip)
        built[sid] = {"clip": clip, "clip_path": cp, "rec": rec}

    av = SERVER / "signs" / "avatars" / "default.vrm"
    share = SIGNBRIDGE / "web" / "eval_avatar"
    share.mkdir(exist_ok=True)
    if not (share / av.name).exists():
        shutil.copyfile(av, share / av.name)

    rig_items = [{"id": sid, "clip": str(d["clip_path"].resolve()), "source_kind": "sts"} for sid, d in sorted(built.items())]
    rig_cfg = {
        "fps": 25,
        "max_sec": 12,
        "mirror": False,
        "face": True,
        "avatar": f"/web/eval_avatar/{av.name}",
        "avatar_file": str(av.resolve()),
        "library": str(out_clips.resolve()),
    }
    R.write_job(rig_dir, "rig", rig_cfg, rig_items)
    STS.run_chrome_eval(rig_dir, "rig", len(rig_items), use_gpu=False, timeout_s=600)

    per_item = []
    sc_counts = collections.Counter()
    clip_hs, clip_scores, src_hs, src_scores = [], [], [], []
    clip_pass = src_pass = gate_pass = 0

    for sid, d in sorted(built.items()):
        sc = sc_res[sid]
        sc_counts[sc["verdict"]] += 1
        rig_p = rig_dir / "raw" / safe_name(sid)
        if not rig_p.exists():
            continue
        rig_rec = json.loads(rig_p.read_text(encoding="utf-8"))
        if not rig_rec.get("ok"):
            continue
        clip = d["clip"]
        rec = d["rec"]
        av_seq = F.from_rig_run(rig_rec["prod"], clip=clip)
        clip_seq = F.from_clip(clip)
        raw_seq = F.from_raws(rec.get("raws") or [], rec.get("width") or 1, rec.get("height") or 1, mirrored=True, trim=True)

        fc = F.compare_sequences(clip_seq, av_seq)
        fs = F.compare_sequences(raw_seq, av_seq) if raw_seq else {"passed": False, "fidelity_score": 0.0}
        hs_c = HS.check_handshapes(clip_seq, av_seq)
        passed_gate = (sc["verdict"] != "broken") and bool(fc.get("passed")) and bool(fs.get("passed")) and (not hs_c.get("flagged"))

        if fc.get("passed"):
            clip_pass += 1
        if fs.get("passed"):
            src_pass += 1
        if passed_gate:
            gate_pass += 1
        if fc.get("handshape_deg") is not None:
            clip_hs.append(float(fc["handshape_deg"]))
        if fc.get("fidelity_score") is not None:
            clip_scores.append(float(fc["fidelity_score"]))
        if fs.get("handshape_deg") is not None:
            src_hs.append(float(fs["handshape_deg"]))
        if fs.get("fidelity_score") is not None:
            src_scores.append(float(fs["fidelity_score"]))

        prev = flagged_map.get(sid, {})
        per_item.append({
            "id": sid,
            "gloss": prev.get("gloss", ""),
            "prev_score": float(prev["fidelity_score"]) if prev.get("fidelity_score") else None,
            "prev_hs": float(prev["handshape_deg"]) if prev.get("handshape_deg") else None,
            "signcheck": sc["verdict"],
            "clip_passed": bool(fc.get("passed")),
            "clip_score": fc.get("fidelity_score"),
            "clip_hs": fc.get("handshape_deg"),
            "clip_palm": fc.get("palm_orient_deg"),
            "src_passed": bool(fs.get("passed")),
            "src_score": fs.get("fidelity_score"),
            "src_hs": fs.get("handshape_deg"),
            "gate_passed": passed_gate,
            "clip_fail_reasons": fc.get("fail_reasons") or [],
            "src_fail_reasons": fs.get("fail_reasons") or [],
        })

    n = len(per_item)
    return {
        "track_run": track_run,
        "built": len(built),
        "build_errors": build_errs,
        "evaluated": n,
        "signcheck_counts": dict(sc_counts),
        "sa1_clip_pass": f"{clip_pass}/{n}",
        "sa1_src_pass": f"{src_pass}/{n}",
        "gate_pass": f"{gate_pass}/{n}",
        "clip_hs_median": round(statistics.median(clip_hs), 2) if clip_hs else None,
        "clip_score_median": round(statistics.median(clip_scores), 2) if clip_scores else None,
        "src_hs_median": round(statistics.median(src_hs), 2) if src_hs else None,
        "src_score_median": round(statistics.median(src_scores), 2) if src_scores else None,
        "track_summary": track_summary,
        "items": per_item,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--subset", default=str(SIGNBRIDGE / "eval_runs" / "wilor_sts_subset.json"))
    ap.add_argument("--base", default="wilor_sts_base")
    ap.add_argument("--wilor", default="wilor_sts_wilor")
    ap.add_argument("--track", action="store_true", help="Run headless GPU Chrome tracking for both base and wilor before evaluating")
    ap.add_argument("--out", default=str(RESEARCH / "wilor_ab_report.json"))
    args = ap.parse_args()

    sub = json.loads(Path(args.subset).read_text(encoding="utf-8"))["videos"]
    if args.track:
        track_subset(args.base, sub, use_wilor=False)
        track_subset(args.wilor, sub, use_wilor=True)

    flagged_map = {}
    with open(RESEARCH / "flagged_signs.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            flagged_map[r["id"]] = r

    base_res = eval_track_run(args.base, sub, flagged_map)
    wilor_res = eval_track_run(args.wilor, sub, flagged_map)
    rep = {"base": base_res, "wilor": wilor_res}
    Path(args.out).write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

    for tag, r in (("BASE(RTMW)", base_res), ("WILOR", wilor_res)):
        print(f"=== {tag} === built={r['built']}/{len(sub)} gate={r['gate_pass']} sa1_clip={r['sa1_clip_pass']} sa1_src={r['sa1_src_pass']} "
              f"clip_hs_med={r['clip_hs_median']} clip_score_med={r['clip_score_median']} src_hs_med={r['src_hs_median']} sc={r['signcheck_counts']}")


if __name__ == "__main__":
    main()
