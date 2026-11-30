"""The real mouse and keyboard (PyAutoGUI). Kept apart from the logic so tests never touch the OS.
PyAutoGUI's failsafe stays ON: pushing the real mouse into a screen corner stops FacePilot at once."""
from __future__ import annotations


class SystemOutput:
    def __init__(self):
        import pyautogui                     # imported here: tests and the build check run without a display
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0
        self.g = pyautogui

    def move(self, dx: int, dy: int) -> None:
        self.g.moveRel(dx, dy, _pause=False)

    def click(self, button: str = "left") -> None:
        self.g.click(button=button)

    def double_click(self) -> None:
        self.g.doubleClick()

    def press(self, *keys: str) -> None:
        self.g.hotkey(*keys) if len(keys) > 1 else self.g.press(keys[0])

    def scroll(self, clicks: int) -> None:
        self.g.scroll(clicks * 120)


class RecordingOutput:
    """For tests and the dry-run mode (--dry-run): records what would have happened, does nothing."""

    def __init__(self):
        self.log: list[tuple] = []

    def move(self, dx, dy):
        self.log.append(("move", dx, dy))

    def click(self, button="left"):
        self.log.append(("click", button))

    def double_click(self):
        self.log.append(("double_click",))

    def press(self, *keys):
        self.log.append(("press",) + keys)

    def scroll(self, clicks):
        self.log.append(("scroll", clicks))

    def moved(self) -> tuple[int, int]:
        return (sum(x[1] for x in self.log if x[0] == "move"), sum(x[2] for x in self.log if x[0] == "move"))

    def events(self) -> list[tuple]:
        return [x for x in self.log if x[0] != "move"]
