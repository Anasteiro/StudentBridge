"""FacePilot Desktop parity: the Python engine does exactly what the browser engine does, frame for frame, on every
fixture and in every setting recorded by facepilot/tests/make_engine_expected.mjs. Standard library only:
    python -m unittest discover -s facepilot/desktop/tests
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
FP = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))

from engine import GestureEngine, calibrate, scaled_thresholds, BASE  # noqa: E402

FRAMES = json.loads((FP / "tests" / "fixtures" / "frames.json").read_text(encoding="utf-8"))
EXPECTED = json.loads((FP / "tests" / "fixtures" / "engine_expected.json").read_text(encoding="utf-8"))


class Parity(unittest.TestCase):
    def test_every_fixture_every_setting_frame_for_frame(self):
        checked = 0
        for key, want in EXPECTED["runs"].items():
            name, sname = key.split("/")
            e = GestureEngine(EXPECTED["settings"][sname])
            for i, f in enumerate(FRAMES[name]):
                lost = name == "face_lost" and 1 <= f["t"] < 2
                o = e.step(f["t"], None if lost else f["bs"])
                got = [o["direction"], o["actions"], o["talking"], round(o["progress"]["hold"], 9),
                       round(o["progress"]["eyes"], 9), round(o["progress"]["dwell"], 9)]
                exp = want[i]
                self.assertEqual(got[:3], exp[:3], f"{key} frame {i} t={f['t']}")
                for g, x in zip(got[3:], exp[3:]):
                    self.assertAlmostEqual(g, x, places=7, msg=f"{key} frame {i} progress")
                checked += 1
        self.assertGreater(checked, 1000)

    def test_actions_are_not_all_empty(self):
        """Guards the test above: the fixtures do produce actions, so parity is about something."""
        acts = [a for run in EXPECTED["runs"].values() for fr in run for a in fr[1]]
        self.assertTrue({"next", "prev", "scroll-up", "scroll-down", "select", "back", "play-pause"} <= set(acts))

    def test_calibration_matches(self):
        for name, want in EXPECTED["calibration"].items():
            self.assertEqual(calibrate([f["bs"] for f in FRAMES[name]]), want, name)

    def test_sensitivity_scaling(self):
        self.assertEqual(scaled_thresholds(0.5), BASE)


if __name__ == "__main__":
    unittest.main()
