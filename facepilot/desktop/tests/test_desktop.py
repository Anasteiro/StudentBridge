"""FacePilot Desktop without a camera or a real mouse: recorded faces (fixtures) → controller → recording output.
    python -m unittest discover -s facepilot/desktop/tests
"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import settings as S  # noqa: E402
from controller import Controller  # noqa: E402
from outputs import RecordingOutput  # noqa: E402
from pilot import MAX_SPEED, Pilot  # noqa: E402
from tracker import ReplayTracker  # noqa: E402


def run(fixture, prefs=None, keys=()):
    """Replay a fixture with the fixture's own timestamps as the clock. `keys`: frame indexes where F9 is pressed."""
    tr = ReplayTracker(fixture, realtime=False)
    out = RecordingOutput()
    clock = {"t": 0.0}
    presses = set(keys)
    i = {"n": -1}

    def key_poll():
        i["n"] += 1
        return i["n"] in presses

    c = Controller(tr, out, prefs, key_poll=key_poll, clock=lambda: clock["t"])
    states = []
    while tr.i < len(tr.frames):
        clock["t"] = tr.frames[tr.i]["t"]
        states.append(dict(c.step()))
    return out, states, c


class MouseMode(unittest.TestCase):
    def test_neutral_face_does_nothing(self):
        out, _, _ = run("neutral")
        self.assertEqual(out.log, [])

    def test_mouth_pulled_moves_the_pointer_right_only(self):
        out, _, _ = run("mouth_right")
        dx, dy = out.moved()
        self.assertGreater(dx, 20)
        self.assertEqual(dy, 0)
        self.assertEqual(out.events(), [])

    def test_brows_move_up_and_jaw_moves_down(self):
        self.assertLess(run("brows_held")[0].moved()[1], -20)
        self.assertGreater(run("jaw_held")[0].moved()[1], 20)

    def test_winks_click_and_both_eyes_double_click(self):
        self.assertEqual(run("left_wink")[0].events(), [("click", "left")])
        self.assertEqual(run("right_wink")[0].events(), [("click", "right")])
        self.assertEqual(run("both_eyes_hold")[0].events(), [("double_click",)])

    def test_natural_blinks_and_talking_never_click_or_move(self):
        for fx in ("normal_blinks", "talking"):
            out, _, _ = run(fx)
            self.assertEqual(out.events(), [], fx)
            self.assertEqual(out.moved()[1], 0, fx)      # the original moved down while the user talked

    def test_speed_never_exceeds_the_original_maximum(self):
        p, out = Pilot(RecordingOutput()), None
        out = p.out
        t = 0.0
        for _ in range(300):                             # 10 s held right at 30 fps
            t += 1 / 30
            p.frame({"direction": "RIGHT", "actions": []}, t)
        self.assertLessEqual(p.v, MAX_SPEED + 1e-6)
        self.assertGreater(out.moved()[0], 2000)


class KeysMode(unittest.TestCase):
    def test_gestures_become_keys(self):
        self.assertEqual(run("mouth_right", {"mode": "keys"})[0].log, [("press", "right")])
        self.assertEqual(run("mouth_left", {"mode": "keys"})[0].log, [("press", "left")])
        self.assertEqual(run("left_wink", {"mode": "keys"})[0].log, [("press", "enter")])
        self.assertEqual(run("right_wink", {"mode": "keys"})[0].log, [("press", "alt", "left")])
        scrolls = run("brows_held", {"mode": "keys"})[0].log
        self.assertTrue(scrolls and all(x == ("scroll", 3) for x in scrolls))


class Safety(unittest.TestCase):
    def test_stop_key_pauses_everything_and_resumes(self):
        out, states, _ = run("left_wink", keys=[0])
        self.assertEqual(out.log, [])
        self.assertTrue(states[-1]["paused"])
        out2, states2, _ = run("mouth_right", keys=[0, 1])           # pressed twice: running again
        self.assertFalse(states2[-1]["paused"])
        self.assertGreater(out2.moved()[0], 0)

    def test_face_lost_stops_the_pointer_at_once(self):
        """Mouth held right; the face leaves the picture at 1.6 s. Not one more pixel after that."""
        tr = ReplayTracker("mouth_right", realtime=False)
        real_read = tr.read

        def read():
            t, bs = real_read()
            return t, (None if t >= 1.6 else bs)
        tr.read = read
        out, clock = RecordingOutput(), {"t": 0.0}
        c = Controller(tr, out, clock=lambda: clock["t"])
        moved_before = None
        while tr.i < len(tr.frames):
            clock["t"] = tr.frames[tr.i]["t"]
            if clock["t"] >= 1.6 and moved_before is None:
                moved_before = out.moved()
            c.step()
        self.assertGreater(moved_before[0], 0)            # it was moving
        self.assertEqual(out.moved(), moved_before)       # and stopped dead when the face was lost
        self.assertFalse(c.state["face"])

    def test_calibration_takes_5_s_does_nothing_meanwhile_and_sets_thresholds(self):
        tr = ReplayTracker("neutral", realtime=False)
        out = RecordingOutput()
        clock = {"t": 0.0}
        c = Controller(tr, out, clock=lambda: clock["t"])
        c.start_calibration()
        while tr.i < len(tr.frames) and c.calib is not None:
            clock["t"] = tr.frames[tr.i]["t"]
            c.step()
        self.assertIsNone(c.calib)
        self.assertIsNotNone(c.state["calibration"])
        self.assertEqual(out.log, [])
        self.assertEqual(c.prefs["thresholds"], c.state["calibration"]["thresholds"])


class Settings(unittest.TestCase):
    def test_round_trip_and_junk_is_cleaned(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"
            S.save({"mode": "keys", "speed": 9, "sensitivity": "x", "thresholds": {"mouth": 2}}, p)
            s = S.load(p)
            self.assertEqual((s["mode"], s["speed"], s["sensitivity"], s["thresholds"]), ("keys", 2.0, 0.5, None))
            p.write_text("{not json", encoding="utf-8")
            self.assertEqual(S.load(p), S.DEFAULTS)


class NoNetwork(unittest.TestCase):
    def test_desktop_code_has_no_network_calls(self):
        """principle 2, docs/PRINCIPLES.md: FacePilot Desktop never goes online (the model is bundled)."""
        here = Path(__file__).resolve().parents[1]
        for f in here.glob("*.py"):
            src = f.read_text(encoding="utf-8")
            for bad in ("urllib", "requests", "http.client", "socket", "urlopen"):
                self.assertNotIn(bad, src, f"{f.name} mentions {bad}")



class PrivacyScan(unittest.TestCase):
    def test_a_planted_logger_fails_the_build_and_clean_passes(self):
        import tools_scan
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "ok.dll").write_bytes(b"MZ nothing to see")
            self.assertEqual(tools_scan.main([d]), 0)
            (Path(d) / "sub").mkdir()
            (Path(d) / "sub" / "libx.dll").write_bytes(b"MZ ... clearcut ... https://play.googleapis.com/log")
            self.assertEqual(tools_scan.main([d]), 1)


if __name__ == "__main__":
    unittest.main()
