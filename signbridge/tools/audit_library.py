"""Read-only audit of a sign library: what can play, what cannot, and what is lying around unused.

    python tools/audit_library.py                              your live library (server/signs)
    python tools/audit_library.py --signs D:\\backups\\20261115   a backup folder (library.json + poses/)
    python tools/audit_library.py --out audit_out              also write audit.json + audit.md there

It NEVER writes into the sign folders. It only reports, so it is safe to run at any time.

What it reports
---------------
  entries            library.json entries, and the effective list after the lecture plan is merged
                     (exactly what matcher.SignLibrary loads)
  playable           entries with a recording (poses/<id>.json) or a video clip (clips/<id>.*)
  without recording  entries that would be fingerspelled even though they are in the vocabulary
  orphans            recordings that no entry points to - work done that can never play
  shadowed words     words claimed by more than one entry: the matcher keeps the FIRST one only
  duplicates         recordings whose motion is byte-for-byte identical
  quality            dataset_score / takes / agreement as written by the feeder

For every orphan it proposes where it might belong and says how strong the evidence is. Nothing is
attached automatically: a filename is not proof of meaning (see tools/recover_orphans.py, which only
applies mappings a person has approved).
"""
import argparse
import collections
import glob
import hashlib
import json
import os
import re
import statistics
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "server"))
import lexicon  # noqa: E402
import matcher  # noqa: E402

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

CLIP_EXTS = tuple(matcher.CLIP_EXTS) if hasattr(matcher, "CLIP_EXTS") else (".mp4", ".webm", ".gif")


# ---------------------------------------------------------------- spelling-independent comparison
_GR_DI = [("ου", "u"), ("ει", "i"), ("οι", "i"), ("υι", "i"), ("αι", "e"), ("μπ", "b"), ("ντ", "d"), ("γκ", "g")]
_GR = dict(zip("αβγδεζηθικλμνξοπρστυφχψω",
               ["a", "v", "g", "d", "e", "z", "i", "th", "i", "k", "l", "m", "n", "ks", "o", "p", "r", "s",
                "t", "i", "f", "x", "ps", "o"]))
_LAT_DI = [("th", "8"), ("ch", "x"), ("ps", "ψ"), ("ks", "3"), ("ou", "u"), ("ei", "i"), ("oi", "i"),
           ("yi", "i"), ("ai", "e"), ("mp", "b"), ("nt", "d")]


def skeleton_greek(text: str) -> str:
    """How a Greek word sounds, roughly: 'στοιχείο' -> 'stixio'. Accents and ι/η/υ/ει/οι merge."""
    t = matcher.normalize(text)
    for a, b in _GR_DI:
        t = t.replace(a, b)
    return "".join(_GR.get(c, c if c.isascii() and c.isalnum() else "") for c in t)


def skeleton_latin(text: str) -> set:
    """The same for a Greeklish file name: 'stoixeio' -> 'stixio'. Greeklish 'th' is either θ or τ+η
    ('Panepisthmio' = πανεπιστήμιο), so both readings are returned."""
    t = text.lower()
    return {_skel_latin(t), _skel_latin(t.replace("th", "ti"))}


def _skel_latin(t: str) -> str:
    for a, b in _LAT_DI:
        t = t.replace(a, b)
    t = t.replace("h", "i").replace("w", "o").replace("y", "i").replace("u", "u").replace("b", "b")
    t = t.replace("8", "th").replace("3", "ks").replace("ψ", "ps")
    return "".join(c for c in t if c.isalnum())


# ---------------------------------------------------------------- loading
def load(signs_dir: str, plan_file: str):
    lib_path = os.path.join(signs_dir, "library.json")
    if not os.path.exists(lib_path):
        lib_path = os.path.join(signs_dir, "library.core.json")
    raw = json.load(open(lib_path, encoding="utf-8"))["signs"]
    eff = matcher.with_plan(raw, plan_file) if plan_file and os.path.exists(plan_file) else [dict(e) for e in raw]
    poses = {os.path.basename(p)[:-5]: p for p in glob.glob(os.path.join(signs_dir, "poses", "*.json"))}
    clips_dir = os.path.join(signs_dir, "clips")
    clips = set(os.listdir(clips_dir)) if os.path.isdir(clips_dir) else None   # None = folder not present
    return lib_path, raw, eff, poses, clips


def read_pose(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception as e:                       # a broken file is a finding, not a crash
        return {"_error": f"{type(e).__name__}: {e}"}


def motion_hash(pose):
    return hashlib.sha256(json.dumps(pose.get("frames"), sort_keys=True).encode()).hexdigest()[:16]


def kind_of(pose_id, pose):
    src = str(pose.get("source") or "")
    if pose_id.startswith("letter-"):
        return "letter"
    if src.startswith("dictasign:"):
        return "dictasign-import"
    if src.startswith("dataset:"):
        return "feeder-dataset"
    if pose.get("created") and str(pose.get("created"))[:2] == "20":
        return "recorder" if "dataset_score" not in pose else "feeder"
    return "other"


# ---------------------------------------------------------------- the audit
def audit(signs_dir: str, plan_file: str):
    lib_path, raw, eff, poses, clips = load(signs_dir, plan_file)
    ids = {e["id"]: e for e in eff}

    def has_clip(i):
        return clips is not None and any(f"{i}{x}" in clips for x in CLIP_EXTS)

    # Who claims each word first (the matcher keeps the first, see SignLibrary.reload).
    first, claims = {}, collections.defaultdict(list)
    for e in eff:
        for w in list(e.get("words", [])) + [e.get("gloss", "")]:
            k = matcher.normalize(w.replace("_", " ")).strip()
            if k:
                if e["id"] not in claims[k]:
                    claims[k].append(e["id"])
                first.setdefault(k, e["id"])
    shadowed = {w: c for w, c in claims.items() if len(c) > 1}

    # Phase 1: with a lexicon, only the active unreviewed/approved version plays (same rule as the matcher).
    lex, lex_warning = lexicon.load_for_playback(signs_dir)
    clip_names = clips or set()
    pose_names = {f"{k}.json" for k in poses}
    can_play = {i for i in ids if any(matcher.media_for(i, lex, os.path.join(signs_dir, "poses"), clip_names, pose_names))}
    playable = [i for i in ids if i in can_play]
    if lex is None:
        without = [i for i in ids if i not in poses and not has_clip(i)]
    else:
        without = [i for i in ids if not (lex["signs"].get(i) or {}).get("versions")]
    registered = {Path(v["file"]).name[:-5] for r in (lex or {}).get("signs", {}).values() for v in r["versions"]
                  if v["file"].startswith("poses/")}
    orphan_ids = sorted(k for k in poses if k not in ids and k not in registered and not k.startswith("letter-"))

    pose_meta, by_hash = {}, collections.defaultdict(list)
    for k, p in poses.items():
        j = read_pose(p)
        pose_meta[k] = j
        if "_error" not in j:
            by_hash[motion_hash(j)].append(k)
    # file stem -> sign id: "big" -> big, and a Phase 1 version file "big.v2" -> big
    sign_of = lambda stem: re.sub(r"\.v\d+$", "", stem)  # noqa: E731
    recovered_file = {j.get("recovered_from"): k for k, j in pose_meta.items() if j.get("recovered_from")}
    recovered_into = {src: sign_of(k) for src, k in recovered_file.items()}
    # A recovered copy is identical to its original on purpose (the original is kept): not a finding.
    duplicates = [sorted(v) for v in by_hash.values()
                  if len(v) > 1 and not (len(v) == 2 and any(recovered_file.get(a) in v for a in v))]
    broken = sorted(k for k, j in pose_meta.items() if "_error" in j)

    skel_index = collections.defaultdict(set)
    for e in eff:
        for w in list(e.get("words", [])) + [e.get("gloss", "")]:
            s = skeleton_greek(w.replace("_", " ").split("(")[0])
            if s:
                skel_index[s].add(e["id"])

    def status(i):
        if i is None:
            return None
        return {"id": i, "gloss": ids[i]["gloss"], "has_recording": i in poses or has_clip(i),
                "recording_kind": kind_of(i, pose_meta[i]) if i in pose_meta else None}

    orphans = []
    for k in orphan_ids:
        j = pose_meta[k]
        o = {"file": f"poses/{k}.json", "id_in_file": j.get("id"), "gloss_in_file": j.get("gloss"),
             "source": j.get("source"), "created": j.get("created"), "frames": len(j.get("frames") or []),
             "kind": kind_of(k, j), "hamnosys": bool(j.get("hamnosys")), "video": j.get("video"),
             "identical_to": [x for x in next((v for v in duplicates if k in v), []) if x != k]}
        if k in recovered_into:
            o["evidence"] = "recovered by tools/recover_orphans.py"
            o["finding"] = f"copied to {recovered_into[k]} ({ids[recovered_into[k]]['gloss']}); this original is kept unchanged"
            o["proposal"] = "nothing to do"
        elif j.get("gloss"):
            # Dicta-Sign imports carry their gloss: the same word lookup the importer used.
            word = matcher.normalize(str(j["gloss"]).split("(")[0].replace("_", " ")).strip()
            claimant = first.get(word)
            o["evidence"] = "gloss stored in the recording"
            o["matched_word"] = word
            o["claimed_by"] = status(claimant)
            if claimant is None:
                o["finding"] = "no entry uses this word: the recording was imported but its entry was never added"
                o["proposal"] = "review: add as a new entry (meaning taken from Dicta-Sign; check the video)"
            elif o["claimed_by"]["has_recording"]:
                o["finding"] = (f"the word already belongs to {claimant} ({o['claimed_by']['gloss']}), which has its own "
                                f"{o['claimed_by']['recording_kind']} recording; this is a second version of it")
                o["proposal"] = "keep untouched as an alternate version; choose between them in the Phase 1 review"
            else:
                o["finding"] = (f"{claimant} ({o['claimed_by']['gloss']}) lists the word '{word}' and has NO recording; "
                                f"Dicta-Sign gloss {j['gloss']}")
                o["proposal"] = ("review: candidate recording for that entry - watch the Dicta-Sign video and confirm "
                                 "it means what the entry means before attaching")
        else:
            sk = skeleton_latin(os.path.splitext(os.path.basename(str(j.get("source") or k)))[0])
            s = " / ".join(sorted(sk))
            cands = sorted(set().union(*(skel_index.get(x, set()) for x in sk)))
            o["evidence"] = "file name only (no gloss stored in the recording)"
            o["name_sounds_like"] = s
            o["candidates"] = [status(c) for c in cands]
            if not cands:
                o["finding"] = "the file name matches no word in the vocabulary"
                o["proposal"] = "review: say which sign this is, or record it as a new entry"
            else:
                o["finding"] = "the file name sounds like: " + ", ".join(
                    f"{c} ({ids[c]['gloss']}, {'already has a recording' if (c in poses or has_clip(c)) else 'no recording yet'})"
                    for c in cands)
                o["proposal"] = "review: a person must watch it and confirm before it is attached (never automatic)"
        orphans.append(o)

    no_rec = []
    for i in without:
        e = ids[i]
        word_keys = [matcher.normalize(w.replace("_", " ")).strip() for w in e.get("words", [])]
        shadow = sorted({first[w] for w in word_keys if w in first and first[w] != i})
        offers = [o["file"] for o in orphans if (o.get("claimed_by") or {}).get("id") == i
                  or any(c["id"] == i for c in o.get("candidates") or [])]
        no_rec.append({"id": i, "gloss": e["gloss"], "pack": e.get("pack"), "in_library_json": any(r["id"] == i for r in raw),
                       "words_taken_by_other_entries": shadow, "orphan_candidates": offers})

    q = [(k, j) for k, j in pose_meta.items() if "dataset_score" in j]
    def deciles(xs):
        return [round(x, 3) for x in statistics.quantiles(xs, n=10)] if len(xs) >= 10 else sorted(xs)
    scores = [j["dataset_score"] for _, j in q]
    quality = {
        "feeder_signs": len(q),
        "dataset_score": {"min": min(scores, default=None), "max": max(scores, default=None),
                          "deciles": deciles(scores)},
        "takes": dict(collections.Counter(j.get("takes") for _, j in q).most_common()),
        "single_take": sum(1 for _, j in q if (j.get("takes") or 0) < 2),
        "agreeing_below_two": sum(1 for _, j in q if (j.get("agreeing_takes") or 0) < 2),
        "stored_doubtful_flag": sum(1 for _, j in q if "doubtful" in j),
    }
    kinds = collections.Counter(kind_of(k, j) for k, j in pose_meta.items())
    packs = collections.Counter(e.get("pack", "core") for e in eff)

    return {
        "signs_dir": os.path.abspath(signs_dir), "library_file": lib_path, "plan_file": plan_file,
        "library_sha256": hashlib.sha256(open(lib_path, "rb").read()).hexdigest()[:16],
        "counts": {
            "library_json_entries": len(raw), "effective_entries": len(eff),
            "added_by_lecture_plan": len(eff) - len(raw), "recording_files": len(poses),
            "letter_recordings": sum(1 for k in poses if k.startswith("letter-")),
            "clips_folder_present": clips is not None, "clip_files": len(clips) if clips is not None else None,
            "playable_entries": len(playable), "entries_without_recording": len(without),
            "orphan_recordings": len(orphans),
            "orphans_already_recovered": sum(1 for o in orphans if o["proposal"] == "nothing to do"),
            "broken_recordings": len(broken),
            "identical_recording_groups": len(duplicates), "words_claimed_by_several_entries": len(shadowed),
            "awaiting_review": (sum(1 for r in lex["signs"].values() for v in r["versions"] if v["status"] == "pending")
                                if lex else None),   # pending versions (Phase 1); None = no lexicon yet
        },
        "lexicon": {"present": lex is not None, "warning": lex_warning, "summary": lexicon.summary(lex) if lex else None,
                    "issues": lexicon.check(signs_dir, set(ids)) if lex else []},
        "packs": dict(packs.most_common()), "recording_kinds": dict(kinds.most_common()),
        "orphans": orphans, "without_recording": no_rec, "duplicates": duplicates, "broken": broken,
        "shadowed_words": {w: c for w, c in sorted(shadowed.items())}, "quality": quality,
    }


def to_markdown(r):
    c = r["counts"]
    L = [f"# Library audit\n", f"Folder: `{r['signs_dir']}`  ", f"library: `{r['library_file']}` (sha256 {r['library_sha256']})\n",
         "| Measure | Value |", "| --- | --- |"]
    L += [f"| {k.replace('_', ' ')} | {v if v is not None else 'not recorded'} |" for k, v in c.items()]
    L += ["", "## Orphaned recordings", "", "| File | Kind | Evidence | Finding | Proposal |", "| --- | --- | --- | --- | --- |"]
    for o in r["orphans"]:
        L.append(f"| {o['file']} | {o['kind']} | {o['evidence']} | {o['finding']} | {o['proposal']} |")
    L += ["", "## Entries without a recording", "", "| Id | Gloss | Pack | Words taken by other entries | Orphan candidates |",
          "| --- | --- | --- | --- | --- |"]
    for e in r["without_recording"]:
        L.append(f"| {e['id']} | {e['gloss']} | {e['pack']} | {', '.join(e['words_taken_by_other_entries']) or '-'} | "
                 f"{', '.join(e['orphan_candidates']) or '-'} |")
    L += ["", "## Identical recordings", ""] + [f"- {', '.join(d)}" for d in r["duplicates"]] + ["(none)" if not r["duplicates"] else ""]
    L += ["", f"## Words claimed by several entries ({len(r['shadowed_words'])})", "",
          "The matcher plays the FIRST entry; the others are never reached through that word.", ""]
    L += [f"- `{w}`: {', '.join(c)}" for w, c in r["shadowed_words"].items()]
    L += ["", "## Feeder quality fields", "", "```json", json.dumps(r["quality"], ensure_ascii=False, indent=1), "```"]
    lx = r.get("lexicon") or {}
    L += ["", "## Quality gate (lexicon.json)", ""]
    if not lx.get("present"):
        L.append("No lexicon: every recording plays as before Phase 1. Run server\\migrate.bat to set it up."
                 + (f" WARNING: {lx['warning']}" if lx.get("warning") else ""))
    else:
        L += ["```json", json.dumps(lx["summary"], ensure_ascii=False, indent=1), "```", "",
              f"Consistency issues: {len(lx['issues'])}", ""]
        L += [f"- {i['level']}: {i['code']} {i['id'] or ''} - {i['detail']}" for i in lx["issues"][:200]]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--signs", default=os.path.join(ROOT, "server", "signs"))
    ap.add_argument("--plan", default=str(matcher.PLAN_FILE))
    ap.add_argument("--out", help="folder for audit.json and audit.md")
    a = ap.parse_args()
    r = audit(a.signs, a.plan)
    for k, v in r["counts"].items():
        print(f"  {k:34} {v if v is not None else 'not recorded'}")
    print(f"  orphans: {', '.join(o['file'] for o in r['orphans']) or 'none'}")
    lx = r["lexicon"]
    if lx["present"]:
        s = lx["summary"]
        errs = sum(1 for i in lx["issues"] if i["level"] == "error")
        print(f"  quality gate: {s['playable']} playable · unreviewed {s['unreviewed']} · approved {s['approved']} · "
              f"pending {s['pending']} · rejected {s['rejected']} · needs correction {s['needs_correction']} · "
              f"linguistically verified {s['linguistically_verified']} · consistency errors {errs}")
    else:
        print("  quality gate: not set up (run server\\migrate.bat)" + (f" - {lx['warning']}" if lx["warning"] else ""))
    if a.out:
        os.makedirs(a.out, exist_ok=True)
        json.dump(r, open(os.path.join(a.out, "audit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        open(os.path.join(a.out, "audit.md"), "w", encoding="utf-8").write(to_markdown(r))
        print(f"  written: {os.path.join(a.out, 'audit.md')}")


if __name__ == "__main__":
    main()
