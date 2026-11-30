"""FacePilot Desktop settings: one small JSON file on this computer (%APPDATA%\\FacePilot\\settings.json, or
~/.facepilot on other systems). Nothing about the face is stored; calibration keeps only 4 threshold numbers."""
from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULTS = {
    "mode": "mouse",          # "mouse" | "keys"
    "sensitivity": 0.5,       # engine sensitivity 0..1
    "speed": 1.0,             # pointer speed factor 0.25..2
    "select": "wink",         # "wink" | "dwell" | "both"
    "thresholds": None,       # from calibration: {mouth, brow, jaw, eye, eyeOpen}
    "camera": 0,
    "font_scale": 1.0,        # mini window text size 1..2
    "first_run": True,
}


def folder() -> Path:
    base = os.environ.get("APPDATA")
    return Path(base) / "FacePilot" if base else Path.home() / ".facepilot"


def clean(d: dict) -> dict:
    out = dict(DEFAULTS)
    d = d if isinstance(d, dict) else {}
    if d.get("mode") in ("mouse", "keys"):
        out["mode"] = d["mode"]
    if d.get("select") in ("wink", "dwell", "both"):
        out["select"] = d["select"]
    for k, lo, hi in (("sensitivity", 0.0, 1.0), ("speed", 0.25, 2.0), ("font_scale", 1.0, 2.0)):
        try:
            out[k] = min(hi, max(lo, float(d.get(k, out[k]))))
        except (TypeError, ValueError):
            pass
    th = d.get("thresholds")
    if isinstance(th, dict) and all(isinstance(th.get(k), (int, float)) and 0 < th[k] < 1
                                    for k in ("mouth", "brow", "jaw", "eye")):
        out["thresholds"] = {k: float(th[k]) for k in ("mouth", "brow", "jaw", "eye", "eyeOpen") if k in th}
    if isinstance(d.get("camera"), int) and 0 <= d["camera"] < 10:
        out["camera"] = d["camera"]
    out["first_run"] = bool(d.get("first_run", True))
    return out


def load(path: Path | None = None) -> dict:
    p = path or folder() / "settings.json"
    try:
        return clean(json.loads(p.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return dict(DEFAULTS)


def save(s: dict, path: Path | None = None) -> None:
    p = path or folder() / "settings.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(clean(s), ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def engine_settings(s: dict) -> dict:
    out = {"sensitivity": s["sensitivity"], "select": s["select"]}
    if s.get("thresholds"):
        out["thresholds"] = s["thresholds"]
    return out
