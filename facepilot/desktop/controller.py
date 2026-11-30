"""Camera → engine → pilot, one frame at a time, plus pause, the global stop key and calibration. No window code:
the mini window (app.py) only shows `state` and calls the methods, so all of this is tested on recorded faces."""
from __future__ import annotations

import sys
import time

from engine import GestureEngine, calibrate
from pilot import Pilot
import settings as S

STOP_KEY = "F9"                 # pause / resume from any program (also the big button in the window)
_VK = {"F9": 0x78}


def windows_key_poll(name: str = STOP_KEY):
    """True once per press of `name`, polled from the frame loop (no hook, no extra dependency). Windows only;
    elsewhere the window button is the stop control."""
    if sys.platform != "win32":
        return lambda: False
    import ctypes
    user32, vk, down = ctypes.windll.user32, _VK[name], [False]

    def poll() -> bool:
        now = bool(user32.GetAsyncKeyState(vk) & 0x8000)
        pressed = now and not down[0]
        down[0] = now
        return pressed
    return poll


class Controller:
    CALIBRATION_S = 5.0

    def __init__(self, tracker, output, prefs: dict | None = None, key_poll=None, clock=time.monotonic):
        self.tracker, self.prefs = tracker, S.clean(prefs or {})
        self.engine = GestureEngine(S.engine_settings(self.prefs))
        self.pilot = Pilot(output, self.prefs["mode"], self.prefs["speed"])
        self.key_poll = key_poll or (lambda: False)
        self.clock = clock
        self.calib: list | None = None
        self.calib_until = 0.0
        self.state = {"face": False, "direction": "CENTER", "talking": False, "paused": False, "did": "",
                      "did_at": 0.0, "progress": {}, "calibrating": 0.0, "calibration": None, "fps": 0.0}
        self._frames: list[float] = []

    # ---- controls
    def toggle_pause(self) -> None:
        self.set_paused(not self.state["paused"])

    def set_paused(self, on: bool) -> None:
        self.state["paused"] = on
        self.pilot.pause(on)
        self.engine.reset()

    def set_mode(self, mode: str) -> None:
        self.prefs["mode"] = mode if mode in ("mouse", "keys") else "mouse"
        self.pilot.mode = self.prefs["mode"]
        self.pilot.reset()

    def apply(self, prefs: dict) -> None:
        self.prefs = S.clean({**self.prefs, **prefs})
        self.engine.update(S.engine_settings(self.prefs))
        self.pilot.mode, self.pilot.speed = self.prefs["mode"], max(0.25, min(2.0, self.prefs["speed"]))

    def start_calibration(self) -> None:
        """Look at the screen, relaxed, for 5 s. FacePilot does nothing meanwhile."""
        self.calib, self.calib_until = [], self.clock() + self.CALIBRATION_S
        self.pilot.pause(True)

    # ---- one frame
    def step(self) -> dict:
        if self.key_poll():
            self.toggle_pause()
        t, bs = self.tracker.read()
        now = self.clock()
        self._frames = [x for x in self._frames if now - x < 1.0] + [now]
        st = self.state
        st["fps"], st["face"] = float(len(self._frames)), bs is not None
        if self.calib is not None:
            self.calib.append(bs)
            left = self.calib_until - now
            st["calibrating"] = max(0.0, left)
            if left <= 0:
                res = calibrate(self.calib)
                self.calib = None
                st["calibrating"] = 0.0
                st["calibration"] = res
                if res:
                    self.apply({"thresholds": res["thresholds"]})
                self.pilot.pause(st["paused"])
                self.engine.reset()
            return st
        if st["paused"]:
            st.update(direction="CENTER", talking=False, progress={})
            return st
        out = self.engine.step(t, bs)
        did = self.pilot.frame(out, now)
        st.update(direction=out["direction"], talking=out["talking"], progress=out["progress"])
        if did:
            st["did"], st["did_at"] = " · ".join(did), now
        return st

    def close(self) -> None:
        self.tracker.close()
