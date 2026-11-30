"""What a gesture does on the computer. Pure logic: give it the engine's output for each frame and an Output, and it
moves the pointer / clicks / presses keys. No camera, no OS calls here, so every rule is tested with a fake Output.

Two modes:
  * "mouse" (default, works in every program): the original desktop FacePilot. A held direction moves the pointer,
    accelerating the longer it is held (same speeds as legacy/src/main.py); left wink = click, right wink = right click,
    both eyes 0.5 s = double click.
  * "keys" (slides, PDFs, reading): mouth right/left = → / ←, brows/jaw = scroll up/down, left wink = Enter,
    right wink = Alt+← (back), both eyes = Space (play/pause).
The engine decides WHEN (hold times, no clicks from blinks, nothing while talking); the pilot decides WHAT.
"""
from __future__ import annotations

import math
from typing import Protocol

# legacy/src/main.py
MIN_SPEED, MAX_SPEED, ACCELERATION, SMOOTHING_TIME = 40.0, 700.0, 250.0, 0.12

MOUSE_MAP = {"RIGHT": "next", "LEFT": "prev", "UP": "scroll-up", "DOWN": "scroll-down",
             "LEFT_WINK": "select", "RIGHT_WINK": "back", "BOTH_EYES": "play-pause"}
VECTORS = {"RIGHT": (1, 0), "LEFT": (-1, 0), "UP": (0, -1), "DOWN": (0, 1)}
KEYS = {"next": ("right",), "prev": ("left",), "select": ("enter",), "back": ("alt", "left"),
        "play-pause": ("space",)}
SCROLL = {"scroll-up": 3, "scroll-down": -3}
SAY = {"next": "→", "prev": "←", "scroll-up": "κύλιση πάνω", "scroll-down": "κύλιση κάτω", "select": "κλικ",
       "back": "δεξί κλικ", "play-pause": "διπλό κλικ"}
SAY_KEYS = {"next": "επόμενο →", "prev": "προηγούμενο ←", "scroll-up": "κύλιση πάνω", "scroll-down": "κύλιση κάτω",
            "select": "Enter", "back": "πίσω", "play-pause": "Space"}


class Output(Protocol):
    def move(self, dx: int, dy: int) -> None: ...
    def click(self, button: str = "left") -> None: ...
    def double_click(self) -> None: ...
    def press(self, *keys: str) -> None: ...
    def scroll(self, clicks: int) -> None: ...


class Pilot:
    def __init__(self, out: Output, mode: str = "mouse", speed: float = 1.0):
        self.out, self.mode, self.speed = out, mode, max(0.25, min(2.0, speed))
        self.paused = False
        self.reset()

    def reset(self) -> None:
        self.direction, self.since, self.v, self.fx, self.fy, self.last = "CENTER", None, 0.0, 0.0, 0.0, None

    def pause(self, on: bool) -> None:
        self.paused = on
        self.reset()

    def frame(self, result: dict, now: float) -> list[str]:
        """result: GestureEngine.step() output. Returns what was done, in words for the mini window."""
        if self.paused:
            self.reset()
            return []
        done: list[str] = []
        if self.mode == "mouse":
            self._move(result.get("direction", "CENTER"), now)
            for a in result.get("actions", []):
                if a == "select":
                    self.out.click("left")
                elif a == "back":
                    self.out.click("right")
                elif a == "play-pause":
                    self.out.double_click()
                else:
                    continue            # next/prev/scroll are the continuous pointer motion in mouse mode
                done.append(SAY[a])
        else:
            for a in result.get("actions", []):
                if a in SCROLL:
                    self.out.scroll(SCROLL[a])
                elif a in KEYS:
                    self.out.press(*KEYS[a])
                else:
                    continue
                done.append(SAY_KEYS[a])
        return done

    def _move(self, d: str, now: float) -> None:
        dt = 0.0 if self.last is None else min(now - self.last, 0.05)
        self.last = now
        if d in VECTORS:
            if d != self.direction:
                self.direction, self.since = d, now
            target = min(MIN_SPEED + ACCELERATION * (now - self.since), MAX_SPEED) * self.speed
        else:
            self.direction, self.since, target = "CENTER", None, 0.0
        if dt <= 0:
            return
        self.v += (target - self.v) * (1 - math.exp(-dt / SMOOTHING_TIME))
        if self.v < 1 and target == 0:
            self.v, self.fx, self.fy = 0.0, 0.0, 0.0
            return
        vx, vy = VECTORS.get(self.direction, (0, 0))
        if (vx, vy) == (0, 0):
            return                       # slowing down after release: no direction left to move in
        self.fx += vx * self.v * dt
        self.fy += vy * self.v * dt
        ix, iy = int(self.fx), int(self.fy)
        if ix or iy:
            self.fx -= ix
            self.fy -= iy
            self.out.move(ix, iy)
