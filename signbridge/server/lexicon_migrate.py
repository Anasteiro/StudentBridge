"""Build lexicon.json from a library that has none (Phase 1 migration). Reads only; tools/migrate_lexicon.py writes.

Rules, applied to the files exactly as they are:
  * every sign (library.json + lecture plan) that has a recording poses/<id>.json gets version 1 = that file,
    status "unreviewed", active - so everything that played before still plays;
  * a sign recorded only as a video clip (clips/<id>.mp4/.webm/.gif) gets that clip as version 1, the same way;
  * signs without a recording get a record with no versions (they are spelled, as before);
  * recordings no sign points to are listed under "orphans" with their facts and, where Phase 0 found one,
    their recovery candidate - but they are NOT attached to any sign (recovery stays a separate step);
  * every provenance fact says whether it was recorded (read from the file), inferred (a stated rule) or is
    unknown. Nothing is invented: a fact that is not in the data stays unknown.
  * linguistic status is "unverified" for every version.
"""
import json
import re
from pathlib import Path

import lexicon as L

CLIP_EXTS = (".mp4", ".webm", ".gif")
CERTH = re.compile(r"(health|police|kep)\d*_signer\d+_rep\d+", re.I)
VIDEO_EXT = re.compile(r"\.(mp4|webm|mov|mkv|avi|m4v)$", re.I)

LICENCES = {
    "signavatars-dictasign": {
        "name": "SignAvatars data (Dicta-Sign subset)", "terms": "non-commercial research",
        "basis": "recorded in the recordings' 'dataset' field ('non-commercial research')",
        "commercial": False, "redistribute_derived": "ask the dataset owners",
        "see": "https://github.com/ZhengdiYu/SignAvatars",
    },
    "spread-the-sign": {
        "name": "Spread the Sign (Greek videos)", "terms": "no reuse licence: team-internal only",
        "basis": "recorded in the recordings' 'source' field ('Spread the Sign (team-internal)')",
        "commercial": False, "redistribute_derived": False, "see": "https://www.spreadthesign.com",
    },
    "certh-gsl": {
        "name": "CERTH GSL dataset", "terms": None,
        "basis": "inferred from the take folder names; the terms were not checked",
        "commercial": None, "redistribute_derived": None, "see": "https://zenodo.org/record/3941811",
    },
}


def _f(pose, key, label=None):
    """A recorded fact from the pose file, or unknown."""
    v = pose.get(key)
    if v is None or v == "" or v == []:
        return L.fact(None, "unknown")
    return L.fact(v, "recorded", f"pose file field '{label or key}'")


def provenance_of(pose: dict, file_name: str) -> dict:
    src = str(pose.get("source") or "")
    prov = {"source_ref": _f(pose, "source"), "video": _f(pose, "video"), "created": _f(pose, "created"),
            "hamnosys": _f(pose, "hamnosys"), "dataset_text": _f(pose, "dataset"),
            "recovered_from": _f(pose, "recovered_from"), "importer_version": _f(pose, "importer"),
            "tracker": _f(pose, "tracker")}
    if file_name.startswith("letter-"):
        kind = L.fact("fingerspelling-letter", "inferred", "file name letter-*")
    elif pose.get("recovered_from"):
        kind = L.fact("recovered-copy", "recorded", "pose file field 'recovered_from'")
    elif src.startswith("dictasign:"):
        kind = L.fact("dictasign-import", "inferred", "source starts with 'dictasign:'")
    elif src.startswith("Spread the Sign"):
        kind = L.fact("sts-import", "recorded", "pose file field 'source' = Spread the Sign (team-internal)")
    elif src.startswith("dataset:"):
        kind = L.fact("feeder", "inferred", "source starts with 'dataset:' (written by the feeder)")
    elif src == "webcam":
        kind = L.fact("recorder-webcam", "recorded", "pose file field 'source' = webcam")
    elif VIDEO_EXT.search(src):
        kind = L.fact("recorder-video-file", "inferred", "source is a video file name (recorder page)")
    else:
        kind = L.fact(None, "unknown")
    prov["source_kind"] = kind

    # Which dataset / licence. Only what the data says, or a stated rule; otherwise unknown.
    if "dataset" in pose and "dicta" in str(pose["dataset"]).lower():
        prov["dataset"] = L.fact("SignAvatars / Dicta-Sign", "inferred", "pose file field 'dataset'")
        prov["licence"] = L.fact("signavatars-dictasign", "inferred", "pose file field 'dataset' says non-commercial research")
    elif src.startswith("Spread the Sign"):
        prov["dataset"] = L.fact("Spread the Sign", "recorded", "pose file field 'source'")
        prov["licence"] = L.fact("spread-the-sign", "recorded", "pose file field 'source' says team-internal")
    elif src.startswith("dataset:") and CERTH.search(src):
        prov["dataset"] = L.fact("CERTH GSL dataset", "inferred", "take folder name pattern <domain>_signer<n>_rep<n>")
        prov["licence"] = L.fact("certh-gsl", "inferred", "dataset inferred from folder names; terms not checked")
    else:
        prov["dataset"] = L.fact(None, "unknown")
        prov["licence"] = L.fact(None, "unknown")

    if kind["value"] == "dictasign-import":
        prov["tracking"] = L.fact("SMPL-X fit from SignAvatars, retargeted by smplx_import", "inferred",
                                  "source starts with 'dictasign:'")
    elif pose.get("tracker"):
        prov["tracking"] = L.fact(pose["tracker"], "recorded", "pose file field 'tracker'")
    else:
        prov["tracking"] = L.fact(None, "unknown")
    signers = pose.get("signers")
    prov["signer"] = (L.fact(signers, "recorded", "pose file field 'signers' (labels, not identities)")
                      if signers else L.fact(None, "unknown"))
    return prov


def quality_of(pose: dict, typical_spread) -> dict:
    q = {k: pose[k] for k in ("dataset_score", "takes", "agreeing_takes", "spread") if pose.get(k) is not None}
    if "takes" in pose or "agreeing_takes" in pose:
        doubts = []
        if (pose.get("agreeing_takes") or 0) < 2:
            doubts.append("fewer than 2 takes agree (nothing to compare it with)")
        if typical_spread and pose.get("spread") is not None and pose["spread"] > 1.6 * typical_spread:
            doubts.append("its takes disagree much more than usual")
        q["doubtful"] = L.fact(bool(doubts), "inferred", "the Phase 1 feeder rule, applied at migration")
        q["doubts"] = doubts
    return q


def version_one(signs_dir: Path, file_rel: str, pose: dict, typical, stamp, added_by: str, note: str) -> dict:
    """Version 1 of a sign = an existing recording, status "unreviewed" (plays; not yet checked by a person)."""
    frames = pose.get("frames") if isinstance(pose.get("frames"), list) else None
    v = {"version": 1, "file": file_rel, "sha256": L.sha256_file(Path(signs_dir) / file_rel),
         "motion_sha256": L.motion_hash(frames) if frames else None,
         "frames": len(frames) if frames else None, "fps": pose.get("fps"),
         "status": "unreviewed", "linguistic": "unverified",
         "provenance": provenance_of(pose, Path(file_rel).name) if file_rel.startswith("poses/")
         else {"source_kind": L.fact("video-clip", "inferred", "file in clips/")},
         "quality": quality_of(pose, typical), "added_at": stamp, "added_by": added_by}
    ev = []
    if pose.get("hamnosys"):
        ev.append({"kind": "hamnosys", "note": "form description from the source dictionary; evidence, not proof of meaning"})
    if pose.get("video"):
        ev.append({"kind": "source_video", "url": pose["video"]})
    if pose.get("original_file"):
        ev.append({"kind": "source_video", "file": pose["original_file"]})
    if ev:
        v["evidence"] = ev
    return v


def build(signs_dir, entries, recovery=None) -> dict:
    """The lexicon for this folder. `entries` = what the matcher loads (library.json + lecture plan).
    `recovery` = the Phase 0 recovery list ({"mappings": [...]}) to annotate orphans with. Reads only."""
    signs_dir = Path(signs_dir)
    poses = {p.name[:-5]: p for p in (signs_dir / "poses").glob("*.json")} if (signs_dir / "poses").is_dir() else {}
    clips_dir = signs_dir / "clips"
    clips = {p.name: p for p in clips_dir.iterdir() if p.is_file()} if clips_dir.is_dir() else {}
    lib_ids = set()
    try:
        lib_ids = {e["id"] for e in json.loads((signs_dir / "library.json").read_text(encoding="utf-8"))["signs"]}
    except (OSError, ValueError, KeyError):
        pass
    meta = {}
    for k, p in poses.items():
        try:
            meta[k] = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            meta[k] = {"_unreadable": True}
    spreads = sorted(m["spread"] for m in meta.values() if isinstance(m.get("spread"), (int, float)))
    typical = spreads[len(spreads) // 2] if spreads else None

    data = L.empty()
    data["licences"] = {k: dict(v) for k, v in LICENCES.items()}
    data["migration"] = {"at": L.now(), "tool": "lexicon_migrate 1", "signs_dir": str(signs_dir)}
    stamp = L.now()
    for e in entries:
        sid = e["id"]
        rec = {"versions": [], "active_version": None, "review": [],
               "entry": {"origin": "library.json" if sid in lib_ids else "lecture_plan",
                         "pack": L.fact(e.get("pack"), "recorded", "library entry 'pack'") if e.get("pack")
                         else L.fact(None, "unknown")}}
        file_rel, pose = None, None
        if sid in poses and not meta[sid].get("_unreadable"):
            file_rel, pose = f"poses/{sid}.json", meta[sid]
        else:
            clip = next((f"{sid}{x}" for x in CLIP_EXTS if f"{sid}{x}" in clips), None)
            if clip:
                file_rel, pose = f"clips/{clip}", {}
        if file_rel:
            frames = pose.get("frames") if isinstance(pose.get("frames"), list) else None
            v = {"version": 1, "file": file_rel, "sha256": L.sha256_file(signs_dir / file_rel),
                 "motion_sha256": L.motion_hash(frames) if frames else None,
                 "frames": len(frames) if frames else None, "fps": pose.get("fps"),
                 "status": "unreviewed", "linguistic": "unverified",
                 "provenance": provenance_of(pose, Path(file_rel).name) if file_rel.startswith("poses/")
                 else {"source_kind": L.fact("video-clip", "inferred", "file in clips/")},
                 "quality": quality_of(pose, typical), "added_at": stamp, "added_by": "migration 1"}
            ev = []
            if pose.get("hamnosys"):
                ev.append({"kind": "hamnosys", "note": "form description from the source dictionary; evidence, not proof of meaning"})
            if pose.get("video"):
                ev.append({"kind": "source_video", "url": pose["video"]})
            if ev:
                v["evidence"] = ev
            rec["versions"].append(v)
            rec["active_version"] = 1
            rec["review"].append({"at": stamp, "action": "migrated", "version": 1, "to": "unreviewed",
                                  "by": "migration", "note": "existed before the quality gate; plays as before"})
        data["signs"][sid] = rec

    referenced = {v["file"] for r in data["signs"].values() for v in r["versions"]}
    rec_map = {m["from"]: m for m in (recovery or {}).get("mappings", [])}
    for k, pose in sorted(meta.items()):
        rel = f"poses/{k}.json"
        if rel in referenced or k.startswith("letter-"):
            continue
        o = {"sha256": L.sha256_file(poses[k]), "frames": len(pose.get("frames") or []),
             "gloss_in_file": _f(pose, "gloss"), "provenance": provenance_of(pose, k + ".json"),
             "attached": False, "note": "not attached to any sign; kept unchanged"}
        if k in rec_map:
            m = rec_map[k]
            o["recovery"] = {"to": m["to"], "status": m["status"], "evidence": m.get("evidence"),
                             "list": "server/signs/meta/recovery_phase0.json",
                             "note": "a candidate only; tools/recover_orphans.py adds it as a PENDING version"}
        data["orphans"][rel] = o
    return data
