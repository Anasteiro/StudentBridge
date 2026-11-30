"""Eye tracking tab + controller in Qt (offscreen, fake pyautogui, temporary settings): off by default, never moves
the pointer when off / paused / without Accessibility access, calibration saves a model, settings persist."""
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from PySide6.QtCore import QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402


class FakeFailSafe(Exception):
    pass


def fake_pyautogui(moves, clicks):
    m = types.ModuleType("pyautogui")
    m.size = lambda: (1920, 1080)
    m.position = lambda: (200, 200)
    m.moveTo = lambda x, y, duration=0: moves.append((x, y))
    m.click = lambda *a, **k: clicks.append(1)
    m.FailSafeException = FakeFailSafe
    m.FAILSAFE, m.PAUSE = True, 0
    return m


class EyeTrackingQtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.qs = QSettings(str(Path(self.dir.name) / "s.ini"), QSettings.Format.IniFormat)
        self.moves, self.clicks = [], []
        self.patch = patch.dict(sys.modules, {"pyautogui": fake_pyautogui(self.moves, self.clicks)})
        self.patch.start()
        for name in ("eye_tracking",):
            sys.modules.pop(name, None)
        import eye_gaze
        import eye_tracking
        self.E, self.T = eye_gaze, eye_tracking
        self.allowed = True
        self.c = eye_tracking.EyeTrackingController(eye_tracking.EyeSettingsStore(self.qs), input_allowed=lambda: self.allowed)

    def tearDown(self):
        self.c.shutdown(); self.patch.stop(); self.dir.cleanup()

    def obs_at(self, x, y):
        return self.E.Observation(np.array([x, y, 0, 0, 0, 0, 0, 0], float), 1.0)

    def fixed_model(self):
        m = self.E.GazeModel(screen=(1920, 1080)); m.coef = np.zeros(1)
        m.predict = lambda f: (float(f[0]), float(f[1]))
        return m

    clock = 0.0

    def drive(self, seconds, gaze=(1500, 800)):
        end = self.clock + seconds
        while self.clock < end:
            self.c.on_observation({"obs": self.obs_at(*gaze), "t": self.clock, "head_moving": False})
            self.clock += 1 / 30

    def test_off_by_default_and_page_labels(self):
        page = self.T.EyeTrackingPage(self.c)
        self.assertFalse(self.c.settings.enabled)
        self.assertFalse(page.enable.isChecked())
        self.assertFalse(page.calibrate.isEnabled())
        self.assertIn("Off", page.state.text())
        self.assertEqual(page.enable.accessibleName(), "Use eye tracking")
        self.drive(1.0)
        self.assertEqual(self.moves, [])

    def test_enable_persists_and_calibration_needed(self):
        page = self.T.EyeTrackingPage(self.c)
        page.enable.setChecked(True)
        self.assertFalse(page.calibrate.isEnabled(), "calibration needs the camera running")
        again = self.T.EyeSettingsStore(self.qs).load()
        self.assertTrue(again.enabled)
        self.assertIn("calibration", page.state.text())

    def test_jumps_only_when_allowed_and_not_paused(self):
        s = self.c.settings; s.enabled = True; s.smoothing = 0; self.c.set_settings(s)
        self.c.policy.model = self.fixed_model()
        self.allowed = False; self.drive(1.0)
        self.assertEqual(self.moves, [], "no Accessibility access: never move the pointer")
        self.allowed = True; self.c.set_paused(True); self.drive(1.0)
        self.assertEqual(self.moves, [])
        self.c.set_paused(False); self.drive(1.0)
        self.assertEqual(self.moves[0], (1500, 800))
        self.assertEqual(self.clicks, [], "no dwell click unless switched on")

    def test_calibration_window_fits_and_saves(self):
        win = self.T.CalibrationWindow((1920, 1080))
        got = []
        win.finished.connect(got.append)
        win.phase = "running"
        rng = np.random.default_rng(3)
        t = 0.0
        while win.phase == "running":
            tx, ty = win.cal.target
            f = np.array([(tx - .5) * 30, (ty - .5) * 18, (tx - .5) * .18, (ty - .5) * .08, 0, 0, 0, -40.0])
            win.feed(self.E.Observation(f + rng.normal(0, .01, 8), 1.0), t); t += 1 / 30
        self.assertEqual(win.phase, "result")
        win.grab()   # paints the result screen without errors
        self.c._calibrated(win.result)
        self.assertTrue(self.T.EyeSettingsStore(self.qs).load_model((1920, 1080)).fitted)
        self.assertFalse(self.T.EyeSettingsStore(self.qs).load_model((2560, 1440)).fitted, "other display: recalibrate")


if __name__ == "__main__":
    unittest.main()
