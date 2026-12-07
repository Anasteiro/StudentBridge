"""STS-2 / SA4 pipeline: track Spread the Sign videos via the existing eval/feeder pipeline,
build clips with lift3d + refine_frames + handprior into a NEW overlay folder, and gate every
sign with signcheck + SA1 fidelity (source_video -> avatar AND clip -> avatar) + SA2 handshape.

Never modifies the Spread the Sign source folder and never overwrites server/signs/poses/.

Usage (from signbridge/):
  python tools/sts_pipeline.py --plan server/signs/meta/runs/sts_inventory_plan_*.json --limit 50 --run sts2_trial50
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SERVER = ROOT / "server"
EVAL = HERE / "eval"
for _p in (str(SERVER), str(EVAL), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import datasets  # noqa: E402
import feeder  # noqa: E402
import fidelity as F  # noqa: E402
import handprior  # noqa: E402
import handshape as HS  # noqa: E402
import lemma as LEMMA  # noqa: E402
import lift3d  # noqa: E402
import metrics as M  # noqa: E402
import run as R  # noqa: E402
import signcheck  # noqa: E402
from serve import safe_name  # noqa: E402

STS_SOURCE_LABEL = "Spread the Sign (team-internal)"


def _fold_greek(s: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFD", (s or "").lower().strip())
    return "".join(c for c in t if unicodedata.category(c) != "Mn").replace("ς", "σ")


def load_priority_lemmas(path: str | Path) -> dict[str, int]:
    """Load Tier-0 demo priority lemmas (e.g. demo_spelled_words.json) -> {folded_lemma: count}."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    out: dict[str, int] = {}
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict) and item.get("lemma"):
                k = _fold_greek(str(item["lemma"]))
                out[k] = max(out.get(k, 0), int(item.get("spelled_times") or item.get("count") or 1))
            elif isinstance(item, str) and item.strip():
                out.setdefault(_fold_greek(item), 1)
    elif isinstance(raw, dict):
        for k, v in raw.items():
            out[_fold_greek(str(k))] = int(v or 1)
    return out


def promote_tier0(entries: list[dict], priority_lemmas: dict[str, int]) -> list[dict]:
    """Return a copy of entries with any lemma-matching STS entry promoted to tier 0 (ordered by spelled count)."""
    if not priority_lemmas:
        return list(entries)
    out = []
    for e in entries:
        w = e.get("word") or ""
        forms = [w] + list((e.get("chosen") or {}).get("alt_forms") or [])
        cands: set[str] = set()
        for f in forms:
            fk = _fold_greek(f)
            if not fk:
                continue
            cands.add(fk)
            for lm in LEMMA.lemmas(f):
                cands.add(_fold_greek(lm))
            # Adverb/adjective Greek pair bridge (e.g. ανεξάρτητος <-> ανεξάρτητα, απλώς <-> απλά)
            if fk.endswith("οσ") and len(fk) >= 5:
                cands.add(fk[:-2] + "α")
                cands.add(fk[:-2] + "ωσ")
            elif fk.endswith("ωσ") and len(fk) >= 5:
                cands.add(fk[:-2] + "α")
                cands.add(fk[:-2] + "οσ")
        hits = [priority_lemmas[c] for c in cands if c in priority_lemmas]
        if hits:
            e2 = dict(e)
            e2["tier"] = 0
            e2["tier0_count"] = max(hits)
            out.append(e2)
        else:
            out.append(e)
    return out


def make_sign_id(entry: dict) -> str:
    """Reuse existing id for quarantine replacements / unrecorded fills, else deterministic sts-<slug>."""
    ex = entry.get("existing")
    if ex and entry["action"] in ("replace_quarantined", "fill_unrecorded"):
        return ex["id"]
    base = feeder.slug(entry["word"])
    return base if base.startswith("g-") else f"sts-{base}"


ALL_IMPORT_ACTIONS = {
    "replace_quarantined",
    "fill_unrecorded",
    "import_single_greek",
    "import_multi_word",
    "import_number",
    "import_english_or_latin",
    "import_mixed_script",
    "import_other",
}


def select_batch(plan: dict, limit: int = 50, *, include_multi_word: bool = False,
                 include_english: bool = False, all_actions: bool = False,
                 stratified: bool = True, offset: int = 0,
                 priority_lemmas: dict[str, int] | None = None) -> list[dict]:
    """Pick actionable entries from an STS-1 inventory plan in priority order (Tier 0 -> 1 -> 2 -> 3)."""
    if all_actions:
        allowed_actions = set(ALL_IMPORT_ACTIONS)
    else:
        allowed_actions = {"replace_quarantined", "fill_unrecorded", "import_single_greek", "import_number", "import_other"}
        if include_multi_word:
            allowed_actions |= {"import_multi_word", "import_mixed_script"}
        if include_english:
            allowed_actions.add("import_english_or_latin")

    # Never include keep_existing or exclude_sentence (Προτάσεις)
    pool = [e for e in plan["entries"] if e["action"] in allowed_actions]
    if priority_lemmas:
        pool = promote_tier0(pool, priority_lemmas)
    # Stable priority order: Tier 0 (highest spelled_times first) -> Tier 1 -> Tier 2 -> Tier 3
    pool.sort(key=lambda e: (int(e.get("tier", 9)), -int(e.get("tier0_count", 0))))

    if offset > 0:
        pool = pool[offset:]

    if limit <= 0 or limit >= len(pool):
        return pool
    if not stratified:
        return pool[:limit]

    # For STS-2 (50 videos): include Tier 1 priority signs first, then balanced sample across key categories
    tier1 = [e for e in pool if e["tier"] == 1]
    picked = list(tier1[: min(20, limit)])
    picked_keys = {e["key"] for e in picked}
    rem = [e for e in pool if e["key"] not in picked_keys]

    by_cat: dict[str, list[dict]] = collections.defaultdict(list)
    for e in rem:
        by_cat[e["chosen"]["category"]].append(e)
    cats = list(by_cat.keys())
    idx = 0
    while len(picked) < limit and cats:
        cat = cats[idx % len(cats)]
        if by_cat[cat]:
            picked.append(by_cat[cat].pop(0))
            idx += 1
        else:
            cats.remove(cat)
    return picked[:limit]


def build_track_items(batch: list[dict], sts_root: Path, *, check_exists: bool = True) -> tuple[list[dict], dict[str, dict]]:
    """Build deterministic unique track items and id -> entry map."""
    track_items = []
    entry_by_id: dict[str, dict] = {}
    for e in batch:
        sid = make_sign_id(e)
        if sid in entry_by_id:
            n = 2
            while f"{sid}-{n}" in entry_by_id:
                n += 1
            sid = f"{sid}-{n}"
        vpath = (sts_root / e["chosen"]["rel_path"]).resolve()
        if check_exists and not vpath.is_file():
            continue
        track_items.append({
            "id": sid,
            "path": str(vpath),
            "category": e["chosen"]["category"],
            "word": e["word"],
            "tier": int(e.get("tier", 3)),
            "action": e.get("action", ""),
        })
        entry_by_id[sid] = e
    return track_items, entry_by_id


def count_completed_tracks(track_dir: Path, track_items: list[dict]) -> int:
    raw_dir = track_dir / "raw"
    return sum(1 for it in track_items if (raw_dir / safe_name(it["id"])).exists())


def write_chunk_job(run_dir: Path, kind: str, config: dict, items: list[dict]) -> None:
    """Write/replace job.json for the current chunk while preserving raw/ outputs and manifest.json."""
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "raw").mkdir(parents=True, exist_ok=True)
    job = {"kind": kind, "config": config, "items": items}
    (run_dir / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    man = run_dir / "manifest.json"
    if not man.exists():
        man.write_text(
            json.dumps({"kind": kind, "config": config, "items": len(items), "environment": R.environment()},
                       ensure_ascii=False, indent=1),
            encoding="utf-8",
        )


def run_chunked_tracking(
    track_dir: Path,
    track_items: list[dict],
    track_cfg: dict,
    *,
    chunk_size: int = 50,
    chunk_timeout: int = 1800,
    use_gpu: bool = True,
    min_vram_mb: int = 4096,
    runner=None,
    vram_checker=None,
) -> dict:
    """Run resumable, chunked tracking across track_items, skipping any id already present in track_dir/raw/.

    Restarts Chrome cleanly between chunks (preventing long-run WebGPU memory leaks), checks GPU VRAM
    before every chunk, and logs progress after each chunk.
    """
    if runner is None:
        runner = run_chrome_eval
    if vram_checker is None:
        vram_checker = wait_for_gpu_vram

    track_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = track_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    (track_dir / "plan_items.json").write_text(
        json.dumps({"config": track_cfg, "total": len(track_items), "items": track_items}, ensure_ascii=False, indent=1),
        encoding="utf-8",
    )

    chunk_size = max(1, int(chunk_size or len(track_items) or 1))
    total = len(track_items)
    initial_done = count_completed_tracks(track_dir, track_items)
    t_start = time.time()
    chunks_run = 0
    zero_progress_streak = 0
    errors_log = track_dir / "errors.jsonl"

    def _write_progress(cur_done: int, cur_tier: int | None = None, status: str = "running") -> dict:
        elapsed = time.time() - t_start
        newly_done = max(0, cur_done - initial_done)
        spv = (elapsed / newly_done) if newly_done > 0 else None
        rem = max(0, total - cur_done)
        eta_h = round((rem * spv) / 3600.0, 2) if spv is not None else None
        prog = {
            "updated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "status": status,
            "total": total,
            "done": cur_done,
            "remaining": rem,
            "initial_done": initial_done,
            "newly_done": newly_done,
            "chunks_run": chunks_run,
            "elapsed_s": round(elapsed, 1),
            "sec_per_video": round(spv, 2) if spv is not None else None,
            "eta_hours": eta_h,
            "current_tier": cur_tier,
        }
        (track_dir / "progress.json").write_text(json.dumps(prog, ensure_ascii=False, indent=1), encoding="utf-8")
        return prog

    print(f"[sts-track] Queue: {total} videos ({initial_done} already tracked, {total - initial_done} remaining), chunk={chunk_size}", flush=True)
    _write_progress(initial_done, status="running")

    while True:
        pending = [it for it in track_items if not (raw_dir / safe_name(it["id"])).exists()]
        if not pending:
            break
        cur_batch = pending[:chunk_size]
        cur_tier = cur_batch[0].get("tier")
        done_before = total - len(pending)

        if use_gpu:
            free_mb = vram_checker(min_vram_mb)
            if free_mb is not None:
                print(f"  [gpu] free VRAM before chunk {chunks_run + 1}: {free_mb} MB", flush=True)

        write_chunk_job(track_dir, "track", track_cfg, cur_batch)
        chunks_run += 1
        print(
            f"[sts-track] Chunk {chunks_run}: items {done_before + 1}..{done_before + len(cur_batch)} / {total} "
            f"(tier={cur_tier}, first={cur_batch[0]['id']})",
            flush=True,
        )
        try:
            if runner is run_chrome_eval:
                runner(track_dir, "track", len(cur_batch), use_gpu=use_gpu, timeout_s=chunk_timeout, min_vram_mb=0)
            else:
                runner(track_dir, "track", len(cur_batch), use_gpu=use_gpu, timeout_s=chunk_timeout)
        except (SystemExit, Exception) as exc:
            err_rec = {
                "time": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                "chunk": chunks_run,
                "first_id": cur_batch[0]["id"],
                "error": str(exc)[:300],
            }
            with errors_log.open("a", encoding="utf-8") as ef:
                ef.write(json.dumps(err_rec, ensure_ascii=False) + "\n")
            print(f"  [sts-track] Chunk {chunks_run} interrupted: {exc}", flush=True)

        done_after = count_completed_tracks(track_dir, track_items)
        if done_after == done_before:
            zero_progress_streak += 1
            if zero_progress_streak >= 2:
                # Mark the stuck head video as failed so a single corrupt mp4 cannot block the remaining thousands
                bad = cur_batch[0]
                bp = raw_dir / safe_name(bad["id"])
                bp.write_text(
                    json.dumps({"ok": False, "id": bad["id"], "error": "skipped_after_repeated_chunk_stall"}, ensure_ascii=False),
                    encoding="utf-8",
                )
                print(f"  [sts-track] Skipping stuck video after 2 failed attempts: {bad['id']} ({bad['word']})", flush=True)
                zero_progress_streak = 0
                done_after = count_completed_tracks(track_dir, track_items)
        else:
            zero_progress_streak = 0

        prog = _write_progress(done_after, cur_tier=cur_tier, status="running")
        if prog["sec_per_video"] is not None:
            print(
                f"[sts-track] Progress: {done_after}/{total} ({100.0 * done_after / max(total, 1):.1f}%) | "
                f"{prog['sec_per_video']} s/video | ETA {prog['eta_hours']} h",
                flush=True,
            )

    final_done = count_completed_tracks(track_dir, track_items)
    return _write_progress(final_done, status="done")


def wait_for_gpu_vram(min_free_mb: int = 4096, max_wait_s: int = 300) -> int | None:
    """Check nvidia-smi free VRAM before launching a GPU-heavy tracking job; wait if below min_free_mb."""
    t0 = time.time()
    while True:
        try:
            r = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=10,
            )
            if r.returncode != 0 or not r.stdout.strip():
                return None
            free_mb = int(r.stdout.strip().splitlines()[0].strip())
        except Exception:
            return None
        if free_mb >= min_free_mb:
            return free_mb
        if time.time() - t0 >= max_wait_s:
            print(f"  [gpu] WARNING: free VRAM {free_mb} MB < {min_free_mb} MB after {max_wait_s}s wait", flush=True)
            return free_mb
        print(f"  [gpu] free VRAM {free_mb} MB < {min_free_mb} MB — waiting 10s...", flush=True)
        time.sleep(10)


def run_chrome_eval(run_dir: Path, kind: str, total: int, *, use_gpu: bool = True,
                    chrome_exe: str = "", timeout_s: int = 7200, min_vram_mb: int = 4096,
                    wilor: bool = False) -> float:
    """Drive web/eval.html in headless Chrome for a track or rig job. Returns elapsed seconds."""
    left = R.remaining(run_dir)
    if left == 0:
        return 0.0
    if use_gpu and min_vram_mb > 0:
        free_mb = wait_for_gpu_vram(min_vram_mb)
        if free_mb is not None:
            print(f"  [gpu] nvidia-smi free VRAM: {free_mb} MB", flush=True)
    port = R.free_port()
    srv = R.serve(run_dir, port, wilor=wilor)
    url = f"http://127.0.0.1:{port}/eval.html"
    exe = chrome_exe or F.find_chrome()
    import shutil
    import tempfile
    cache_dir = run_dir / f"chrome-{kind}-cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    # Fresh temp user-data-dir per chunk prevents Windows SingletonLock stalls and dirty-exit WebGPU->CPU fallback,
    # while --disk-cache-dir keeps MediaPipe model assets cached on disk across chunks.
    prof = Path(tempfile.mkdtemp(prefix=f"sb_chrome_{kind}_"))
    gl_flags = (
        ["--use-gl=angle", "--use-angle=d3d11", "--enable-unsafe-webgpu", "--ignore-gpu-blocklist"]
        if use_gpu
        else ["--disable-gpu", "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
    )
    cmd = [
        exe,
        "--headless=new",
        f"--user-data-dir={prof}",
        f"--disk-cache-dir={cache_dir}",
        *gl_flags,
        "--disable-background-timer-throttling",
        "--disable-backgrounding-occluded-windows",
        "--disable-renderer-backgrounding",
        "--no-first-run",
        "--no-default-browser-check",
        "--autoplay-policy=no-user-gesture-required",
        url,
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    last_left = left
    stall_t = t0
    try:
        while True:
            cur = R.remaining(run_dir)
            if cur != last_left:
                done = total - cur
                elapsed = time.time() - t0
                rate = done / max(elapsed, 0.1)
                eta = cur / max(rate, 1e-6)
                print(f"  [{kind}] {done}/{total} ({elapsed / max(done, 1):.2f} s/item, ETA {eta:.0f}s)", flush=True)
                last_left = cur
                stall_t = time.time()
            if cur == 0:
                break
            if time.time() - t0 > timeout_s:
                raise SystemExit(f"{kind} timeout after {timeout_s}s ({cur} left)")
            if time.time() - stall_t > 180:
                raise SystemExit(f"{kind} stalled for 180s ({cur} left)")
            if proc.poll() is not None and cur > 0:
                raise SystemExit(f"Chrome exited early ({proc.returncode}) with {cur} left")
            time.sleep(2.0)
    finally:
        if os.name == "nt":
            try:
                subprocess.run(
                    ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                )
            except Exception:
                proc.kill()
        else:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()
        try:
            proc.wait(timeout=5)
        except Exception:
            pass
        time.sleep(0.5)
        shutil.rmtree(prof, ignore_errors=True)
        srv.should_exit = True
    return time.time() - t0


def build_clip_from_track(rec: dict, entry: dict, sign_id: str, *, use_lift: bool = True,
                          use_handprior: bool = True, hand_hold: int = 1, hand_sym: bool = True) -> tuple[dict | None, dict]:
    """Apply SignBridge pose post-processing (trim -> lift3d -> refine arms + non-overshooting hand smooth -> handprior)."""
    frames = rec.get("frames") or []
    flags = rec.get("flags") or []
    raws = rec.get("raws") or []
    W = float(rec.get("width") or 1)
    H = float(rec.get("height") or 1)
    if not frames or not any(flags):
        return None, {"error": "no_hands_detected"}

    # Exact feeder.js trim()
    a0 = flags.index(True)
    b0 = len(flags) - 1 - flags[::-1].index(True)
    a = max(0, a0 - 3)
    b = min(len(frames) - 1, b0 + 3)
    kept_frames = frames[a: b + 1]
    kept_raws = raws[a: b + 1]
    if len(kept_frames) < 4:
        return None, {"error": "too_few_hand_frames"}

    # 3D arm lift from raw keypoints (same call as feeder.lift_arms)
    arm_info = {"method": "video-2d"}
    if use_lift and len(kept_raws) == len(kept_frames):
        lifted, info = lift3d.apply(
            kept_frames, kept_raws, W, H, mirrored=True, yaw=False, depth_smooth=2, floor=lift3d.PRIOR_LENGTHS
        )
        if info.get("ok"):
            kept_frames = lifted
            arm_info = {"method": lift3d.VERSION, "L_upper": info.get("L_upper"), "L_fore": info.get("L_fore")}

    # Idle trim + Savitzky-Golay on arms/bones; for 3D hands (h) use gap-fill + non-overshooting 1-2-1 blend
    # (negative-weight Savitzky-Golay on 63 XYZ coords warped rigid palms by ~11 deg).
    kept_frames = datasets.trim_idle(kept_frames)
    if len(kept_frames) >= 3:
        smooth_h = {}
        for side in ("Right", "Left"):
            seq = [(f.get("h") or {}).get(side) if len((f.get("h") or {}).get(side) or []) == 63 else None for f in kept_frames]
            seq = datasets._fill(seq, max_gap=4)
            blended = list(seq)
            for i in range(1, len(seq) - 1):
                if seq[i] is not None and seq[i - 1] is not None and seq[i + 1] is not None:
                    blended[i] = [(p + 2.0 * q + r) * 0.25 for p, q, r in zip(seq[i - 1], seq[i], seq[i + 1])]
            smooth_h[side] = blended
        kept_frames = datasets.refine_frames(kept_frames)
        for i, fr in enumerate(kept_frames):
            h_new = {}
            for side in ("Right", "Left"):
                if smooth_h[side][i] is not None:
                    h_new[side] = [round(float(x), 4) for x in smooth_h[side][i]]
            if h_new:
                fr["h"] = h_new
            else:
                fr.pop("h", None)

    # Handshape priors (3-frame directional median + strict Battison symmetry + rigid anatomical bone lengths + joint bounds)
    hp_info = None
    if use_handprior and len(kept_frames) >= 3:
        kept_frames, hp_info = handprior.apply(
            kept_frames, hold=hand_hold, symmetry=hand_sym, sym_max=0.20, rigid=True, clamp_joints=True
        )

    # Prune sparse resting-hand tracker flickers (e.g. lap hand entering frame for 1-3 frames on a 1-handed sign)
    idle_sides = []
    n_k = len(kept_frames)
    if n_k >= 8:
        h_counts = {s: sum(1 for fr in kept_frames if (fr.get("h") or {}).get(s)) for s in ("Right", "Left")}
        for s in ("Right", "Left"):
            other = "Left" if s == "Right" else "Right"
            if h_counts[other] >= max(4, int(0.4 * n_k)) and h_counts[s] < max(5, int(0.15 * n_k)):
                idle_sides.append(s)
                for fr in kept_frames:
                    if fr.get("h") and s in fr["h"]:
                        fr["h"] = {k: v for k, v in fr["h"].items() if k != s}
                    if fr.get("a") and s in fr["a"]:
                        fr["a"] = {k: v for k, v in fr["a"].items() if k != s}

    gloss = entry["word"].upper()
    words = [entry["word"]] + list(entry["chosen"].get("alt_forms") or [])
    clip = {
        "id": sign_id,
        "gloss": gloss,
        "words": words,
        "fps": 25,
        "frames": kept_frames,
        "source": STS_SOURCE_LABEL,
        "category": entry["chosen"]["category"],
        "original_file": entry["chosen"]["rel_path"],
        "tracker": rec.get("tracker", "mediapipe"),
        "arm_model": arm_info,
        "handprior": hp_info,
        "created": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    if idle_sides:
        clip["idle"] = idle_sides
    return clip, {"trimmed_frames": len(kept_frames), "src_frames": len(frames), "raw_span": (a, b + 1)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="STS-2/SA4 Spread the Sign tracking + accuracy gate pipeline.")
    ap.add_argument("--plan", required=True, help="STS-1 inventory plan JSON")
    ap.add_argument("--run", default="sts2_trial50", help="Run name under eval_runs/")
    ap.add_argument("--limit", type=int, default=50, help="Number of videos to process (0 = all)")
    ap.add_argument("--offset", type=int, default=0, help="Skip the first N prioritized entries")
    ap.add_argument("--chunk", type=int, default=50, help="Videos per resumable Chrome tracking chunk (0 = single job)")
    ap.add_argument("--chunk-timeout", type=int, default=1800, help="Per-chunk timeout in seconds (default 1800)")
    ap.add_argument("--min-vram-mb", type=int, default=4096, help="Minimum free GPU VRAM (MB) required before each chunk")
    ap.add_argument("--track-only", action="store_true", help="Only run tracking (skip clip build, rig replay, and accuracy gate)")
    ap.add_argument("--no-stratified", action="store_true", help="Take strict priority order (Tier 1 -> 2 -> 3) instead of stratified sample")
    ap.add_argument("--include-multi-word", action="store_true")
    ap.add_argument("--include-english", action="store_true")
    ap.add_argument("--all-actions", action="store_true", help="Include all actionable STS entries (all tiers incl. multi-word; excludes Προτάσεις and keep_existing)")
    ap.add_argument("--priority-lemmas", default="", help="JSON list of Tier-0 priority lemmas (e.g. demo_spelled_words.json) placed before Tier 1")
    ap.add_argument("--rtmw", action="store_true", default=True, help="Enable RTMW-x whole-body tracking (default on)")
    ap.add_argument("--no-rtmw", dest="rtmw", action="store_false")
    ap.add_argument("--no-gpu", action="store_true", help="Use SwiftShader instead of D3D11 GPU in headless Chrome")
    ap.add_argument("--from-track", default="", help="Reuse an existing eval_runs/<name> track folder without re-tracking")
    ap.add_argument("--overlay-dir", default="", help="New overlay folder for built clips (defaults to server/signs/poses_<run>)")
    a = ap.parse_args(argv)

    plan = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    sts_root = Path(plan["sts_dir"])
    prio = load_priority_lemmas(a.priority_lemmas) if a.priority_lemmas else None
    batch = select_batch(
        plan,
        a.limit,
        include_multi_word=a.include_multi_word,
        include_english=a.include_english,
        all_actions=a.all_actions,
        stratified=not a.no_stratified,
        offset=a.offset,
        priority_lemmas=prio,
    )
    if not batch:
        raise SystemExit("No videos selected from plan.")

    # 1. Track videos through production eval.html (same tracker as feeder.js), or reuse --from-track
    track_dir = R.RUNS / (a.from_track if a.from_track else f"{a.run}_track")
    track_items, entry_by_id = build_track_items(batch, sts_root)

    if a.from_track:
        print(f"Step 1/3: Reusing existing track run -> {track_dir}", flush=True)
        track_wall = 0.0
        ms_p = track_dir / "metrics" / "summary.json"
        track_summary = json.loads(ms_p.read_text(encoding="utf-8")) if ms_p.exists() else {}
    else:
        track_cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": True, "rtmw": a.rtmw, "wilor": False}
        if a.chunk > 0 and (a.track_only or len(track_items) > a.chunk):
            print(f"Step 1/3: Chunked tracking {len(track_items)} STS videos (chunk={a.chunk}, rtmw={a.rtmw}, gpu={not a.no_gpu}) -> {track_dir}", flush=True)
            prog = run_chunked_tracking(
                track_dir,
                track_items,
                track_cfg,
                chunk_size=a.chunk,
                chunk_timeout=a.chunk_timeout,
                use_gpu=not a.no_gpu,
                min_vram_mb=a.min_vram_mb,
            )
            track_wall = float(prog.get("elapsed_s") or 0.0)
            if a.track_only:
                print(
                    f"\n=== {a.run} TRACK-ONLY DONE: {prog['done']}/{prog['total']} tracked "
                    f"(newly_done={prog['newly_done']}, wall={prog['elapsed_s']}s, {prog['sec_per_video']} s/video) ===",
                    flush=True,
                )
                return 0
            # Write full job.json before summarise so metrics covers all items
            write_chunk_job(track_dir, "track", track_cfg, track_items)
            track_summary = M.summarise(track_dir)
        else:
            R.write_job(track_dir, "track", track_cfg, track_items)
            print(f"Step 1/3: Tracking {len(track_items)} STS videos (rtmw={a.rtmw}, gpu={not a.no_gpu}) -> {track_dir}", flush=True)
            track_wall = run_chrome_eval(track_dir, "track", len(track_items), use_gpu=not a.no_gpu, timeout_s=a.chunk_timeout)
            if a.track_only:
                print(f"\n=== {a.run} TRACK-ONLY DONE: {len(track_items)} items (wall={round(track_wall, 1)}s) ===", flush=True)
                return 0
            track_summary = M.summarise(track_dir)

    # 2. Build clips into NEW overlay folder + run signcheck
    overlay = Path(a.overlay_dir) if a.overlay_dir else (SERVER / "signs" / f"poses_{a.run}")
    overlay.mkdir(parents=True, exist_ok=True)
    built_clips = {}
    signcheck_results = {}
    track_times_ms = []
    build_errors = {}

    for it in track_items:
        sid = it["id"]
        rp = track_dir / "raw" / safe_name(sid)
        if not rp.exists():
            build_errors[sid] = "missing_track_output"
            continue
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if rec.get("wall_ms"):
            track_times_ms.append(float(rec["wall_ms"]))
        if not rec.get("ok"):
            build_errors[sid] = rec.get("error", "track_failed")[:160]
            continue
        clip, binfo = build_clip_from_track(rec, entry_by_id[sid], sid)
        if clip is None:
            build_errors[sid] = binfo.get("error", "build_failed")
            continue
        cp = overlay / f"{sid}.json"
        cp.write_text(json.dumps(clip, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        sc = signcheck.check_pose(clip)
        signcheck_results[sid] = sc
        built_clips[sid] = {"clip_path": cp, "clip": clip, "rec": rec, "binfo": binfo, "entry": entry_by_id[sid]}

    # 3. Replay all built clips on SignAvatar (default.vrm) + run SA1 fidelity (source->avatar & clip->avatar) + SA2 handshape
    rig_dir = R.RUNS / f"{a.run}_rig"
    av = SERVER / "signs" / "avatars" / "default.vrm"
    share = ROOT / "web" / "eval_avatar"
    share.mkdir(exist_ok=True)
    if not (share / av.name).exists():
        import shutil
        shutil.copyfile(av, share / av.name)
    rig_items = [{"id": sid, "clip": str(d["clip_path"].resolve()), "source_kind": "sts"} for sid, d in sorted(built_clips.items())]
    rig_cfg = {"fps": 25, "max_sec": 12, "mirror": False, "face": True,
               "avatar": f"/web/eval_avatar/{av.name}", "avatar_file": str(av.resolve()), "library": str(overlay.resolve())}
    R.write_job(rig_dir, "rig", rig_cfg, rig_items)
    print(f"Step 2/3: Replaying {len(rig_items)} built STS clips on SignAvatar -> {rig_dir}", flush=True)
    rig_wall = run_chrome_eval(rig_dir, "rig", len(rig_items), use_gpu=False)

    print("Step 3/3: Evaluating signcheck + SA1 fidelity + SA2 handshape gate...", flush=True)
    per_sign = []
    sc_counts = collections.Counter()
    sa1_clip_pass = 0
    sa1_src_pass = 0
    sa2_clip_agree = 0
    sa2_src_agree = 0
    gate_pass = 0
    gate_fail_reasons = collections.Counter()

    for sid, d in sorted(built_clips.items()):
        sc = signcheck_results[sid]
        sc_counts[sc["verdict"]] += 1
        rp = rig_dir / "raw" / safe_name(sid)
        if not rp.exists():
            continue
        rig_rec = json.loads(rp.read_text(encoding="utf-8"))
        if not rig_rec.get("ok"):
            continue
        clip = d["clip"]
        rec = d["rec"]
        av_seq = F.from_rig_run(rig_rec["prod"], clip=clip)
        clip_seq = F.from_clip(clip)
        raw_seq = F.from_raws(rec.get("raws") or [], rec.get("width") or 1, rec.get("height") or 1, mirrored=True, trim=True)

        f_clip = F.compare_sequences(clip_seq, av_seq)
        f_src = F.compare_sequences(raw_seq, av_seq) if raw_seq else {"ok": False, "passed": False, "fidelity_score": 0.0, "fail_reasons": ["no_raw"]}
        hs_clip = HS.check_handshapes(clip_seq, av_seq)
        hs_src = HS.check_handshapes(raw_seq, av_seq) if raw_seq else {"ok": False, "flagged": True}

        if f_clip.get("passed"):
            sa1_clip_pass += 1
        if f_src.get("passed"):
            sa1_src_pass += 1
        if not hs_clip.get("flagged"):
            sa2_clip_agree += 1
        if not hs_src.get("flagged"):
            sa2_src_agree += 1

        # Combined accuracy gate: signcheck ok/warn (not broken) AND SA1 source->avatar pass AND SA2 hold agreement
        reasons = []
        if sc["verdict"] == "broken":
            reasons.append("signcheck_broken:" + ";".join(sc["reasons"]))
        if not f_clip.get("passed"):
            reasons.append("sa1_clip:" + ";".join(f_clip.get("fail_reasons") or []))
        if not f_src.get("passed"):
            reasons.append("sa1_src:" + ";".join(f_src.get("fail_reasons") or []))
        if hs_clip.get("flagged"):
            reasons.append("sa2_clip_disagree")
        if hs_src.get("flagged"):
            reasons.append("sa2_src_disagree")

        passed_all = (sc["verdict"] != "broken") and bool(f_clip.get("passed")) and bool(f_src.get("passed")) and (not hs_clip.get("flagged"))
        if passed_all:
            gate_pass += 1
        else:
            for r in reasons:
                gate_fail_reasons[r.split(":", 1)[0]] += 1

        per_sign.append({
            "id": sid,
            "word": d["entry"]["word"],
            "category": d["entry"]["category"] if "category" in d["entry"] else d["entry"]["chosen"]["category"],
            "file": d["entry"]["chosen"]["rel_path"],
            "tracker": rec.get("tracker"),
            "track_ms": rec.get("wall_ms"),
            "frames": len(clip["frames"]),
            "signcheck": sc["verdict"],
            "signcheck_reasons": sc["reasons"],
            "sa1_clip_pass": f_clip.get("passed"),
            "sa1_clip_score": f_clip.get("fidelity_score"),
            "sa1_clip_wrist": f_clip.get("wrist_path_err"),
            "sa1_clip_palm": f_clip.get("palm_orient_deg"),
            "sa1_clip_hs": f_clip.get("handshape_deg"),
            "sa1_src_pass": f_src.get("passed"),
            "sa1_src_score": f_src.get("fidelity_score"),
            "sa1_src_wrist": f_src.get("wrist_path_err"),
            "sa1_src_palm": f_src.get("palm_orient_deg"),
            "sa1_src_hs": f_src.get("handshape_deg"),
            "sa2_clip_flagged": hs_clip.get("flagged"),
            "sa2_src_flagged": hs_src.get("flagged"),
            "gate_passed": passed_all,
            "gate_reasons": reasons,
        })

    n_built = len(per_sign)
    sec_per_video = (sum(track_times_ms) / 1000.0 / len(track_times_ms)) if track_times_ms else 0.0
    report = {
        "generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "run": a.run,
        "overlay_dir": str(overlay),
        "selected": len(track_items),
        "built": n_built,
        "build_errors": build_errors,
        "track_wall_s": round(track_wall, 1),
        "rig_wall_s": round(rig_wall, 1),
        "sec_per_video_mean": round(sec_per_video, 2),
        "sec_per_video_median": round(statistics.median(track_times_ms) / 1000.0, 2) if track_times_ms else 0.0,
        "signcheck": dict(sc_counts),
        "signcheck_not_broken_pct": round(100.0 * (n_built - sc_counts["broken"]) / max(n_built, 1), 1),
        "signcheck_ok_pct": round(100.0 * sc_counts["ok"] / max(n_built, 1), 1),
        "sa1_clip_pass": sa1_clip_pass,
        "sa1_clip_pass_pct": round(100.0 * sa1_clip_pass / max(n_built, 1), 1),
        "sa1_src_pass": sa1_src_pass,
        "sa1_src_pass_pct": round(100.0 * sa1_src_pass / max(n_built, 1), 1),
        "sa2_clip_agree": sa2_clip_agree,
        "sa2_clip_agree_pct": round(100.0 * sa2_clip_agree / max(n_built, 1), 1),
        "sa2_src_agree": sa2_src_agree,
        "sa2_src_agree_pct": round(100.0 * sa2_src_agree / max(n_built, 1), 1),
        "gate_pass": gate_pass,
        "gate_pass_pct": round(100.0 * gate_pass / max(n_built, 1), 1),
        "gate_fail_reasons": dict(gate_fail_reasons.most_common()),
        "medians": {
            "sa1_clip_score": round(statistics.median(r["sa1_clip_score"] for r in per_sign), 2) if per_sign else 0,
            "sa1_src_score": round(statistics.median(r["sa1_src_score"] for r in per_sign), 2) if per_sign else 0,
            "sa1_src_wrist": round(statistics.median(r["sa1_src_wrist"] for r in per_sign if r["sa1_src_wrist"] is not None), 4) if per_sign else 0,
            "sa1_src_palm": round(statistics.median(r["sa1_src_palm"] for r in per_sign if r["sa1_src_palm"] is not None), 2) if per_sign else 0,
            "sa1_src_hs": round(statistics.median(r["sa1_src_hs"] for r in per_sign if r["sa1_src_hs"] is not None), 2) if per_sign else 0,
        },
        "track_stage_a": track_summary.get("metrics", {}),
        "items": per_sign,
    }
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_p = SERVER / "signs" / "meta" / "runs" / f"{a.run}_report_{ts}.json"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")

    print(f"\n=== {a.run} SUMMARY ({n_built}/{len(track_items)} built) ===")
    print(f"Speed:      mean {report['sec_per_video_mean']} s/video, median {report['sec_per_video_median']} s/video (wall {report['track_wall_s']} s)")
    print(f"signcheck:  {report['signcheck']} (ok={report['signcheck_ok_pct']}%, not-broken={report['signcheck_not_broken_pct']}%)")
    print(f"SA1 clip:   {sa1_clip_pass}/{n_built} ({report['sa1_clip_pass_pct']}%) median score {report['medians']['sa1_clip_score']}")
    print(f"SA1 source: {sa1_src_pass}/{n_built} ({report['sa1_src_pass_pct']}%) median score {report['medians']['sa1_src_score']} "
          f"(wrist {report['medians']['sa1_src_wrist']} sw, palm {report['medians']['sa1_src_palm']} deg, hs {report['medians']['sa1_src_hs']} deg)")
    print(f"SA2 hold:   clip {sa2_clip_agree}/{n_built} ({report['sa2_clip_agree_pct']}%), source {sa2_src_agree}/{n_built} ({report['sa2_src_agree_pct']}%)")
    print(f"Full gate:  {gate_pass}/{n_built} ({report['gate_pass_pct']}%) | fail reasons: {report['gate_fail_reasons']}")
    print(f"Report:     {out_p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
