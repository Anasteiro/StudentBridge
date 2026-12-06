"""Clip conditioning: what a recorded sign looks like when it is played inside a sentence.

A dictionary recording is an ISOLATED sign. The signer starts with the hands down, raises them into signing space
(preparation), performs the sign (stroke), and drops them again (retraction): the three gesture phases of Kita, van
Gijn & van der Hulst (1998). Inside a sentence a fluent signer performs only the strokes; the hands travel straight
from one sign to the next (movement epenthesis), which the avatar already synthesises (motion.js: inertialized,
distance-timed transitions). Playing the preparation and the retraction as well made every sign rise and fall, and
made the signer far too slow to follow speech (MEASUREMENTS.md, task 13).

Tracked video also loses a hand for a few frames (it leaves the 320x240 picture, or the tracker drops it). The avatar
then froze that arm on a stale target and relaxed its fingers, then snapped back when the hand returned.

    prepare(clip) -> new clip:   1. fill_gaps: interior gaps interpolated, edges held (per side, arm and hand)
                                 2. smooth_hands: zero-phase smoothing of tracked hand points (SB_HAND_SMOOTH, frames)
                                 3. stroke_window: preparation / retraction cut off (only when the clip has them)
The file on disk is never changed: the server conditions a clip when it serves it (app.py /poses) and when it works
out how long it plays (matcher._pose_ms), so playback, catch-up timing and every evaluation agree.
SB_CLIPPREP=off turns all of it off; SB_STROKES=off keeps gap filling but plays whole clips.
A face track recorded separately (signs/faces/<id>.json, 52 ARKit-style blendshapes from the source video) is merged in
as each frame's "f" before trimming, so it stays frame-aligned with the hands; SB_FACES=off leaves it out.

Units: arm targets a[side].t are wrist positions relative to the shoulder in arm lengths, y up. A hanging arm is at
y ~ -1.0; the median signing height of the library is about -0.23 (research/tools/phases.py).
"""
from __future__ import annotations

import math
import os

SIDES = ("Right", "Left")
REST_Y = -0.80          # below this the hand is resting / hanging, not signing (library: signing p5 = -0.61)
TRAVEL_MAX_S = 0.32     # at most this much rising/falling travel is cut beyond the rest band
TRAVEL_MARGIN = 0.15    # travel is only cut while the hand is still this far below the sign's own level
MIN_STROKE_S = 0.40     # never leave less than this ...
MIN_STROKE_SHARE = 0.35  # ... or less than this share of the clip
KEEP_FRAMES = 1         # keep one frame of approach / departure so the transition lands on a moving hand
# In-sentence tempo of an ISOLATED (citation-form) recording: ASL dialogue signs are 24.6-44.6 % shorter than the same
# signs in isolation (motion capture, Neidle et al.); 1.3 = 23 % shorter, just under the smallest measured reduction.
# Signs cut out of continuous sentences (the CERTH GSL dataset, "dataset:" sources) are already at that tempo: 1.0.
CITATION_TEMPO = 1.3


def tempo_for(clip: dict) -> float:
    src = str(clip.get("source", ""))
    return 1.0 if src.startswith("dataset:") or str(clip.get("id", "")).startswith("letter-") else CITATION_TEMPO


def enabled() -> bool:
    return os.environ.get("SB_CLIPPREP", "on").lower() not in ("off", "0", "no")


def faces_enabled() -> bool:
    return enabled() and os.environ.get("SB_FACES", "on").lower() not in ("off", "0", "no")


def strokes_enabled() -> bool:
    return enabled() and os.environ.get("SB_STROKES", "on").lower() not in ("off", "0", "no")


# ---------------------------------------------------------------- gap filling
def _lerp(a, b, w):
    return [x + (y - x) * w for x, y in zip(a, b)]


def _blend_arm(a, b, w):
    out = dict(a if w < 0.5 else b)
    for k in ("t", "e"):
        if isinstance(a.get(k), list) and isinstance(b.get(k), list) and len(a[k]) == len(b[k]):
            out[k] = _lerp(a[k], b[k], w)
    if isinstance(a.get("l"), (int, float)) and isinstance(b.get("l"), (int, float)):
        out["l"] = a["l"] + (b["l"] - a["l"]) * w
    return out


def _valid(ch, v):
    if ch == "h":
        return isinstance(v, list) and len(v) == 63
    return isinstance(v, dict) and isinstance(v.get("t"), list) and len(v["t"]) == 3


def fill_gaps(frames: list) -> tuple[list, dict]:
    """Per side and channel ("a" arm target, "h" hand points): interpolate every interior gap, hold the first / last
    seen value over the leading / trailing gap. A gap between two hanging positions stays hanging (the avatar relaxes
    a hand below the hips), so a hand that really left the picture is not lifted into view."""
    frames = [dict(f) for f in frames]
    stats = {"interior": 0, "edge": 0, "frames_filled": 0}
    for ch in ("a", "h"):
        for side in SIDES:
            have = [i for i, f in enumerate(frames) if _valid(ch, (f.get(ch) or {}).get(side))]
            if not have or len(have) == len(frames):
                continue
            def put(i, v):
                d = dict(frames[i].get(ch) or {})
                d[side] = v
                frames[i][ch] = d
                stats["frames_filled"] += 1
            first, last = have[0], have[-1]
            v0, v1 = frames[first][ch][side], frames[last][ch][side]
            if first > 0:
                stats["edge"] += 1
            for i in range(first):
                put(i, v0)
            if last < len(frames) - 1:
                stats["edge"] += 1
            for i in range(last + 1, len(frames)):
                put(i, v1)
            for a, b in zip(have, have[1:]):
                if b - a < 2:
                    continue
                stats["interior"] += 1
                va, vb = frames[a][ch][side], frames[b][ch][side]
                for i in range(a + 1, b):
                    w = (i - a) / (b - a)
                    put(i, _lerp(va, vb, w) if ch == "h" else _blend_arm(va, vb, w))
    return frames, stats


# ---------------------------------------------------------------- stroke window
def _height(f):
    ys = [a["t"][1] for a in (f.get("a") or {}).values() if _valid("a", a)]
    return max(ys) if ys else None


def _speed(frames, i, j, fps):
    """Fastest wrist speed (arm lengths / s) between frames i and j (neighbours)."""
    if not (0 <= i < len(frames) and 0 <= j < len(frames)) or i == j:
        return 0.0
    best = 0.0
    for side in SIDES:
        a, b = (frames[i].get("a") or {}).get(side), (frames[j].get("a") or {}).get(side)
        if _valid("a", a) and _valid("a", b):
            best = max(best, math.dist(a["t"], b["t"]) * fps)
    return best


def _percentile(xs, q):
    s = sorted(xs)
    k = (len(s) - 1) * q
    lo = int(math.floor(k))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (k - lo)


def stroke_window(frames: list, fps: float = 25) -> tuple[int, int]:
    """(first, last) frame index of the stroke: the clip without its preparation and retraction.
    Returns the whole clip when it has none (already trimmed data, letters, a sign held low on purpose)."""
    n = len(frames)
    whole = (0, n - 1)
    if n < 4:
        return whole
    y = [_height(f) for f in frames]
    if any(v is None for v in y):
        return whole
    up = [v for v in y if v >= REST_Y]
    if len(up) < 3:                                # a sign made low (or a clip that never rises): leave it alone
        return whole
    level = _percentile(up, 0.6)                   # where this sign is performed (rest frames don't count)
    travel = max(1, round(TRAVEL_MAX_S * fps))

    def edge(order):
        """How many frames to cut from this end (order = frame indices walking inwards from the end)."""
        sp = lambda k: _speed(frames, order[k], order[k + 1], fps) if k + 1 < n else 0.0  # motion leaving step k
        k = 0                                      # 1. frames resting below the rest band
        while k < n and y[order[k]] < REST_Y:
            k += 1
        if k >= n:
            return 0
        start = k                                  # 2. travel out of rest: fast, still well below the sign's level
        while k < n - 1 and k - start < travel and y[order[k]] < level - TRAVEL_MARGIN and sp(k) > 0.6:
            k += 1
        if k == 0:
            return 0
        # the stroke starts where the approach settles: the slowest of the next few frames
        look = range(k, min(n - 1, k + 3))
        if look:
            k = min(look, key=sp)
        return max(0, k - KEEP_FRAMES)

    fwd = list(range(n))
    i0 = edge(fwd)
    i1 = n - 1 - edge(fwd[::-1])
    floor = max(round(MIN_STROKE_S * fps), math.ceil(MIN_STROKE_SHARE * len(up)))  # share of the ACTIVE part
    if i1 - i0 + 1 < floor:
        # too much would go: keep the rest-band cut only, then nothing
        r0 = 0
        while r0 < n and y[r0] < REST_Y:
            r0 += 1
        r1 = n - 1
        while r1 > r0 and y[r1] < REST_Y:
            r1 -= 1
        r0, r1 = max(0, r0 - KEEP_FRAMES), min(n - 1, r1 + KEEP_FRAMES)
        return (r0, r1) if r1 - r0 + 1 >= floor else whole
    return i0, i1


# ---------------------------------------------------------------- face track
FACE_MIN_CORR = 0.6   # below this the face track's alignment to the hands is not trusted (research/tools/face_extract.py)


def merge_face(frames: list, face: dict | None) -> tuple[list, list | None]:
    """Put a face track (signs/faces/<id>.json: ARKit-named blendshapes per pose frame) into the frames as "f".
    Frames where no face was seen get none (the avatar keeps the face it had). Returns (frames, keys)."""
    if not face or not isinstance(face.get("frames"), list) or len(face["frames"]) != len(frames):
        return frames, None
    if face.get("corr") is not None and face["corr"] < FACE_MIN_CORR:
        return frames, None
    keys = face.get("keys")
    if not isinstance(keys, list) or not keys:
        return frames, None
    out = []
    for f, row in zip(frames, face["frames"]):
        if isinstance(row, list) and len(row) == len(keys):
            f = dict(f)
            f["f"] = row
        out.append(f)
    return out, keys


# ---------------------------------------------------------------- whole clip
def prepare(clip: dict, face: dict | None = None) -> dict:
    """The clip as the avatar should play it inside a sentence (see module doc). Never mutates `clip`."""
    frames = clip.get("frames") or []
    if not enabled() or not frames or str(clip.get("id", "")).startswith("letter-"):
        return clip
    fps = clip.get("fps") or 25
    frames, face_keys = merge_face(frames, face)
    filled, gaps = fill_gaps(frames)
    filled = smooth_hands(filled, HAND_SMOOTH)
    i0, i1 = stroke_window(filled, fps) if strokes_enabled() else (0, len(filled) - 1)
    out = dict(clip)
    out["frames"] = filled[i0:i1 + 1]
    out["prep"] = {"from": i0, "to": i1, "of": len(frames), "gaps_filled": gaps["frames_filled"]}
    out["tempo"] = tempo_for(clip)
    if face_keys:
        out["face_keys"] = face_keys
        out["face_source"] = face.get("source")
    return out


# ---------------------------------------------------------------- hand-point noise
# Tracked hands (21 points per frame from video) carry frame-to-frame noise: STS clips' finger targets change direction
# about 4x as erratically as Dicta-Sign's (research/tools/finger_jitter.py). The avatar's finger easing hid it by
# lagging, and the lag cost hand-shape accuracy. A zero-phase Gaussian over time (the clip is known in full, so no
# lag) removes the noise first. sigma in frames at the clip's rate; only interior frames of a tracked run are moved.
HAND_SMOOTH = float(os.environ.get("SB_HAND_SMOOTH", "1.2"))   # SA1 sweep, see MEASUREMENTS.md; 0 = off


def smooth_hands(frames: list, sigma: float) -> list:
    """Frames with each side's hand points ("h") smoothed over time; runs are not smoothed across gaps."""
    if sigma <= 0 or not frames:
        return frames
    r = max(1, int(math.ceil(3 * sigma)))
    w = [math.exp(-0.5 * (k / sigma) ** 2) for k in range(-r, r + 1)]
    out = [dict(f) if isinstance(f, dict) else f for f in frames]
    for side in SIDES:
        ok = [isinstance(f, dict) and _valid("h", (f.get("h") or {}).get(side)) for f in frames]
        i = 0
        while i < len(frames):
            if not ok[i]:
                i += 1; continue
            j = i
            while j < len(frames) and ok[j]:
                j += 1
            for k in range(i, j):
                acc, tot = [0.0] * 63, 0.0
                for d in range(-r, r + 1):
                    if i <= k + d < j:
                        v = frames[k + d]["h"][side]; wd = w[d + r]; tot += wd
                        for n in range(63):
                            acc[n] += wd * v[n]
                h = dict(out[k].get("h") or {}); h[side] = [round(x / tot, 5) for x in acc]; out[k]["h"] = h
            i = j
    return out


# ---------------------------------------------------------------- serving
_cache: dict = {}


def load(path) -> dict:
    """The prepared clip for a pose file, cached until the file changes (it is re-recorded or repaired)."""
    import json
    from pathlib import Path
    p = Path(path)
    st = p.stat()
    # signs/faces/<id>.json, next to signs/poses/; a later version of the sign (poses/<id>.v2.json) is the same sign
    import re
    fp = p.parent.parent / "faces" / re.sub(r"\.v\d+\.json$", ".json", p.name)
    fst = fp.stat() if faces_enabled() and fp.is_file() else None
    key = (str(p), st.st_mtime_ns, st.st_size, enabled(), strokes_enabled(),
           fst and (fst.st_mtime_ns, fst.st_size))
    hit = _cache.get(str(p))
    if hit and hit[0] == key:
        return hit[1]
    face = None
    if fst:
        try:
            face = json.loads(fp.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            face = None
    clip = prepare(json.loads(p.read_text(encoding="utf-8")), face)
    if len(_cache) > 4096:
        _cache.clear()
    _cache[str(p)] = (key, clip)
    return clip
