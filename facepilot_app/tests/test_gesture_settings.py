import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QSettings

from gesture_config import DEFAULT_GESTURE_CONFIGURATION
from gesture_detector import GestureDetector
from gesture_settings import GestureConfigurationStore


class GestureConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.settings_path = str(Path(self.temp_dir.name) / "settings.ini")
        self.store = GestureConfigurationStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_custom_mappings_and_calibration_persist(self):
        configuration = self.store.current_configuration
        configuration["mappings"]["move_left"] = "mouth_left"
        configuration["mappings"]["move_right"] = "mouth_right"
        configuration["mappings"]["left_click"] = "right_wink"
        configuration["mappings"]["right_click"] = "left_wink"
        configuration["thresholds"]["mouth"] = 0.6
        configuration["sensitivity_percent"] = 115
        configuration["direction_debounce_frames"] = 3
        configuration["minimum_wink_hold_ms"] = 100
        configuration["double_click_hold_ms"] = 650
        configuration["cooldown_ms"] = 900
        self.store.save(configuration)

        reopened = GestureConfigurationStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertEqual(reopened.current_configuration, configuration)

    def test_conflicting_mappings_and_out_of_range_thresholds_are_rejected(self):
        configuration = self.store.current_configuration
        configuration["mappings"]["move_left"] = "mouth_left"
        configuration["mappings"]["move_right"] = "mouth_left"
        with self.assertRaisesRegex(ValueError, "more than one action"):
            self.store.save(configuration)

        configuration = copy.deepcopy(DEFAULT_GESTURE_CONFIGURATION)
        configuration["thresholds"]["smile"] = 0.99
        with self.assertRaisesRegex(ValueError, "10–90%"):
            self.store.save(configuration)

    def test_invalid_saved_configuration_is_reported_instead_of_silently_used(self):
        settings = QSettings(self.settings_path, QSettings.Format.IniFormat)
        settings.setValue("gestures/configuration", json.dumps({"mappings": {}}))
        settings.sync()

        store = GestureConfigurationStore(
            QSettings(self.settings_path, QSettings.Format.IniFormat)
        )

        self.assertIn("invalid", store.load_error)
        self.assertEqual(
            store.current_configuration,
            DEFAULT_GESTURE_CONFIGURATION,
        )

    def test_detector_applies_directional_mappings_and_threshold(self):
        configuration = self.store.current_configuration
        configuration["mappings"]["move_left"] = "mouth_left"
        configuration["mappings"]["move_right"] = "mouth_right"
        configuration["thresholds"]["mouth"] = 0.6
        detector = GestureDetector(configuration)
        blendshapes = {"mouthLeft": 0.5}

        self.assertEqual(detector.update(blendshapes)[0], "CENTER")
        self.assertEqual(detector.update(blendshapes)[0], "CENTER")

        configuration["thresholds"]["mouth"] = 0.4
        detector.set_configuration(configuration)
        self.assertEqual(detector.update(blendshapes)[0], "CENTER")
        self.assertEqual(detector.update(blendshapes)[0], "LEFT")
        self.assertIn("mouth_left", detector.active_gestures)

    def test_direction_debounce_is_configurable(self):
        configuration = self.store.current_configuration
        configuration["direction_debounce_frames"] = 3
        detector = GestureDetector(configuration)
        blendshapes = {"mouthLeft": 0.6}

        self.assertEqual(detector.update(blendshapes)[0], "CENTER")
        self.assertEqual(detector.update(blendshapes)[0], "CENTER")
        self.assertEqual(detector.update(blendshapes)[0], "RIGHT")

    def test_wink_mapping_can_be_swapped_between_click_actions(self):
        configuration = self.store.current_configuration
        configuration["mappings"]["left_click"] = "right_wink"
        configuration["mappings"]["right_click"] = "left_wink"
        detector = GestureDetector(configuration)

        _, events = detector.update(
            {"eyeBlinkLeft": 0.8, "eyeBlinkRight": 0.0}
        )

        self.assertEqual(events, ["RIGHT CLICK"])
        self.assertEqual(detector.eye_state, "LEFT_WINK")

    def test_minimum_wink_duration_can_filter_short_winks(self):
        configuration = self.store.current_configuration
        configuration["minimum_wink_hold_ms"] = 100
        detector = GestureDetector(configuration)
        with patch(
            "gesture_detector.time.monotonic",
            side_effect=(10.0, 10.05, 10.11),
        ):
            self.assertEqual(
                detector.update(
                    {"eyeBlinkLeft": 0.8, "eyeBlinkRight": 0.0}
                )[1],
                [],
            )
            self.assertEqual(
                detector.update(
                    {"eyeBlinkLeft": 0.8, "eyeBlinkRight": 0.0}
                )[1],
                [],
            )
            self.assertEqual(
                detector.update(
                    {"eyeBlinkLeft": 0.8, "eyeBlinkRight": 0.0}
                )[1],
                ["LEFT CLICK"],
            )

    def test_double_click_uses_configured_hold_duration(self):
        detector = GestureDetector()
        closed_eyes = {"eyeBlinkLeft": 0.8, "eyeBlinkRight": 0.8}
        with patch("gesture_detector.time.monotonic", side_effect=(10.0, 10.6)):
            self.assertEqual(detector.update(closed_eyes)[1], [])
            self.assertEqual(
                detector.update(closed_eyes)[1],
                ["DOUBLE CLICK"],
            )

        configuration = self.store.current_configuration
        configuration["double_click_hold_ms"] = 1000
        detector.set_configuration(configuration)
        with patch("gesture_detector.time.monotonic", side_effect=(20.0, 20.6)):
            self.assertEqual(detector.update(closed_eyes)[1], [])
            self.assertEqual(detector.update(closed_eyes)[1], [])


if __name__ == "__main__":
    unittest.main()
