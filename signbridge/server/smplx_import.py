"""Turn SignAvatars / Dicta-Sign SMPL-X motion files into signs our character can perform.

Why this exists
---------------
The SignAvatars dataset gives, for every sign, the JOINT ANGLES of a 3D body fitted to the
original video - not pixels. That is the same kind of data our avatar already plays, so no
tracking is involved: no MediaPipe, no RTMPose, and none of the failures that happen when a
signer's two hands touch. For the 889 Greek signs in the HamNoSys subset this is research
grade motion that we could never recover from a 320x240 video ourselves.

What a .pkl holds (confirmed against the authors' own vis.py)
------------------------------------------------------------
    smplx : (frames, 182) float32, split exactly like this
        [  0:  3) global orientation      [  3: 66) body pose, 21 joints x 3
        [ 66:111) left hand, 15 x 3       [111:156) right hand, 15 x 3
        [156:159) jaw                     [159:169) body shape (constant per clip)
        [169:179) face expression         [179:182) camera translation
    All rotations are axis-angle, in each joint's own parent frame.

Why the rotations can be copied across
--------------------------------------
SMPL-X and VRM 1.0 use the same convention: Y up, X to the model's left, Z out of the model's
chest, and a T-pose as the rest pose. So a local joint rotation means the same thing in both
skeletons, and we only have to rename the joints. Where a particular character's rest pose is
not a perfect T-pose there will be a small residual error; that is the part a signer has to
look at and judge.

Safety: these .pkl files come from outside, and unpickling normally lets a file run whatever
it likes. The loader below refuses every global except the array reconstructors, and never
imports torch (the two torch fields in these files are flags we do not read).

Usage (from the server folder):
    python smplx_import.py --pkl-dir "C:\\signdata\\signavatars\\hamnosys_pkls_cropFalse_shapeTrue"
    python smplx_import.py --pkl-dir ... --only gsl_100,gsl_145 --dry-run
"""
import argparse
import json
import pickle
import sys
import unicodedata
from pathlib import Path

import numpy as np

import lexicon
import lexicon_migrate
import retarget

BASE = Path(__file__).resolve().parent
POSES = BASE / "signs" / "poses"
LIBRARY = BASE / "signs" / "library.json"
META = BASE / "signs" / "meta" / "dictasign_gsl.json"

# ---------------------------------------------------------------------------------------
# 1. Reading the file without letting it run anything
# ---------------------------------------------------------------------------------------
_ARRAY_GLOBALS = {
    ("collections", "OrderedDict"),
    ("numpy.core.multiarray", "_reconstruct"),
    ("numpy._core.multiarray", "_reconstruct"),
    ("numpy", "ndarray"),
    ("numpy", "dtype"),
}


def _stub(*_a, **_k):
    """Stands in for a torch tensor. The fields that need torch are flags we never read."""
    return None


class SafeUnpickler(pickle.Unpickler):
    """Builds numpy arrays and nothing else. Any other global raises instead of running."""

    def find_class(self, module, name):
        if (module, name) in _ARRAY_GLOBALS:
            return super().find_class(module, name)
        if module == "torch" or module.startswith("torch."):
            return _stub          # never imported, never executed
        raise pickle.UnpicklingError(f"refused to build {module}.{name} from a data file")


def read_pkl(path: Path) -> dict:
    with open(path, "rb") as f:
        return SafeUnpickler(f).load()


# ---------------------------------------------------------------------------------------
# 2. SMPL-X layout and the joint names it lines up with
# ---------------------------------------------------------------------------------------
SMPLX = {"global": (0, 3), "body": (3, 66), "left_hand": (66, 111), "right_hand": (111, 156),
         "jaw": (156, 159), "betas": (159, 169), "expression": (169, 179), "transl": (179, 182)}
WIDTH = 182

# body_pose row -> VRM humanoid bone. The row number is the SMPL-X joint index minus one
# (row 0 is joint 1, the left hip). Legs are left out: the dataset freezes them and our
# character is only ever seen from the chest up.
BODY_BONES = {
    2: "spine", 5: "chest", 8: "upperChest",
    11: "neck", 14: "head",
    12: "leftShoulder", 13: "rightShoulder",
    15: "leftUpperArm", 16: "rightUpperArm",
    17: "leftLowerArm", 18: "rightLowerArm",
    19: "leftHand", 20: "rightHand",
}

# MANO's 15 finger joints, in order, -> the VRM 1.0 finger bone names.
FINGER_ORDER = ["Index", "Middle", "Little", "Ring", "Thumb"]      # MANO: index, middle, pinky, ring, thumb
FINGER_JOINTS = {
    "Index": ["IndexProximal", "IndexIntermediate", "IndexDistal"],
    "Middle": ["MiddleProximal", "MiddleIntermediate", "MiddleDistal"],
    "Little": ["LittleProximal", "LittleIntermediate", "LittleDistal"],
    "Ring": ["RingProximal", "RingIntermediate", "RingDistal"],
    "Thumb": ["ThumbMetacarpal", "ThumbProximal", "ThumbDistal"],
}
# SMPL-X stores finger poses RELATIVE TO MANO's average relaxed hand ("flat_hand_mean=False",
# which is what SignAvatars' own viewer uses). Zero in the file does not mean a flat hand, it
# means the average loose curl - so that average has to be added back before the rotations
# mean anything to our avatar. Without it every finger is about 25-45 degrees too straight
# and carries a constant sideways twist, which is the "fingers move strangely" effect.
# These 45 numbers are MANO's published right-hand mean pose (Romero et al. 2017, the same
# constant used by SMPLer-X / SMPLest-X); the left hand is its mirror image (y and z negated).
HANDS_MEAN_RIGHT = np.array([
    [0.11167871, -0.04289218, 0.41644183], [0.10881133, 0.06598568, 0.75622],
    [-0.09639297, 0.09091566, 0.18845929], [-0.11809504, -0.05094385, 0.5295845],
    [-0.14369841, -0.0552417, 0.7048571], [-0.01918292, 0.09233685, 0.3379135],
    [-0.45703298, 0.19628395, 0.6254575], [-0.21465237, 0.06599829, 0.50689423],
    [-0.36972436, 0.06034463, 0.07949023], [-0.1418697, 0.08585263, 0.63552827],
    [-0.3033416, 0.05788098, 0.6313892], [-0.17612089, 0.13209307, 0.37335458],
    [0.8509643, -0.27692273, 0.09154807], [-0.49983943, -0.02655647, -0.05288088],
    [0.5355592, -0.04596104, 0.27735803],
])
HANDS_MEAN_LEFT = HANDS_MEAN_RIGHT * np.array([1.0, -1.0, -1.0])

HAND_BONES = {}   # row in a 15x3 hand pose -> bone name without the side
for _i, _f in enumerate(FINGER_ORDER):
    for _j, _b in enumerate(FINGER_JOINTS[_f]):
        HAND_BONES[_i * 3 + _j] = _b


def axis_angle_to_quat(v):
    """(..., 3) axis-angle -> (..., 4) quaternion as x, y, z, w."""
    v = np.asarray(v, dtype=np.float64).reshape(-1, 3)
    ang = np.linalg.norm(v, axis=1)
    out = np.zeros((v.shape[0], 4))
    out[:, 3] = 1.0
    moving = ang > 1e-8
    half = ang[moving] / 2.0
    out[moving, :3] = v[moving] / ang[moving, None] * np.sin(half)[:, None]
    out[moving, 3] = np.cos(half)
    return out


def _round(q, nd=5):
    return [round(float(x), nd) for x in q]


def frames_from_smplx(smplx: np.ndarray, add_hand_mean: bool = True):
    """(frames, 182) -> [{ "q": { bone: [x, y, z, w] } }], one entry per frame."""
    a, b = SMPLX["body"]
    body = smplx[:, a:b].reshape(len(smplx), 21, 3)
    la, lb = SMPLX["left_hand"]
    ra, rb = SMPLX["right_hand"]
    lh = smplx[:, la:lb].reshape(len(smplx), 15, 3)
    rh = smplx[:, ra:rb].reshape(len(smplx), 15, 3)
    if add_hand_mean:
        lh = lh + HANDS_MEAN_LEFT
        rh = rh + HANDS_MEAN_RIGHT
    out = []
    for t in range(len(smplx)):
        q = {}
        bq = axis_angle_to_quat(body[t])
        for row, bone in BODY_BONES.items():
            q[bone] = _round(bq[row])
        for side, data in (("left", lh), ("right", rh)):
            hq = axis_angle_to_quat(data[t])
            for row, bone in HAND_BONES.items():
                q[f"{side}{bone}"] = _round(hq[row])
        out.append({"q": q})
    return out


# ---------------------------------------------------------------------------------------
# 3. Cutting off the still parts at both ends
# ---------------------------------------------------------------------------------------
ARM_COLS = None   # filled in below: the columns that describe the arms and the hands


def _arm_cols():
    global ARM_COLS
    if ARM_COLS is None:
        ARM_COLS = np.r_[SMPLX["body"][0]:SMPLX["body"][1],
                         SMPLX["left_hand"][0]:SMPLX["right_hand"][1]]
    return ARM_COLS


def motion_profile(smplx: np.ndarray) -> np.ndarray:
    """How much the arms and hands move between one frame and the next."""
    d = np.abs(np.diff(smplx[:, _arm_cols()], axis=0)).mean(axis=1)
    return np.concatenate([[0.0], d])


def rest_distance(smplx: np.ndarray, k: int = 3) -> np.ndarray:
    """How far each frame is from the signer's resting pose.

    A clip from the dataset starts and ends with the signer at rest, so the average of the
    first and last few frames is a good picture of that rest. Measuring against it is what
    tells us where the SIGN is - which "how much is moving" does not, because lowering the
    arms back into your lap is movement too, and it was leaving the hands folded over each
    other at the end of every clip.
    """
    cols = _arm_cols()
    k = max(1, min(k, len(smplx) // 4))
    ref = (smplx[:k, cols].mean(axis=0) + smplx[-k:, cols].mean(axis=0)) / 2.0
    return np.abs(smplx[:, cols] - ref).mean(axis=1)


def _span(score: np.ndarray, share: float, pad: int, n: int, share_end: float = None):
    """First and last frame worth keeping, by a share of the 90th percentile of `score`.

    The two ends get different thresholds on purpose. A sign BEGINS gently - the hand lifts
    out of rest - so cutting there with a high threshold would behead the sign. It ENDS by the
    hands dropping back into the lap, which is not part of the sign at all and is where our
    character's hands were ending up folded through each other, so that end is cut earlier.
    """
    busy = float(np.percentile(score, 90))
    if busy <= 0:
        return None
    live = np.where(score > share * busy)[0]
    if not len(live):
        return None
    start = int(live[0])
    tail = np.where(score > (share_end if share_end is not None else share) * busy)[0]
    end = int(tail[-1]) if len(tail) and tail[-1] >= start else int(live[-1])
    return max(0, start - pad), min(n, end + pad + 1)


# A rough adult skeleton (metres, T-pose, X to the signer's left, Y up, Z forward) - enough to
# tell where the wrists are relative to the hips. Exact proportions do not matter for that.
_CHAIN_OFFSETS = {        # SMPL-X joint -> (parent joint, offset from the parent)
    3: (0, (0.0, 0.11, 0.0)), 6: (3, (0.0, 0.13, 0.0)), 9: (6, (0.0, 0.05, 0.0)),
    13: (9, (0.07, 0.11, 0.0)), 16: (13, (0.12, 0.03, 0.0)), 18: (16, (0.26, 0.0, 0.0)), 20: (18, (0.25, 0.0, 0.0)),
    14: (9, (-0.07, 0.11, 0.0)), 17: (14, (-0.12, 0.03, 0.0)), 19: (17, (-0.26, 0.0, 0.0)), 21: (19, (-0.25, 0.0, 0.0)),
}


def _rotmats(aa: np.ndarray) -> np.ndarray:
    """(..., 3) axis-angle -> (..., 3, 3) rotation matrices (Rodrigues)."""
    th = np.linalg.norm(aa, axis=-1, keepdims=True)
    k = aa / np.maximum(th, 1e-12)
    x, y, z = k[..., 0], k[..., 1], k[..., 2]
    zero = np.zeros_like(x)
    K = np.stack([np.stack([zero, -z, y], -1), np.stack([z, zero, -x], -1), np.stack([-y, x, zero], -1)], -2)
    th = th[..., None]
    return np.eye(3) + np.sin(th) * K + (1 - np.cos(th)) * (K @ K)


def wrist_heights(smplx: np.ndarray) -> np.ndarray:
    """(frames, 2): height of the left and right wrist above the pelvis, in metres, for every
    frame - forward kinematics through spine, collar bone, shoulder and elbow."""
    a, b = SMPLX["body"]
    body = smplx[:, a:b].reshape(len(smplx), 21, 3)
    R = {0: np.broadcast_to(np.eye(3), (len(smplx), 3, 3))}
    P = {0: np.zeros((len(smplx), 3))}
    for j in sorted(_CHAIN_OFFSETS):
        parent, off = _CHAIN_OFFSETS[j]
        P[j] = P[parent] + R[parent] @ np.array(off)
        R[j] = R[parent] @ _rotmats(body[:, j - 1])
    return np.stack([P[20][:, 1], P[21][:, 1]], axis=1)


def signing_span(smplx: np.ndarray, pad: int = 2):
    """First and last frame where a hand is up in the signing space.

    Signers rest with their hands in their lap; the sign happens above that. Cutting at the
    moment both wrists have sunk back down removes the hands-folded-in-the-lap ending (which
    our character would otherwise act out, fingers through each other) and lets the avatar
    return to ITS OWN rest instead. The bar sits a quarter of the way from the clip's lowest
    to its highest hand position, so low signs near the waist still count as signing.
    """
    hy = wrist_heights(smplx).max(axis=1)
    lo, hi = float(np.percentile(hy, 5)), float(np.percentile(hy, 95))
    if hi - lo < 0.06:          # the hands barely rise: nothing to learn from height
        return None
    up = np.where(hy > lo + max(0.04, 0.25 * (hi - lo)))[0]
    if not len(up):
        return None
    return max(0, int(up[0]) - pad), min(len(smplx), int(up[-1]) + pad + 1)


def trim(smplx: np.ndarray, pad: int = 3, share: float = 0.18):
    """Cut the clip down to the sign itself.

    First choice is the distance from the resting pose. If the ends of the clip are not a
    rest - some clips arrive already trimmed - that reference is meaningless, and we fall
    back to where the movement is. The yardstick in both cases is the 90th percentile rather
    than the single largest frame, so one glitchy frame cannot raise the bar above the real
    signing.
    """
    n = len(smplx)
    if n < 8:
        return 0, n
    a, b = _trim_by_pose(smplx, pad, share)
    # then never keep the part where both hands are back down in the lap
    sp = signing_span(smplx)
    if sp:
        a2, b2 = max(a, sp[0]), min(b, sp[1])
        if b2 - a2 >= max(6, int(0.25 * n)):
            a, b = a2, b2
    # and finally drop most of the way up from the lap and most of the way back down to it
    ph = phases(smplx)
    if ph:
        a2, b2 = max(a, ph[0]), min(b, ph[1])
        if b2 - a2 >= max(6, int(0.2 * n)):
            a, b = a2, b2
    return a, b


def phases(smplx: np.ndarray, keep_rise: float = 0.35, keep_fall: float = 0.10):
    """Where the sign really starts and ends, from how the hands travel.

    A recorded sign has three parts: the hands come UP from the lap (preparation), the sign itself, and
    the hands go back DOWN (retraction). The first and last part belong to the signer sitting in a chair,
    not to the sign. Played on our character they are the reason clips began and ended with the hands
    folded at the belly. We keep the last part of the way up, and stop right where the way down begins:
    the clip then ends on the sign's own final posture, which is what gets held at the end of a phrase
    and what the next sign starts from. The character adds the way up and down with its own motion.

    Each part is measured on its own scale: "the way down" is the final UNINTERRUPTED descent, so a sign
    that moves downward and holds there (the hold interrupts the descent) keeps that movement.
    Returns (first, last + 1) or None when the clip does not start and end at rest."""
    n = len(smplx)
    if n < 12:
        return None
    hy = wrist_heights(smplx).max(axis=1)
    k = np.ones(5) / 5.0
    h = np.convolve(np.pad(hy, 2, mode="edge"), k, mode="valid")          # light smoothing
    rng = float(h.max() - h.min())
    if rng < 0.08:
        return None
    step, eps = 3, 0.006                                                   # "still moving" = > 6 mm in 3 frames
    lo0, lo1 = float(h[:3].mean()), float(h[-3:].mean())
    first, last = 0, n
    # the way up: from where the hands leave rest to where they stop rising
    s0 = next((t for t in range(n) if h[t] > lo0 + 0.08 * rng), None)
    if s0 is not None:
        t = s0
        while t + step < n and h[t + step] - h[t] > eps:
            t += 1
        top = min(n - 1, t + step - 1)
        amp = float(h[top] - lo0)
        if amp >= 0.06:
            first = next((u for u in range(s0, top + 1) if h[u] >= lo0 + keep_rise * amp), s0)
            first = max(0, first - 1)
    # the way down: walk back from the end over the final uninterrupted descent
    e0 = next((t for t in range(n - 1, -1, -1) if h[t] > lo1 + 0.08 * rng), None)
    if e0 is not None:
        t = e0
        while t - step >= 0 and h[t - step] - h[t] > eps:
            t -= 1
        top = max(0, t - step + 1)
        amp = float(h[top] - lo1)
        if amp >= 0.06:
            last = next((u for u in range(top, e0 + 1) if h[u] <= h[top] - keep_fall * amp), e0) + 1
    if first == 0 and last == n:
        return None
    return first, last


def _trim_by_pose(smplx: np.ndarray, pad: int, share: float):
    n = len(smplx)
    d = rest_distance(smplx)
    trustworthy = d.max() > 0 and float(d[:3].mean()) < 0.4 * float(d.max())
    if trustworthy:
        span = _span(d, 0.22, pad, n, share_end=0.45)
        if span and span[1] - span[0] >= max(6, int(0.25 * n)):
            return span
    span = _span(motion_profile(smplx), share, pad, n)
    return span or (0, n)


# ---------------------------------------------------------------------------------------
# 4. Names
# ---------------------------------------------------------------------------------------
def normalize(text: str) -> str:
    t = unicodedata.normalize("NFD", (text or "").lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return t.replace("ς", "σ").strip()


def words_for(gloss: str):
    """'ΑΓΟΡΙ' -> ['αγορι'], 'ΠΑΩ_ΣΠΙΤΙ' -> ['παω σπιτι'], 'ΓΙΑΤΡΟΣ(2)' -> ['γιατρος'].

    One form is enough: the matcher strips accents and final sigma from both the library and
    the text it is given, so 'αγόρι' typed by a person still finds 'αγορι' here. The glosses
    are written in capitals without accents, so there is no accented form to recover anyway.
    """
    g = gloss.split("(")[0].strip().replace("_", " ").strip().lower()
    return [g] if g else []


def ours_to_write(pose: Path) -> bool:
    """May this importer write to that pose file?

    Yes when nothing is there, and yes when what is there came from this importer before (so a
    re-run with --overwrite replaces it in place instead of leaving a second copy behind under
    a different name). Never when the feeder built it or somebody recorded it by hand.
    """
    if not pose.exists():
        return True
    try:
        src = json.loads(pose.read_text(encoding="utf-8")).get("source", "")
    except Exception:
        return False
    return str(src).startswith("dictasign:")


IMPORT_VERSION = 2        # 1 = joint angles copied across; 2 = position-based (retarget.py)
CONFIG = BASE / "signs" / "meta" / "smplx_import.json"   # remembers where the .pkl files are, for automatic re-imports
USUAL_FOLDERS = [r"C:\signdata\signavatars\hamnosys_pkls_cropFalse_shapeTrue"]


def convert(pkl: Path, info: dict, fps: int):
    d = read_pkl(pkl)
    smplx = d.get("smplx")
    if not isinstance(smplx, np.ndarray) or smplx.ndim != 2 or smplx.shape[1] != WIDTH:
        raise ValueError(f"{pkl.name}: expected an (N, {WIDTH}) smplx array")
    a, b = trim(smplx)
    # Position-based frames (see retarget.py): where the hands are, which way they face, what the fingers do -
    # performed by the character with its own arms, so it holds for any character's proportions.
    frames, idle = retarget.frames(smplx, a, b)
    return {
        "fps": fps,
        "frames": frames,
        "idle": idle,                 # arms this sign does not use: they hang at rest
        "importer": IMPORT_VERSION,
        "gloss": info["gloss"],
        "hamnosys": info.get("hamnosys", ""),
        "source": f"dictasign:{pkl.stem}",
        "dataset": "SignAvatars / Dicta-Sign (non-commercial research)",
        "video": info.get("video"),
        "angles": sorted(info.get("angles", {})),
        "frames_total": int(len(smplx)),
        "trimmed": [int(a), int(b)],
        "created": "smplx_import",
    }


def main():
    ap = argparse.ArgumentParser(description="SignAvatars SMPL-X motion -> SignBridge signs")
    ap.add_argument("--pkl-dir", required=True, help="folder with the gsl_*.pkl files")
    ap.add_argument("--meta", default=str(META), help="dictasign_gsl.json (gsl id -> gloss)")
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--only", default="", help="comma separated ids, e.g. gsl_100,gsl_145")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--overwrite", action="store_true", help="replace signs that already have a recording")
    ap.add_argument("--dry-run", action="store_true", help="say what would happen, write nothing")
    args = ap.parse_args()
    run(args)


def run(args, say=print):
    """The import itself. args needs: pkl_dir, meta, fps, only, limit, overwrite, dry_run."""
    meta_path = Path(args.meta)
    if not meta_path.is_file():
        sys.exit(f"Cannot find {meta_path}")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    src = Path(args.pkl_dir).expanduser()
    if not src.is_dir():
        sys.exit(f"Cannot find the folder {src}")

    wanted = {w.strip() for w in args.only.split(",") if w.strip()}
    ids = sorted(k for k in meta if (not wanted or k in wanted))
    if args.limit:
        ids = ids[:args.limit]

    data = json.loads(LIBRARY.read_text(encoding="utf-8"))
    known_ids = {s["id"] for s in data["signs"]}
    # Which library entry, if any, already claims this word - and does it have a recording yet?
    # The library ships with placeholder entries (ΑΥΡΙΟ, ΠΗΓΑΙΝΩ, ...) that have no motion at
    # all; a sign whose gloss matches one of those should FILL it rather than sit beside it
    # under a name nothing will ever look up.
    entry_for = {}
    for s in data["signs"]:
        for w in list(s.get("words", [])) + [s.get("gloss", "")]:
            if w:
                entry_for.setdefault(normalize(w), s["id"])
    known_words = set(entry_for)

    POSES.mkdir(parents=True, exist_ok=True)
    made, already, missing, failed, filled, new_entries = [], [], [], [], [], 0
    lex_mode = lexicon.load_for_playback(BASE / "signs")[0] is not None
    for n, key in enumerate(ids, 1):
        pkl = src / f"{key}.pkl"
        if not pkl.is_file():
            missing.append(key)
            continue
        gloss = meta[key]["gloss"]
        ds_id = "ds-" + key.split("_", 1)[1]
        # Does an existing entry already stand for this word?
        claimed = next((entry_for[w] for w in words_for(gloss) if w in entry_for), None)
        if lex_mode:
            # Phase 1: never overwrite, never activate. The motion becomes a PENDING version of the sign that
            # owns the word (or of a new ds-<n> sign), and waits for review. Same motion twice = no new version.
            sign_id = claimed or ds_id
            try:
                clip = convert(pkl, meta[key], args.fps)
            except Exception as e:
                failed.append((key, str(e)[:120]))
                continue
            entry = None
            if not claimed and sign_id not in known_ids:
                entry = {"id": sign_id, "gloss": gloss.upper(), "words": words_for(gloss), "pack": "dictasign"}
            if args.dry_run:
                made.append((sign_id, clip["gloss"], len(clip["frames"])))
                continue
            prov = lexicon_migrate.provenance_of(clip, f"{sign_id}.json")
            ev = {"hamnosys": clip.get("hamnosys")} if clip.get("hamnosys") else {}
            v, created = lexicon.add_recording(BASE / "signs", sign_id, clip, prov, ev,
                                               created_by=f"smplx_import {IMPORT_VERSION}", library_entry=entry)
            if created:
                made.append((sign_id, clip["gloss"], len(clip["frames"])))
                if entry:
                    known_ids.add(sign_id)
                    entry_for.setdefault(normalize(gloss), sign_id)
                    new_entries += 1
            else:
                already.append(sign_id)
            continue
        fills_a_gap = bool(claimed) and ours_to_write(POSES / f"{claimed}.json")
        sign_id = claimed if fills_a_gap else ds_id
        out = POSES / f"{sign_id}.json"
        if out.exists() and not args.overwrite:
            already.append(sign_id)
            continue
        try:
            clip = convert(pkl, meta[key], args.fps)
        except Exception as e:                       # one bad file must not stop 889
            failed.append((key, str(e)[:120]))
            continue
        clip["id"] = sign_id
        if not args.dry_run:
            out.write_text(json.dumps(clip, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        made.append((sign_id, clip["gloss"], len(clip["frames"])))
        if fills_a_gap:
            filled.append((sign_id, gloss))
        elif sign_id not in known_ids and not any(normalize(w) in known_words for w in words_for(gloss)):
            data["signs"].append({"id": sign_id, "gloss": gloss.upper(), "words": words_for(gloss),
                                  "pack": "dictasign"})
            known_ids.add(sign_id)
            for w in words_for(gloss):
                entry_for.setdefault(normalize(w), sign_id)
            known_words.update(normalize(w) for w in words_for(gloss))
            new_entries += 1
        if n % 100 == 0:
            print(f"  {n}/{len(ids)} ...", flush=True)

    if not args.dry_run and made and not lex_mode:      # with the lexicon, entries were added by its writer
        LIBRARY.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    if not args.dry_run:
        try:
            CONFIG.write_text(json.dumps({"pkl_dir": str(src), "importer": IMPORT_VERSION}), encoding="utf-8")
        except OSError:
            pass
    if say is not print:
        say(f"converted {len(made)} signs ({len(failed)} failed, {len(missing)} not in the folder)")
        return len(made)

    print(f"\nconverted      : {len(made)}")
    print(f"new vocabulary : {new_entries} words added to the library")
    print(f"gaps filled    : {len(filled)} words that existed but had no recording")
    print(f"already there  : {len(already)} (use --overwrite to replace)")
    print(f"not in folder  : {len(missing)}")
    if failed:
        print(f"failed         : {len(failed)}  e.g. {failed[:3]}")
    for sign_id, gloss in filled[:10]:
        print(f"    filled  {sign_id:14s} {gloss}")
    for sign_id, gloss, nf in made[:6]:
        print(f"    made    {sign_id:14s} {gloss:22s} {nf} frames")
    if args.dry_run:
        print("\n(dry run: nothing was written)")


def stale_clips() -> int:
    """How many imported signs were made by an older version of this importer. Only the end of each file is
    read (that is where a clip says where it came from), so this stays quick with a thousand signs."""
    n = 0
    for p in POSES.glob("*.json"):
        try:
            with open(p, "rb") as f:
                f.seek(0, 2)
                f.seek(max(0, f.tell() - 3000))
                tail = f.read().decode("utf-8", "ignore")
        except OSError:
            continue
        if '"source":"dictasign:' in tail and f'"importer":{IMPORT_VERSION}' not in tail:
            n += 1
    return n


def pkl_folder():
    """Where the dataset's .pkl files are: remembered from the last import, else the usual place."""
    cands = []
    try:
        cands.append(json.loads(CONFIG.read_text(encoding="utf-8")).get("pkl_dir", ""))
    except Exception:
        pass
    for c in cands + USUAL_FOLDERS:
        if c and Path(c).is_dir() and any(Path(c).glob("gsl_*.pkl")):
            return Path(c)
    return None


def refresh_if_stale(say=print, after=None):
    """Called when the app starts: signs imported by an older importer are converted again, in the background,
    so an update of the program also updates the signs - nobody has to remember to run a command."""
    try:
        if lexicon.load_for_playback(BASE / "signs")[0] is not None:
            return False       # Phase 1: no silent re-imports; a re-import is explicit and lands as pending versions
        n = stale_clips()
        if not n:
            return False
        src = pkl_folder()
        if not src:
            say(f"{n} imported signs were made by an older version. To renew them run:  smplx_import.bat --pkl-dir <folder with the gsl_*.pkl files> --overwrite")
            return False
        say(f"Renewing {n} imported signs with the new, more accurate method (in the background, a few minutes)...")

        def work():
            try:
                a = argparse.Namespace(pkl_dir=str(src), meta=str(META), fps=25, only="", limit=0, overwrite=True, dry_run=False)
                run(a, say=say)
                if after:
                    after()
                say("Imported signs renewed. Reload the page (Ctrl+Shift+R).")
            except BaseException as e:      # includes sys.exit from run(): never take the app down
                say(f"Renewing the imported signs failed: {type(e).__name__}: {e}")
        import threading
        threading.Thread(target=work, daemon=True).start()
        return True
    except Exception as e:
        say(f"Could not check the imported signs: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    main()
