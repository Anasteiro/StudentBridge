"""Re-make the arm targets of an existing run with the Phase 3 3D lift (server/lift3d.py), from its raw records.

    python tools/eval/relift.py baseline_track_py            -> eval_runs/baseline_track_py_lift
    python tools/eval/relift.py loop_640_tracked --no-yaw     -> eval_runs/loop_640_tracked_lift_noyaw

No tracking is repeated: the same detections, only the conversion to 3D changes. That isolates the effect of
the lift, which is exactly the experiment Phase 3 needs (depth-only change, same inputs).
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "server"))


def signer_key(item_id, profile):
    """Which signer a clip belongs to: 'signerN' in the name (CERTH), else its top folder (one person's
    recordings, e.g. found/), else the whole run (profile='run')."""
    import re
    if profile != "signer":
        return "all"
    m = re.search(r"signer\d+", item_id)
    if m:
        return m.group(0)
    parts = item_id.replace("\\", "/").split("/")
    return parts[0] if len(parts) > 1 else item_id


def main():
    import run as R
    import metrics
    import lift3d
    import handprior
    from serve import safe_name, atomic_write
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--no-yaw", action="store_true")
    ap.add_argument("--suffix", default="")
    ap.add_argument("--scale", choices=["clip", "frame"], default="clip",
                    help="2D shoulder width: the clip's most frontal (clip) or each frame's own (frame)")
    ap.add_argument("--floor", action="store_true", help="clips without a profile: lengths never below lift3d.PRIOR_LENGTHS")
    ap.add_argument("--depth-smooth", type=int, default=0, help="frames each side for depth-only smoothing (0 = off)")
    ap.add_argument("--cue", choices=["body", "rtmw3d", "both"], default="body",
                    help="depth-sign evidence: MediaPipe's body model (body), RTMW3D-x's depth (rtmw3d, needs a run tracked with --rtmw3d), or both")
    ap.add_argument("--fuse3d", action="store_true", help="also average RTMW3D-x's depth size with the geometric one (needs --rtmw3d tracking)")
    ap.add_argument("--refine", action="store_true", help="then clean the frames as the feeder stores them (datasets.refine_frames), "
                                                         "so a hand prior is measured against what is really stored")
    ap.add_argument("--no-lift", action="store_true", help="keep the run's arms as they are (to test hand priors alone)")
    ap.add_argument("--hand-hold", type=int, default=0, help="handshape prior: running median, frames each side (0 = off)")
    ap.add_argument("--hand-sym", type=float, default=0.0, help="handshape prior: same shape for both hands when the clip's median "
                                                                  "shape distance is at most this (palm lengths; 0 = off)")
    ap.add_argument("--profile", choices=["none", "run", "signer"], default="none",
                    help="bone lengths: per clip (none), pooled over the whole run (run: one signer, e.g. the avatar), "
                         "or pooled per signer id found in the item id (signer: CERTH 'signerN')")
    a = ap.parse_args()
    src = R.RUNS / a.run
    job = json.loads((src / "job.json").read_text(encoding="utf-8"))
    name = a.run + ("_hands" if a.no_lift else "_lift" + ("_noyaw" if a.no_yaw else "") + ("" if a.profile == "none" else "_" + a.profile) + (f"_ds{a.depth_smooth}" if a.depth_smooth else "") + ("_fs" if a.scale == "frame" else "") + ("_floor" if a.floor else "") + ("" if a.cue == "body" else "_" + a.cue) + ("_f3d" if a.fuse3d else "")) + ("_ref" if a.refine else "") + (f"_hh{a.hand_hold}" if a.hand_hold else "") + (f"_hs{a.hand_sym:g}" if a.hand_sym else "") + a.suffix
    dst = R.RUNS / name
    cfg = dict(job["config"], lift=lift3d.VERSION, lift_yaw=not a.no_yaw, lift_profile=a.profile, lift_depth_smooth=a.depth_smooth, lift_scale=a.scale, lift_cue=a.cue, lift_fuse3d=a.fuse3d, lift_off=a.no_lift, refine=a.refine, hand_hold=a.hand_hold, hand_sym=a.hand_sym, relifted_from=a.run)
    old = dst / "job.json"
    if old.exists():
        prev = json.loads(old.read_text(encoding="utf-8"))
        if prev.get("config", {}).get("relifted_from") != a.run:
            raise SystemExit(f"{dst} exists and was not made by relift from {a.run}; not touching it.")
        import shutil
        shutil.rmtree(dst)                        # a derived folder: rebuilt from the original run, which is untouched
    R.write_job(dst, job["kind"], cfg, job["items"])
    infos = {}
    import re as _re
    profiles = {}
    if a.profile != "none":
        groups = {}
        for it in job["items"]:
            p = src / "raw" / safe_name(it["id"])
            if not p.exists():
                continue
            rec = json.loads(p.read_text(encoding="utf-8"))
            if not rec.get("ok") or not rec.get("raws"):
                continue
            key = signer_key(it["id"], a.profile)
            groups.setdefault(key, []).append((rec["raws"], rec.get("width") or rec["size"][0], rec.get("height") or rec["size"][1]))
        profiles = {k: lift3d.signer_lengths(v) for k, v in groups.items()}
    for it in job["items"]:
        p = src / "raw" / safe_name(it["id"])
        if not p.exists():
            continue
        rec = json.loads(p.read_text(encoding="utf-8"))
        if rec.get("ok") and rec.get("raws") and isinstance(rec["raws"][0].get("pose", None), (list, type(None))):
            Wd, Hd = rec.get("width") or (rec.get("size") or [1, 1])[0], rec.get("height") or (rec.get("size") or [1, 1])[1]
            key = signer_key(it["id"], a.profile)
            info = {}
            if not a.no_lift:
                rec["frames"], info = lift3d.apply(rec["frames"], rec["raws"], Wd, Hd, mirrored=True, yaw=not a.no_yaw,
                                               lengths=profiles.get(key), depth_smooth=a.depth_smooth, scale=a.scale,
                                               floor=lift3d.PRIOR_LENGTHS if a.floor else None, cue=a.cue, fuse3d=a.fuse3d)
            if a.refine:
                import datasets
                rec["frames"] = datasets.refine_frames(rec["frames"])
            if a.hand_hold or a.hand_sym:
                rec["frames"], hinfo = handprior.apply(rec["frames"], hold=a.hand_hold, symmetry=a.hand_sym > 0,
                                                       sym_max=a.hand_sym or 0.35)
                info["hands"] = hinfo
            infos[it["id"]] = {k: v for k, v in info.items() if k != "yaw"}
        atomic_write(dst / "raw" / safe_name(it["id"]), json.dumps(rec, separators=(",", ":")).encode())
    (dst / "profiles.json").write_text(json.dumps(profiles, indent=1), encoding="utf-8")
    (dst / "lift_info.json").write_text(json.dumps(infos, ensure_ascii=False, indent=1), encoding="utf-8")
    metrics.summarise(dst)


if __name__ == "__main__":
    main()
