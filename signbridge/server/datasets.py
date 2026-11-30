"""Dataset understanding for the feeder (pure functions, unit-tested in tests/test_feeder.py).

* read_table      - reads .xls / .xlsx / .csv / .tsv / .txt into rows of strings
* find_lemma_map  - finds a spreadsheet that names numbered sign folders (e.g. NTUA GSLL: folder "5-6" -> "cat")
* consensus       - compares all takes of one sign and picks the one the others agree with most
* smooth_frames   - light smoothing of avatar frames that keeps every field the player uses (b, h, a, e)
"""
import csv
import io
import re
import subprocess
import sys
from pathlib import Path

GREEK = re.compile(r"[Ͱ-Ͽἀ-῿]")
LATIN = re.compile(r"[A-Za-z]")
CLASS_LIKE = re.compile(r"^\d+([-_.]\d+)*$")
TABLE_EXT = {".xls", ".xlsx", ".csv", ".tsv", ".txt"}


# ---------- tables ----------
def _ensure(module: str, pip_name: str):
    """Imports a helper library, installing it into this Python once if it is missing."""
    try:
        return __import__(module)
    except ImportError:
        print(f"Installing {pip_name} (needed to read spreadsheets)...", flush=True)
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", pip_name], check=False)
        return __import__(module)


def cell_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    s = str(v).strip()
    return s[:-2] if re.fullmatch(r"\d+\.0", s) else s


def decode_bytes(raw: bytes) -> str:
    for enc in ("utf-8-sig", "cp1253", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def read_table(path: Path) -> list:
    """All rows of the first sheet (spreadsheets) or of the file (text), as lists of strings."""
    ext = path.suffix.lower()
    if ext == ".xls":
        xlrd = _ensure("xlrd", "xlrd")
        book = xlrd.open_workbook(str(path))
        rows = []
        for sh in book.sheets():
            rows += [[cell_text(c) for c in sh.row_values(r)] for r in range(sh.nrows)]
        return rows
    if ext == ".xlsx":
        openpyxl = _ensure("openpyxl", "openpyxl")
        wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
        rows = []
        for ws in wb.worksheets:
            rows += [[cell_text(c) for c in r] for r in ws.iter_rows(values_only=True)]
        wb.close()
        return rows
    text = decode_bytes(path.read_bytes())
    sample = "\n".join(text.splitlines()[:20])
    delim = max(",;\t|", key=sample.count) if any(d in sample for d in ",;\t|") else ","
    return [[c.strip() for c in r] for r in csv.reader(io.StringIO(text), delimiter=delim)]


def col_name(i: int) -> str:
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


# ---------- lemma (sign-name) spreadsheets ----------
def clean_label(s: str) -> str:
    s = re.sub(r"\s+", " ", s.replace("_", " ")).strip(" .;,")
    return s


def find_lemma_map(tables: dict, folder_names: set, min_hits: int = 5):
    """tables: {name: rows}. Finds the table + key columns whose values equal the numbered folder names.
    Keys may be one column ("12") or two columns joined with '-' ("5-6", like GSLL's F-G columns).
    Returns (mapping {folder: {"label", "aliases"}}, info) or ({}, None)."""
    names = {n for n in folder_names if n}
    if not names:
        return {}, None
    min_hits = min(min_hits, len(names))
    best = None
    for tname, rows in tables.items():
        rows = [r for r in rows if any(c for c in r)]
        if len(rows) < 3:
            continue
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        cands = [((i,), lambda r, i=i: r[i]) for i in range(width)]
        cands += [((i, j), lambda r, i=i, j=j: f"{r[i]}-{r[j]}" if r[i] and r[j] else "")
                  for i in range(width) for j in range(width) if i != j]
        for cols, keyf in cands:
            hit_rows = [r for r in rows if keyf(r) in names]
            if len(hit_rows) < min_hits:
                continue
            score = len({keyf(r) for r in hit_rows})
            if best is None or score > best[0]:
                best = (score, tname, cols, keyf, hit_rows, width)
    if not best:
        return {}, None
    score, tname, cols, keyf, hit_rows, width = best
    text_cols = [c for c in range(width) if c not in cols]

    def count(rx, c):
        return sum(1 for r in hit_rows if rx.search(r[c]) and not CLASS_LIKE.match(r[c]))

    greek = max(text_cols, key=lambda c: count(GREEK, c), default=None)
    latin = max(text_cols, key=lambda c: count(LATIN, c), default=None)
    use_greek = greek is not None and count(GREEK, greek) >= 0.5 * len(hit_rows)
    main = greek if use_greek else latin
    if main is None or (count(GREEK, main) + count(LATIN, main)) == 0:
        return {}, None
    alias_cols = [c for c in (greek, latin) if c is not None and c != main and (count(GREEK, c) + count(LATIN, c)) >= 0.5 * len(hit_rows)]
    mapping = {}
    for r in hit_rows:
        k, lab = keyf(r), clean_label(r[main])
        if not lab or k in mapping:
            continue
        mapping[k] = {"label": lab, "aliases": [clean_label(r[c]) for c in alias_cols if clean_label(r[c])]}
    info = {
        "file": tname,
        "key": "-".join(col_name(c) for c in cols),
        "label_col": col_name(main),
        "label_lang": "el" if use_greek else "latin",
        "alias_cols": [col_name(c) for c in alias_cols],
        "mapped": len(mapping),
        "examples": [[k, v["label"]] for k, v in list(mapping.items())[:6]],
    }
    return mapping, info


# ---------- smoothing that keeps the precise hand / arm data ----------
def _avg(vals):
    """Element-wise mean of equal-shaped lists / dicts of numbers (None-safe)."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return None
    v0 = vals[0]
    if isinstance(v0, (int, float)) and not isinstance(v0, bool):
        nums = [v for v in vals if isinstance(v, (int, float))]
        return round(sum(nums) / len(nums), 4)
    if isinstance(v0, list):
        same = [v for v in vals if isinstance(v, list) and len(v) == len(v0)]
        return [_avg([v[k] for v in same]) for k in range(len(v0))]
    if isinstance(v0, dict):
        return {k: (_avg([v.get(k) for v in vals if isinstance(v, dict)]) if not isinstance(v0[k], (str, bool)) else v0[k]) for k in v0}
    return v0


def smooth_frames(frames: list, window: int = 3) -> list:
    """Moving average over b (bone rotations), h (3D hand shape), a (arm targets); e (face) kept as is.
    Each field is only averaged with neighbours that have it, so a hand that appears never blends with 'no hand'."""
    if len(frames) < 3 or window < 2:
        return frames
    half = window // 2
    out = []
    for i, f in enumerate(frames):
        sl = frames[max(0, i - half): i + half + 1]
        g = {"b": {}, "e": f.get("e", {})}
        for field in ("b", "h", "a"):
            cur = f.get(field)
            if not cur:
                continue
            g[field] = {k: _avg([n.get(field, {}).get(k) for n in sl]) for k in cur}
        out.append(g)
    return out


SIDES = ("Right", "Left")


# ---------- motion clean-up (offline, so it can look at the frames before AND after) ----------
def _fill(seq: list, max_gap: int = 4) -> list:
    """Short tracking drop-outs (hand lost for a few frames, e.g. motion blur): bridge them in a straight line."""
    out, n, i = list(seq), len(seq), 0
    while i < n:
        if out[i] is None:
            j = i
            while j < n and out[j] is None:
                j += 1
            if 0 < i and j < n and j - i <= max_gap:
                a, b = out[i - 1], out[j]
                for k in range(i, j):
                    w = (k - i + 1) / (j - i + 1)
                    out[k] = [x + (y - x) * w for x, y in zip(a, b)]
            i = j
        else:
            i += 1
    return out


def _median(v: list) -> float:
    v = sorted(v)
    m = len(v) // 2
    return v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2


def _despike(seq: list, floor: float) -> list:
    """Hampel-style: a frame that jumps away from its neighbours AND back is a tracking glitch, not a movement."""
    n = len(seq)
    win = [[v for v in seq[max(0, i - 2): i + 3] if v is not None] for i in range(n)]
    med = [[_median([v[c] for v in w]) for c in range(len(w[0]))] if len(w) >= 3 else None for w in win]
    dist = [sum(abs(x - y) for x, y in zip(seq[i], med[i])) / len(med[i]) if seq[i] is not None and med[i] else None for i in range(n)]
    known = [d for d in dist if d is not None]
    if not known:
        return list(seq)
    limit = max(floor, 4.0 * _median(known))
    return [med[i] if dist[i] is not None and dist[i] > limit else seq[i] for i in range(n)]


def _savgol(seq: list) -> list:
    """Savitzky-Golay (5 frames, quadratic): removes jitter but keeps the peaks and sharp stops of a sign,
    which a plain moving average flattens. Falls back to a light 1-2-1 blend next to gaps and clip ends."""
    n, out = len(seq), list(seq)
    for i, v in enumerate(seq):
        if v is None:
            continue
        w = seq[i - 2: i + 3] if 2 <= i < n - 2 else []
        if len(w) == 5 and all(x is not None for x in w):
            out[i] = [(-3 * a + 12 * b + 17 * c + 12 * d - 3 * e) / 35 for a, b, c, d, e in zip(*w)]
        elif 1 <= i < n - 1 and seq[i - 1] is not None and seq[i + 1] is not None:
            out[i] = [(a + 2 * b + c) / 4 for a, b, c in zip(seq[i - 1], v, seq[i + 1])]
    return out


def _clean(seq: list, floor: float) -> list:
    return _savgol(_despike(_fill(seq), floor))


def trim_idle(frames: list, margin: int = 4, share: float = 0.12, least: int = 8) -> list:
    """Cut the standing-still lead-in and lead-out of a dictionary video.

    Dictionary clips start and end with the signer at rest, sometimes with the hands visible the whole
    time (so "hand seen" cannot tell where the sign is) - one such clip was 4 s for a 1.5 s sign.
    A frame is idle while BOTH the wrists and the hand shapes are still within `share` of their own total
    range from where the clip started (or, from the other side, where it ends). `margin` frames of rest
    are kept on each side so the arm still rises and falls naturally. Never returns fewer than `least`."""
    def vec(f, key):
        out = []
        for side in SIDES:
            v = (f.get(key) or {}).get(side)
            v = v.get("t") if key == "a" and v else v
            out.append(list(v) if v else None)
        return out

    def dist(x, y):
        d = 0.0
        for a, b in zip(x, y):
            if (a is None) != (b is None):
                return float("inf")                   # a hand appeared or vanished: that is movement
            if a is not None and len(a) == len(b):
                d = max(d, sum(abs(p - q) for p, q in zip(a, b)) / len(a))
        return d

    n = len(frames)
    if n < least + 2 * margin:
        return frames

    def edge(ref_i, order):
        cut = {}
        for key in ("a", "h"):
            ref = vec(frames[ref_i], key)
            ds = [dist(vec(f, key), ref) for f in frames]
            top = max((d for d in ds if d != float("inf")), default=0.0)
            cut[key] = next((i for i in order if ds[i] > share * top or ds[i] == float("inf")), None) if top > 1e-6 or \
                float("inf") in ds else None
        hits = [c for c in cut.values() if c is not None]
        return (min(hits) if order[0] == 0 else max(hits)) if hits else None

    a, b = edge(0, range(n)), edge(n - 1, range(n - 1, -1, -1))
    if a is None or b is None or b <= a:
        return frames
    # Only a real standstill (0.4 s or more) is cut; a short hold at the start or end belongs to the sign.
    a = max(0, a - margin) if a >= 10 else 0
    b = min(n - 1, b + margin) if n - 1 - b >= 10 else n - 1
    return frames[a:b + 1] if b - a + 1 >= least else frames


def refine_frames(frames: list) -> list:
    """Clean a tracked take the way motion-capture data is cleaned: fill short gaps, drop one-frame glitches,
    then a shape-preserving smoothing. Arms (a) and 3D hands (h) are treated per side; bone rotations (b)
    keep the light moving average; the face (e) is untouched."""
    if len(frames) < 3:
        return frames
    out = smooth_frames(frames, 3)
    for side in SIDES:
        hs = _clean([(f.get("h") or {}).get(side) if len((f.get("h") or {}).get(side) or []) == 63 else None for f in frames], 0.012)
        arms = [(f.get("a") or {}).get(side) for f in frames]
        ts = _clean([a.get("t") if a else None for a in arms], 0.12)
        es = _clean([a.get("e") if a and a.get("e") else None for a in arms], 0.15)
        ls = [a.get("l") for a in arms if a and a.get("l")]
        arm_len = round(_median(ls), 4) if ls else None  # one person, one arm length: no per-frame wobble
        for i, g in enumerate(out):
            if hs[i] is not None:
                g.setdefault("h", {})[side] = [round(x, 4) for x in hs[i]]
            if ts[i] is not None:
                a = {"t": [round(x, 4) for x in ts[i]]}
                if es[i] is not None:
                    a["e"] = [round(x, 4) for x in es[i]]
                if arm_len:
                    a["l"] = arm_len
                g.setdefault("a", {})[side] = a
    return out


# ---------- agreement between takes ----------


def features(frames: list) -> list:
    """Per frame: arm target + 3D hand shape of each side (falls back to hand bone rotations for old takes)."""
    out = []
    for f in frames:
        v = []
        for s in SIDES:
            a = (f.get("a") or {}).get(s) or {}
            v += list(a.get("t") or [0.0, 0.0, 0.0])
            h = (f.get("h") or {}).get(s)
            if h and len(h) == 63:
                v += h
            else:
                bones = f.get("b") or {}
                rots = [x for k in sorted(bones) if k.startswith(s) and k != s + "UpperArm" for x in bones[k]]
                v += (rots + [0.0] * 63)[:63]
        out.append(v)
    return out


def resample(seq: list, n: int = 32) -> list:
    if not seq:
        return []
    if len(seq) == 1:
        return seq * n
    return [seq[round(i * (len(seq) - 1) / (n - 1))] for i in range(n)]


def dtw(a, b) -> float:
    """Dynamic time warping distance (mean absolute difference along the best alignment)."""
    import numpy as np
    A, B = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if A.size == 0 or B.size == 0:
        return float("inf")
    d = np.abs(A[:, None, :] - B[None, :, :]).mean(axis=2)
    n, m = d.shape
    acc = np.full((n + 1, m + 1), np.inf)
    acc[0, 0] = 0.0
    steps = np.zeros((n + 1, m + 1))
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            k = min((acc[i - 1, j - 1], 0), (acc[i - 1, j], 1), (acc[i, j - 1], 2))
            acc[i, j] = d[i - 1, j - 1] + k[0]
            prev = (i - 1, j - 1) if k[1] == 0 else (i - 1, j) if k[1] == 1 else (i, j - 1)
            steps[i, j] = steps[prev] + 1
    return float(acc[n, m] / max(steps[n, m], 1))


def consensus(takes: list, min_score: float, near_best: float = 0.1):
    """takes: dicts with 'score' and 'frames'. Returns (chosen index or None, report dict).
    Outlier takes (mislabelled, mirrored, failed tracking) disagree with the rest and are excluded;
    among the good ones, the take closest to all the others (medoid) is chosen."""
    good = [i for i, t in enumerate(takes) if t.get("score", -1) >= min_score and len(t.get("frames") or []) >= 5]
    if not good:
        return None, {"used": 0, "outliers": [], "spread": None}
    if len(good) < 3:
        best = max(good, key=lambda i: takes[i]["score"])
        return best, {"used": len(good), "outliers": [], "spread": None}
    feats = {i: resample(features(takes[i]["frames"])) for i in good}
    dist = {i: {} for i in good}
    for x in good:
        for y in good:
            if x < y:
                dist[x][y] = dist[y][x] = dtw(feats[x], feats[y])
    mean = {i: sum(dist[i].values()) / len(dist[i]) for i in good}
    pair = sorted(v for i in good for j, v in dist[i].items() if i < j)
    spread = pair[len(pair) // 2]
    typical = sorted(mean.values())[len(good) // 2]
    outliers = [i for i in good if mean[i] > 1.8 * typical and mean[i] - typical > 1e-6]
    keep = [i for i in good if i not in outliers] or good
    top = max(takes[i]["score"] for i in keep)
    pool = [i for i in keep if takes[i]["score"] >= top - near_best]
    chosen = min(pool, key=lambda i: mean[i])
    return chosen, {"used": len(keep), "outliers": outliers, "spread": round(spread, 4)}
