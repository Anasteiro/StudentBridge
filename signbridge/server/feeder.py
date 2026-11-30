"""Sign-data feeder: turns sign datasets into avatar clips for the character.

Understands three layouts (tests/test_feeder.py builds a fake copy of each):
  * NTUA GSLL     signer/<class>/... (videos or picture folders) + a spreadsheet naming each class ("5-6" -> cat)
  * GSL (Zenodo)  folders of numbered pictures + '|'-separated annotation files (only one-sign sentences are used)
  * plain         one folder per sign, or the sign in the file name

The browser page /feeder does the tracking (MediaPipe + RTMPose run in the browser, as in the recorder).
This module does the rest on the PC: finds and labels the clips, converts anything the browser cannot play,
remembers progress (stop and resume any time), compares all takes of each sign, keeps the one the others
agree with most, smooths it and adds it to the sign library. Nothing is uploaded anywhere; only this PC can
use these endpoints (see phone.LanLockdown).
"""
import hashlib
from fractions import Fraction
import json
import re
import shutil
import time
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

import datasets
import lexicon
import lexicon_migrate
import lift3d
from matcher import normalize

router = APIRouter(prefix="/api/feeder")

DATA = Path(__file__).resolve().parent / "feeder_data"
TAKES = DATA / "takes"
SENT = DATA / "sentences"      # whole tracked sentences (word spotting later); never touched by finalize
SENT_ID = "__sentence__"
STATE = DATA / "state.json"
CACHE = DATA / "cache"
VIDEO_EXT = {".mp4", ".avi", ".mov", ".mkv", ".webm", ".m4v", ".wmv", ".mpg", ".mpeg", ".flv", ".3gp"}
IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp"}
BROWSER_CODECS = {"h264", "vp8", "vp9", "av1"}
BROWSER_CONTAINERS = {".mp4", ".webm", ".m4v", ".mov", ".mkv"}
FRAMES = "::frames"          # rel suffix: a folder (or one prefix group) of numbered pictures
FRAME_FPS = 30               # GSL / GSLL cameras record 30 pictures per second
MIN_FRAMES = 8
SIGN_ID = re.compile(r"^[\w\-]{1,60}$")

_cfg = {"poses": None, "library": None}


def setup(poses_dir: Path, library):
    _cfg["poses"], _cfg["library"] = Path(poses_dir), library
    TAKES.mkdir(parents=True, exist_ok=True)
    SENT.mkdir(parents=True, exist_ok=True)


# ---------- small helpers ----------
def slug(label: str) -> str:
    """Label -> safe ASCII id (Windows unzips non-Latin file names badly). Greek labels get a short hash id."""
    n = normalize(label)
    ascii_part = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
    if ascii_part and len(ascii_part) >= 2:
        return ascii_part[:40]
    return "g-" + hashlib.sha1(n.encode("utf-8")).hexdigest()[:8]


def wanted() -> dict:
    """What this library still needs: normalized word/gloss/id -> 0 (no recording yet) or 1 (has one).

    A dataset of thousands of signs takes many hours to process, so the ones we are actually missing are
    offered first (scan orders the videos by this); "Πόσα νοήματα" then cuts off the least useful end.
    """
    out = {}
    library = _cfg.get("library")
    for e in (getattr(library, "entries", None) or {}).values():
        rank = 1 if (e.get("pose") or e.get("clip")) else 0
        for w in list(e.get("words") or []) + [e.get("gloss", ""), e.get("id", "")]:
            if w:
                k = normalize(str(w).replace("_", " "))
                out[k] = min(out.get(k, 9), rank)
    return out


def label_rank(entry: dict, needs: dict) -> int:
    """0 = a sign we have no recording for, 1 = one we could improve, 2 = a word we do not have."""
    names = [entry.get("label", "")] + list(entry.get("aliases") or [])
    return min((needs.get(normalize(str(n).replace("_", " ")), 2) for n in names if n), default=2)


def label_for(rel: Path, mode: str) -> str:
    stem = re.sub(r"[_\-\s]*\d+$", "", rel.stem)  # exercise_03 -> exercise
    stem = re.sub(r"[_\-\s]*(signer|s|p)\d+$", "", stem, flags=re.I)
    folder = rel.parent.name if len(rel.parts) > 1 else ""
    if mode == "folder" and folder:
        return folder
    if mode == "file" or not folder:
        return stem or rel.stem
    return folder


def file_named_folders(items) -> set:
    """Folders that hold MANY DIFFERENT signs - one file per word, like a Spread the Sign category
    («Ζώα/γάτα.mp4, Ζώα/σκύλος.mp4, ...») - rather than several takes of one sign («exercise/exercise_01.mp4»).

    Without this, in automatic mode a whole category would become a single sign named after the category.
    """
    stems, files = {}, {}
    for p, prefix in items:
        if prefix is not False:
            continue
        d = p.parent
        stems.setdefault(d, set()).add(re.sub(r"[_\-\s]*\d+$", "", p.stem).strip().lower())
        files[d] = files.get(d, 0) + 1
    return {d for d, st in stems.items() if len(st) >= 4 and len(st) >= 0.6 * files[d]}


def load_state() -> dict:
    if STATE.exists():
        try:
            return json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"done": {}}


def save_state(st: dict):
    DATA.mkdir(parents=True, exist_ok=True)
    tmp = STATE.with_suffix(".tmp")
    tmp.write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
    tmp.replace(STATE)


def read_text_any(p: Path) -> str:
    return datasets.decode_bytes(p.read_bytes())


def gloss_tokens(text: str) -> list:
    """'ΝΑΙ (1) ΟΧΙ' -> ['ΝΑΙ','ΟΧΙ'] (drops (…) markers and punctuation)."""
    text = re.sub(r"\([^)]*\)", " ", text)
    return [t for t in re.split(r"[\s,;:.!?+/]+", text) if re.search(r"\w", t)]


def load_annotations(root: Path, text_files: list = None) -> dict:
    """GSL style 'folder/path|translation|GLOSSES' (or 'folder/path|label') lines -> {path: [tokens]}."""
    ann = {}
    for f in (text_files if text_files is not None else root.rglob("*")):
        if f.suffix.lower() not in (".csv", ".txt") or not f.is_file() or f.stat().st_size > 50_000_000:
            continue
        for line in read_text_any(f).splitlines():
            parts = line.split("|")
            if len(parts) >= 2 and parts[0].strip() and "/" in parts[0].replace("\\", "/"):
                ann[parts[0].strip().replace("\\", "/")] = gloss_tokens(parts[2] if len(parts) >= 3 and parts[2].strip() else parts[1])
    return ann


def signer_of(path_parts: list) -> str:
    for part in path_parts:
        m = re.search(r"signer[_\-]?(\d+)", part, re.I)
        if m:
            return f"signer{m.group(1)}"
    return ""


def frame_groups(files: list) -> dict:
    """Pictures of one folder grouped by name without the frame number: 'rep1_0001.jpg' -> 'rep1_'."""
    groups = {}
    for f in files:
        groups.setdefault(re.sub(r"\d+$", "", f.stem), []).append(f)
    return {k: sorted(v) for k, v in groups.items() if len(v) >= MIN_FRAMES}


def split_rel(rel: str):
    """'a/b::frames' -> ('a/b', None); 'a/b::frames:rep1_' -> ('a/b', 'rep1_'); 'a/b.mp4' -> ('a/b.mp4', False)."""
    if FRAMES not in rel:
        return rel, False
    d, rest = rel.split(FRAMES, 1)
    return d, (rest[1:] if rest.startswith(":") else None)


def resolve_item(root: str, rel: str):
    """Validates an item inside the chosen folder. Returns (path, prefix) - prefix False for a video file."""
    base = Path(root).expanduser().resolve()
    target, prefix = split_rel(rel)
    p = (base / target).resolve()
    if base != p and base not in p.parents:
        raise HTTPException(404, "Not inside the chosen folder.")
    if prefix is False:
        if p.suffix.lower() not in VIDEO_EXT or not p.is_file():
            raise HTTPException(404, "No such video.")
    elif not p.is_dir():
        raise HTTPException(404, "No such folder.")
    return p, prefix


# ---------- making something the browser can play ----------
def _cache_name(*parts) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    return CACHE / (hashlib.sha1("|".join(map(str, parts)).encode("utf-8")).hexdigest()[:20] + ".mp4")


def _encode(frames_iter, out: Path, fps: float):
    """Encodes av.VideoFrames to an H.264 mp4 (mpeg4 fallback), even width/height."""
    import av
    tmp = out.with_suffix(".tmp.mp4")
    st = None
    n = 0
    with av.open(str(tmp), "w", format="mp4") as c:
        for fr in frames_iter:
            if st is None:
                w, h = fr.width - fr.width % 2, fr.height - fr.height % 2
                try:
                    st = c.add_stream("libx264", rate=round(fps))
                    st.options = {"crf": "18", "preset": "veryfast"}
                except Exception:
                    st = c.add_stream("mpeg4", rate=round(fps))
                    st.bit_rate = 8_000_000
                st.width, st.height, st.pix_fmt = w, h, "yuv420p"
            nf = fr.reformat(width=st.width, height=st.height, format="yuv420p")
            nf.pts = n                      # pictures have no timestamps of their own: number them
            nf.time_base = Fraction(1, round(fps))
            n += 1
            for pkt in st.encode(nf):
                c.mux(pkt)
        if st is None:
            raise HTTPException(404, "No pictures to encode.")
        for pkt in st.encode():
            c.mux(pkt)
    tmp.replace(out)


def frames_to_mp4(d: Path, prefix=None, fps: int = FRAME_FPS) -> Path:
    """Picture-sequence folder (or one prefix group in it) -> cached mp4."""
    import av
    import numpy as np
    files = sorted(f for f in d.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT)
    if prefix is not None:
        files = frame_groups(files).get(prefix, [])
    if not files:
        raise HTTPException(404, "No pictures in this folder.")
    out = _cache_name(d, prefix, fps, len(files), "v4")
    if out.exists():
        return out
    gsl_studio = "_sentences" in str(d)   # GSL: small signer in the middle of a wide green frame

    def frames():
        for f in files:
            with av.open(str(f)) as ic:
                fr = next(ic.decode(video=0))
            if gsl_studio and fr.width > fr.height * 1.2:
                a = fr.to_ndarray(format="rgb24")
                w = a.shape[1]
                a = np.ascontiguousarray(a[:, int(w * 0.22): int(w * 0.78)])
                if a.shape[0] < 700:
                    a = np.ascontiguousarray(a.repeat(2, axis=0).repeat(2, axis=1))
                fr = av.VideoFrame.from_ndarray(a, format="rgb24")
            yield fr

    _encode(frames(), out, fps)
    return out


def browser_video(p: Path) -> Path:
    """The file itself if Chrome can play it, otherwise a cached H.264 copy (old .avi/.wmv/mpeg4 files)."""
    import av
    try:
        with av.open(str(p)) as ic:
            vs = ic.streams.video[0]
            codec, rate = vs.codec_context.name, float(vs.average_rate or 25)
    except Exception:
        raise HTTPException(415, "This video cannot be opened.")
    if p.suffix.lower() in BROWSER_CONTAINERS and codec in BROWSER_CODECS:
        return p
    stt = p.stat()
    out = _cache_name(p, stt.st_size, stt.st_mtime, "v4")
    if not out.exists():
        def frames():
            with av.open(str(p)) as ic:
                yield from ic.decode(video=0)
        _encode(frames(), out, rate)
    return out


def playable(root: str, rel: str) -> Path:
    p, prefix = resolve_item(root, rel)
    return browser_video(p) if prefix is False else frames_to_mp4(p, prefix)


def drop_cache(root: str, rel: str):
    """Cached conversions are only needed while a clip is processed; remove them to save disk."""
    try:
        p, prefix = resolve_item(root, rel)
        if prefix is False:
            stt = p.stat()
            _cache_name(p, stt.st_size, stt.st_mtime, "v4").unlink(missing_ok=True)
        else:
            files = sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT)
            n = len(frame_groups(files).get(prefix, [])) if prefix is not None else len(files)
            _cache_name(p, prefix, FRAME_FPS, n, "v4").unlink(missing_ok=True)
    except Exception:
        pass


# ---------- scoring ----------
def jitter(frames: list) -> float:
    """Mean absolute change of finger/wrist rotations between frames (high = shaky tracking)."""
    total, n = 0.0, 0
    for a, b in zip(frames, frames[1:]):
        for bone, rot in b.get("b", {}).items():
            if not any(k in bone for k in ("Hand", "Index", "Middle", "Ring", "Little", "Thumb")):
                continue
            prev = a.get("b", {}).get(bone)
            if prev:
                total += sum(abs(x - y) for x, y in zip(rot, prev)) / 3
                n += 1
    return total / n if n else 1.0


def score_take(frames: list, hand_frames: int, fps: int = 25) -> float:
    if not frames:
        return -1.0
    frac = hand_frames / len(frames)
    secs = len(frames) / fps
    length_pen = 0.0 if 0.4 <= secs <= 6 else 0.3
    return round(frac - min(jitter(frames), 1.0) * 0.5 - length_pen, 4)


def smooth(frames: list, window: int = 3) -> list:
    return datasets.refine_frames(frames)


# ---------- scanning ----------
def collect(root: Path):
    """Every video file and picture-sequence group under root (depth recordings skipped).
    Walks the folder ONCE and also hands back the text/table files, because a dataset can hold
    hundreds of thousands of pictures and each extra walk costs minutes."""
    videos, img_dirs, other, depth, texts = [], {}, {}, 0, []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix.lower() in (".csv", ".txt") or p.suffix.lower() in datasets.TABLE_EXT:
            texts.append(p)
        if any("depth" in part.lower() for part in p.relative_to(root).parts[:-1]) or "depth" in p.stem.lower():
            depth += 1
            continue
        ext = p.suffix.lower()
        if ext in VIDEO_EXT:
            videos.append(p)
        elif ext in IMG_EXT:
            img_dirs.setdefault(p.parent, []).append(p)
        else:
            other[ext or "(none)"] = other.get(ext or "(none)", 0) + 1
    items = [(p, False) for p in videos]
    for d, files in img_dirs.items():
        groups = frame_groups(files)
        if len(groups) == 1:
            items.append((d, None))
        else:
            items += [(d, g) for g in groups]
    return items, other, depth, texts


def item_rel(root: Path, p: Path, prefix) -> str:
    rel = p.relative_to(root).as_posix()
    if prefix is False:
        return rel
    return rel + FRAMES + ("" if prefix is None else ":" + prefix)


def lemma_tables(root: Path, files: list = None) -> dict:
    tables = {}
    for f in (files if files is not None else root.rglob("*")):
        if f.is_file() and f.suffix.lower() in datasets.TABLE_EXT and f.stat().st_size < 20_000_000:
            try:
                tables[f.relative_to(root).as_posix()] = datasets.read_table(f)
            except Exception as e:  # a broken file must not stop the scan
                print(f"[feeder] could not read {f.name}: {e}")
    return tables


def round_robin(items: list) -> list:
    """Interleave signers so 'max videos per sign' takes a mix of people, not 6 takes of one person."""
    by = {}
    for v in items:
        by.setdefault(v["signer"], []).append(v)
    queues = [sorted(q, key=lambda v: v["rel"]) for _, q in sorted(by.items())]
    out = []
    while any(queues):
        for q in queues:
            if q:
                out.append(q.pop(0))
    return out


@router.get("/default")
def default_path():
    """Folder written by fetch_data.py, so the page can prefill it."""
    f = Path(__file__).resolve().parent / "feeder_path.txt"
    return {"path": f.read_text(encoding="utf-8").strip() if f.exists() else ""}


@router.get("/scan")
def scan(path: str, mode: str = "auto", sentences: int = 0, redo: str = ""):
    root = Path(path.strip().strip('"')).expanduser()
    if not root.is_dir():
        raise HTTPException(400, f"This folder does not exist: {root}")
    root = root.resolve()
    items, other, depth, texts = collect(root)

    folder_names = set()
    for p, prefix in items:
        anc = p if prefix is not False else p.parent
        while anc != root and root in anc.parents:
            folder_names.add(anc.name)
            anc = anc.parent
    lemmas, lemma_info = datasets.find_lemma_map(lemma_tables(root, texts), {n for n in folder_names if datasets.CLASS_LIKE.match(n)})
    ann = load_annotations(root, texts)
    ann_tail = {"/".join(k.split("/")[-2:]): t for k, t in ann.items()}  # fast lookup by the last two folder names

    file_dirs = file_named_folders(items) if mode == "auto" else set()
    videos, multi, unmapped = [], 0, {}
    for p, prefix in items:
        rel = item_rel(root, p, prefix)
        parts = p.relative_to(root).parts
        entry = None
        anc = p if prefix is not False else p.parent
        while anc != root and root in anc.parents:            # 1. a named class folder (GSLL)
            if anc.name in lemmas:
                lab = lemmas[anc.name]
                signer = anc.parent.name if anc.parent != root else ""
                entry = {"label": lab["label"], "aliases": lab["aliases"], "signer": signer, "source": "lemma"}
                break
            anc = anc.parent
        if entry is None and ann:                              # 2. GSL annotation line (a video matches its line without the extension)
            prel = p.relative_to(root).as_posix()
            if prefix is False:
                prel = prel.rsplit(".", 1)[0]
            toks = ann.get(prel)
            if toks is None:
                toks = ann_tail.get("/".join(prel.split("/")[-2:]))
            if toks is not None:
                if sentences and len(toks) >= 2:               # sentence mode: keep the whole sentence with its word list
                    entry = {"label": " ".join(toks), "glosses": toks, "aliases": [], "signer": signer_of(parts), "source": "sentence"}
                elif len(toks) != 1:
                    multi += 1
                    continue
                else:
                    entry = {"label": toks[0], "aliases": [], "signer": signer_of(parts), "source": "annotation"}
        if entry is None:                                      # 3. numbered folder with no name: unusable
            numbered = next((a for a in parts[:-1 if prefix is False else None] if datasets.CLASS_LIKE.match(a)), None)
            if numbered:
                unmapped[numbered] = unmapped.get(numbered, 0) + 1
                continue
            if ann and prefix is not False:
                continue
            how = "file" if (prefix is False and p.parent in file_dirs) else mode
            lab = label_for(Path(rel), how) if prefix is False else p.name
            entry = {"label": lab, "aliases": [], "signer": signer_of(parts), "source": "name"}
        entry.update({"rel": rel, "mb": round(p.stat().st_size / 1e6, 2) if prefix is False else 0})
        videos.append(entry)

    if sentences:
        videos = [v for v in videos if v.get("source") == "sentence"]
    # a sentence label seen in fewer than 3 clips is most likely a mislabelled long sentence: skip it
    counts = {}
    for v in videos:
        counts[v["label"]] = counts.get(v["label"], 0) + 1
    rare = sorted({v["label"] for v in videos if v["source"] == "annotation" and counts[v["label"]] < 3})
    videos = [v for v in videos if v["label"] not in rare]

    by_label = {}
    for v in videos:
        by_label.setdefault(v["label"], []).append(v)
    needs = wanted()
    rank = {lab: label_rank(vs[0], needs) for lab, vs in by_label.items()}
    for lab, vs in by_label.items():
        for v in vs:
            v["rank"] = rank[lab]
    order = sorted(by_label, key=lambda lab: (rank[lab], lab))
    videos = [v for lab in order for v in round_robin(by_label[lab])]
    done = load_state()["done"]
    return {
        "root": str(root), "videos": videos, "other_files": dict(sorted(other.items(), key=lambda kv: -kv[1])[:8]),
        "lemma": lemma_info, "unmapped_folders": len(unmapped), "unmapped_examples": sorted(unmapped)[:8],
        "depth_skipped": depth, "sentences_skipped": multi, "rare_labels": rare, "annotation_lines": len(ann),
        "signers": len({v["signer"] for v in videos if v["signer"]}),
        "folders_named_by_file": len(file_dirs),
        "labels": len(by_label), "missing_labels": sum(1 for r in rank.values() if r == 0),
        "known_labels": sum(1 for r in rank.values() if r <= 1), "per_label_max": max((len(x) for x in by_label.values()), default=0),
        "already_done": sum(1 for v in videos if f"{root}|{v['rel']}" in done),
        "done_keys": [f"{root}|{v['rel']}" for v in videos
                      if f"{root}|{v['rel']}" in done and not needs_redo(done[f"{root}|{v['rel']}"], redo)],
        "redo": sum(1 for v in videos if f"{root}|{v['rel']}" in done and needs_redo(done[f"{root}|{v['rel']}"], redo)),
    }


def needs_redo(entry: dict, tracker: str = "") -> bool:
    """Should this already-processed video be processed again?
    - 1-picture failures came from a broken timestamp bug: always try again.
    - When asked for a better tracker (e.g. "rtmw-x"), everything made with an older one."""
    if entry.get("frames") == 1 and entry.get("score", 0) < 0:
        return True
    return bool(tracker) and entry.get("tracker", "mediapipe") != tracker


@router.get("/video")
def video(root: str, rel: str):
    return FileResponse(playable(root, rel), media_type="video/mp4")


SRC_MAX_FRAMES = 30 * 25 + 10


def _valid_source(src, n_frames):
    """The take's source layer as the feeder sent it, or None. It must line up frame for frame with the take."""
    if not isinstance(src, dict) or src.get("version") != "src-1":
        return None
    raws = src.get("raws")
    if not isinstance(raws, list) or len(raws) != n_frames or n_frames > SRC_MAX_FRAMES:
        return None
    try:
        w, h = float(src["width"]), float(src["height"])
    except (KeyError, TypeError, ValueError):
        return None
    if not (w > 0 and h > 0) or not all(r is None or isinstance(r, dict) for r in raws):
        return None
    keep = ("pose", "poseFused", "poseWorld", "right", "left")
    body = ("pose", "poseFused", "poseWorld")             # head and arms only (0-16): the rest is not used

    def slim(r):
        return {k: (r[k][:17] if k in body and isinstance(r[k], list) else r[k]) for k in keep if r.get(k) is not None}
    return {"version": "src-1", "width": w, "height": h, "mirrored": bool(src.get("mirrored", True)),
            "raws": [slim(r) if r else {} for r in raws]}


def _load_source(take_file: Path):
    p = take_file.with_suffix(".src.json")
    try:
        src = json.loads(p.read_text(encoding="utf-8"))
        return src if src.get("version") == "src-1" else None
    except Exception:
        return None


def lift_arms(frames: list, src, profile=None):
    """3D arms from the source layer (lift3d). Returns (frames, arm_model). Never silent: when the lift cannot
    run, the frames stay as tracked and arm_model says why."""
    if not src:
        return frames, {"method": "video-2d", "reason": "no source layer (recorded before Phase 3)"}
    if len(src["raws"]) != len(frames):
        return frames, {"method": "video-2d", "reason": "source layer does not line up with the frames"}
    out, info = lift3d.apply(frames, src["raws"], src["width"], src["height"], mirrored=src.get("mirrored", True),
                             yaw=False, lengths=profile, depth_smooth=2, floor=lift3d.PRIOR_LENGTHS)
    if not info.get("ok"):
        return frames, {"method": "video-2d", "reason": info.get("reason", "lift failed")}
    keep = ("version", "L_upper", "L_fore", "evidence", "sides")
    return out, {"method": lift3d.VERSION, **{k: info[k] for k in keep if k in info}, "profile_clips": (profile or {}).get("clips", 0)}


def signer_profiles():
    """Bone lengths per signer, pooled over every take of that signer that has a source layer."""
    groups = {}
    if not TAKES.exists():
        return {}
    for f in TAKES.glob("*/*.src.json"):
        try:
            take = json.loads(f.with_name(f.name.replace(".src.json", ".json")).read_text(encoding="utf-8"))
            src = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        who = take.get("signer") or ""
        if who:
            groups.setdefault(who, []).append((src["raws"], src["width"], src["height"]))
    return {k: lift3d.signer_lengths(v[:80]) for k, v in groups.items()}


@router.put("/take")
def put_take(body: dict):
    root, rel, label = body.get("root"), body.get("rel"), body.get("label")
    frames = body.get("frames")
    if not (root and rel and label) or not isinstance(frames, list):
        raise HTTPException(400, "Incomplete take.")
    resolve_item(root, rel)  # must be a real item inside the chosen folder
    key = f"{root}|{rel}"
    st = load_state()
    sid = slug(label)
    hands = int(body.get("hand_frames", 0))
    aliases = [a for a in (body.get("aliases") or []) if isinstance(a, str)][:5]
    entry = {"label": label, "id": sid, "frames": len(frames), "hand_frames": hands, "score": -1.0, "file": None,
             "at": round(time.time(), 1),
             "tracker": str(body.get("tracker") or "mediapipe")[:20]}
    ts = body.get("tracker_stats")
    if isinstance(ts, dict):
        entry["tracker_stats"] = {k: int(ts[k]) for k in ("rtmw", "swaps", "filled", "wilor") if isinstance(ts.get(k), (int, float))}
    gl = [g for g in (body.get("sentence") or []) if isinstance(g, str)][:40]
    if len(gl) >= 2:                                           # a whole sentence: kept apart from the single-sign takes
        entry["id"] = SENT_ID
        if frames and hands >= 3:
            SENT.mkdir(parents=True, exist_ok=True)
            f = SENT / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:12] + ".json")
            f.write_text(json.dumps({"glosses": gl, "signer": str(body.get("signer") or ""), "source": rel, "fps": 25,
                                     "hand_frames": hands, "frames": frames}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            entry["file"] = f.name
        st["done"][key] = entry
        save_state(st)
        drop_cache(root, rel)
        return {"ok": True, "score": 1.0 if entry["file"] else -1.0}
    d = TAKES / sid
    f = d / (hashlib.sha1(key.encode("utf-8")).hexdigest()[:12] + ".json")
    src_f = f.with_suffix(".src.json")
    src = _valid_source(body.get("source"), len(frames))
    if not (frames and hands >= 3):
        f.unlink(missing_ok=True)      # a re-done video without usable hands must not keep its old take
        src_f.unlink(missing_ok=True)
    if frames and hands >= 3:
        d.mkdir(parents=True, exist_ok=True)
        entry["score"] = score_take(frames, hands)
        f.write_text(json.dumps({"label": label, "aliases": aliases, "signer": str(body.get("signer") or ""), "source": rel,
                                 "score": entry["score"], "fps": 25, "tracker": entry["tracker"],
                                 "frames": frames}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        entry["file"] = f.name
        if src:                        # source layer: the keypoints the frames were made from (Phase 3)
            src_f.write_text(json.dumps(src, separators=(",", ":")), encoding="utf-8")
            entry["source_layer"] = True
        else:
            src_f.unlink(missing_ok=True)   # never pair a new take with an old take's keypoints
    st["done"][key] = entry
    save_state(st)
    drop_cache(root, rel)
    return {"ok": True, "score": entry["score"]}


@router.get("/progress")
def progress():
    st = load_state()["done"]
    good = sum(1 for e in st.values() if e["file"])
    return {"processed": len(st), "usable": good, "signs": len({e["id"] for e in st.values() if e["file"] and e["id"] != SENT_ID}),
            "sentences": sum(1 for e in st.values() if e["file"] and e["id"] == SENT_ID)}


@router.post("/finalize")
def finalize(min_score: float = 0.35, lift: bool = True):
    """For every sign: compare all takes, drop the ones that disagree, keep the most typical good one, smooth
    it (keeping the precise hand/arm data) - and offer it for review.

    Phase 1: every check (consensus, agreement, spread against the other signs) runs BEFORE anything is
    written, the result is stored with the recording, and each recording enters the lexicon as a PENDING
    version. Nothing the feeder makes plays until you approve it on the review page; a sign that already
    plays keeps playing its current recording meanwhile. No recording is overwritten.
    """
    poses, library = _cfg["poses"], _cfg["library"]
    if poses is None:
        raise HTTPException(500, "Feeder is not set up.")
    signs_dir = Path(poses).parent
    if lexicon.load_for_playback(signs_dir)[0] is None:
        raise HTTPException(409, "The quality gate is not set up yet: run server\\migrate.bat once (it takes a "
                                 "backup first), then press this button again.")
    data = json.loads(library.path.read_text(encoding="utf-8"))
    known = {s["id"]: s for s in data["signs"]}
    by_word = {}  # a dataset label that is already a library word/gloss/id fills that sign instead of making a duplicate
    for sg in data["signs"]:
        for w in list(sg.get("words", [])) + [sg.get("gloss", "")]:
            if w:
                by_word.setdefault(normalize(w), sg["id"])
    merged = getattr(library, "entries", {}) or {}
    planned, skipped = [], []
    profiles = signer_profiles() if lift else {}
    for d in sorted(p for p in TAKES.iterdir() if p.is_dir()) if TAKES.exists() else []:
        takes, files = [], []
        for f in d.glob("*.json"):
            if f.name.endswith(".src.json"):
                continue
            try:
                takes.append(json.loads(f.read_text(encoding="utf-8")))
                files.append(f)
            except Exception:
                continue
        if not takes:
            continue
        idx, rep = datasets.consensus(takes, min_score)
        label = takes[0]["label"]
        if idx is None:
            skipped.append({"id": d.name, "label": label, "score": max(t["score"] for t in takes)})
            continue
        best = takes[idx]
        aliases = sorted({a for t in takes for a in t.get("aliases", [])})
        # A folder named exactly after a sign id (to_record/feed/lec_programming, made by tools/feed_found.py)
        # fills THAT sign - including the lecture-plan signs, which live outside library.json.
        target = label if (label in merged or label in known) else by_word.get(normalize(label))
        for a in aliases:
            target = target or by_word.get(normalize(a)) or (slug(a) if slug(a) in known else None)
        target = target or d.name
        if target.startswith("letter-"):
            continue                       # the fingerspelling letters are not made here
        signers = sorted({t.get("signer", "") for t in takes if t.get("signer")})
        # One video only (a dictionary clip, tools/feed_found.py): cut its standing-still start and end.
        best_frames, arm_model = best["frames"], {"method": "video-2d", "reason": "3D lift switched off"}
        if lift:   # before trimming: the source layer lines up with the take frame for frame
            best_frames, arm_model = lift_arms(best_frames, _load_source(files[idx]), profiles.get(best.get("signer") or ""))
        shaped = datasets.trim_idle(best_frames) if len(takes) == 1 else best_frames
        clip = {"takes_dir": d.name, "fps": 25, "frames": smooth(shaped), "source": f"dataset:{best['source']}",
                "dataset_score": best["score"], "takes": len(takes), "agreeing_takes": rep["used"], "spread": rep["spread"],
                "signers": signers, "created": "feeder"}
        if best.get("tracker"):
            clip["tracker"] = best["tracker"]
        clip["arm_model"] = arm_model
        entry = None
        if target not in known and target not in merged:
            # ΑΠΟ_ΠΑΝΩ -> "απο πανω": a phrase people can actually type (the matcher handles both anyway)
            words = sorted({label.lower().replace("_", " "), normalize(label).replace("_", " ")}
                           | {a.lower().replace("_", " ") for a in aliases})
            entry = {"id": target, "gloss": label.upper(), "words": words, "pack": "dataset"}
            known[target] = entry
        planned.append({"target": target, "label": label, "clip": clip, "entry": entry, "rep": rep, "best": best,
                        "takes": len(takes), "signers": signers})

    # 1. The quality checks, for every sign, before anything is written.
    spreads = sorted(p["rep"]["spread"] for p in planned if p["rep"]["spread"] is not None)
    typical = spreads[len(spreads) // 2] if spreads else None
    for p in planned:
        doubts = []
        if p["rep"]["used"] < 2:
            doubts.append("fewer than 2 takes agree (nothing to compare it with)")
        if typical and p["rep"]["spread"] is not None and p["rep"]["spread"] > 1.6 * typical:
            doubts.append("its takes disagree much more than usual")
        p["doubts"] = doubts

    # 2. Only now: each result becomes a PENDING version, with its checks stored beside it.
    results = []
    for p in planned:
        clip = dict(p["clip"], doubtful=bool(p["doubts"]), doubts=p["doubts"])
        prov = lexicon_migrate.provenance_of(clip, f"{p['target']}.json")
        quality = {"dataset_score": p["best"]["score"], "takes": p["takes"], "agreeing_takes": p["rep"]["used"],
                   "spread": p["rep"]["spread"], "doubts": p["doubts"],
                   "doubtful": lexicon.fact(bool(p["doubts"]), "recorded", "feeder checks at finalize, before writing")}
        v, created = lexicon.add_recording(signs_dir, p["target"], clip, prov, quality, created_by="feeder",
                                           library_entry=p["entry"])
        results.append({"id": p["target"], "label": p["label"], "score": p["best"]["score"], "takes": p["takes"],
                        "agree": p["rep"]["used"], "outliers": len(p["rep"]["outliers"]), "spread": p["rep"]["spread"],
                        "signers": len(p["signers"]), "doubtful": bool(p["doubts"]), "doubts": p["doubts"],
                        "version": v["version"], "status": v["status"], "pose": "/" + v["file"], "new": created})
    library.reload()
    made = sorted(results, key=lambda r: (not r["doubtful"], r["label"]))
    return {"made": len(made), "pending": sum(r["new"] for r in made), "unchanged": sum(not r["new"] for r in made),
            "doubtful": sum(r["doubtful"] for r in made), "skipped_low_quality": len(skipped),
            "signs": made[:1000], "low": skipped[:200]}


@router.delete("/sign/{sign_id}")
def remove_sign(sign_id: str, version: int = 0):
    """Reject a feeder result in the review list. Phase 1: the version is marked rejected (it can never play);
    no file is deleted, and re-running the feeder will not bring the same motion back."""
    if not SIGN_ID.match(sign_id):
        raise HTTPException(400, "Bad id.")
    signs_dir = Path(_cfg["poses"]).parent
    lx = lexicon.load_for_playback(signs_dir)[0]
    rec = (lx or {}).get("signs", {}).get(sign_id)
    if not rec:
        raise HTTPException(404, "That sign is not in the lexicon.")
    if not version:
        pend = [v for v in rec["versions"] if v["status"] == "pending"]
        if not pend:
            raise HTTPException(400, "No pending version to reject; use the review page.")
        version = max(v["version"] for v in pend)
    try:
        lexicon.review(signs_dir, sign_id, version, "reject", note="rejected in the feeder review list")
    except lexicon.LexiconError as e:
        raise HTTPException(400, str(e))
    _cfg["library"].reload()
    return {"ok": True, "rejected_version": version}
