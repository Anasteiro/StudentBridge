"""The student's shared profile (SPEC §4). One JSON file on this computer; never uploaded, never logged.

Every field is checked against a fixed shape, so a page (or anything else on this computer) can't store junk that
the other tools then trip over. Unknown keys are dropped; bad values fall back to the default.
"""
from __future__ import annotations

import copy
import json
import os
import re
import threading
from pathlib import Path

NEEDS = ("dyslexia", "adhd", "lowvision", "deaf", "motor", "easy")
THEMES = ("auto", "light", "cream", "dark", "contrast")
READING = ("clean", "dyslexia", "adhd", "easy", "lowvision")
SELECT = ("dwell", "blink", "wink", "both", "mouth")

DEFAULT = {
    "version": 1,
    "needs": [],
    "reading_profile": "clean",
    "theme": "auto",
    "font_scale": 1.0,
    "reduce_motion": False,             # «Λιγότερη κίνηση»: no animations anywhere (rule 6)
    "sign": {"enabled": False, "speed": 1.0, "show_spelled": True, "avatar": ""},
    "facepilot": {"enabled": False, "sensitivity": 0.5, "dwell_ms": 1200, "select": "blink"},
    "tts": {"rate": 1.0},
    "connections": {"uniflix": True},   # public lecture lists from uniflix.uoa.gr (SPEC §10)
    "onboarded": False,                 # the first-run "Τι σε βοηθά;" was shown (done or skipped)
}


AVATAR_URL = re.compile(r"^/avatars/(user/)?[A-Za-z0-9][A-Za-z0-9_\-]{0,80}\.vrm$")


def _avatar(v) -> str:
    """The signing character: "" (SignFlow's default), "none" (no character) or a SignFlow /avatars/… VRM path."""
    if v == "none":
        return "none"
    return v if isinstance(v, str) and AVATAR_URL.match(v) else ""


def _num(v, lo, hi, default):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return default
    if f != f:  # NaN
        return default
    return round(min(hi, max(lo, f)), 3)


def _bool(v, default):
    return v if isinstance(v, bool) else default


def clean(data) -> dict:
    """Any input -> a valid profile. Never raises."""
    d = data if isinstance(data, dict) else {}
    out = copy.deepcopy(DEFAULT)
    needs = d.get("needs")
    if isinstance(needs, list):
        out["needs"] = [n for n in dict.fromkeys(needs) if n in NEEDS]
    if d.get("reading_profile") in READING:
        out["reading_profile"] = d["reading_profile"]
    if d.get("theme") in THEMES:
        out["theme"] = d["theme"]
    out["font_scale"] = _num(d.get("font_scale"), 0.8, 2.0, 1.0)
    out["reduce_motion"] = _bool(d.get("reduce_motion"), False)
    s = d.get("sign") if isinstance(d.get("sign"), dict) else {}
    out["sign"] = {"enabled": _bool(s.get("enabled"), False), "speed": _num(s.get("speed"), 0.5, 2.0, 1.0),
                   "show_spelled": _bool(s.get("show_spelled"), True), "avatar": _avatar(s.get("avatar"))}
    f = d.get("facepilot") if isinstance(d.get("facepilot"), dict) else {}
    out["facepilot"] = {"enabled": _bool(f.get("enabled"), False),
                        "sensitivity": _num(f.get("sensitivity"), 0.0, 1.0, 0.5),
                        "dwell_ms": int(_num(f.get("dwell_ms"), 400, 4000, 1200)),
                        "select": f.get("select") if f.get("select") in SELECT else "blink"}
    th = f.get("thresholds")
    if isinstance(th, dict):  # per-person calibration from FacePilot: numbers only
        out["facepilot"]["thresholds"] = {str(k)[:40]: _num(v, 0.0, 1.0, 0.5) for k, v in list(th.items())[:20]}
    t = d.get("tts") if isinstance(d.get("tts"), dict) else {}
    out["tts"] = {"rate": _num(t.get("rate"), 0.5, 2.0, 1.0)}
    cn = d.get("connections") if isinstance(d.get("connections"), dict) else {}
    out["connections"] = {"uniflix": _bool(cn.get("uniflix"), True)}
    out["onboarded"] = _bool(d.get("onboarded"), False)
    return out


def merge(base: dict, patch) -> dict:
    """Deep-merge a partial update (e.g. {"facepilot": {"enabled": true}}) and clean the result."""
    out = copy.deepcopy(base)
    if isinstance(patch, dict):
        for k, v in patch.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                out[k] = {**out[k], **v}
            else:
                out[k] = v
    return clean(out)


class ProfileStore:
    def __init__(self, path: Path):
        self.path = Path(path)
        self._lock = threading.Lock()

    def get(self) -> dict:
        try:
            return clean(json.loads(self.path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            return clean({})

    def update(self, patch) -> dict:
        with self._lock:
            new = merge(self.get(), patch)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
            os.replace(tmp, self.path)
            return new

    def reset(self) -> dict:
        with self._lock:
            self.path.unlink(missing_ok=True)
            return clean({})
