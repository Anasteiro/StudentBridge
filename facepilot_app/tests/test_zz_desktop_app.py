import copy
import math
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import cv2
import numpy as np

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication


class FakeFailSafeException(Exception):
    pass


class DesktopApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls._original_font = cls.app.font()
        fake_pyautogui = types.ModuleType("pyautogui")
        fake_pyautogui.size = lambda: (1920, 1080)
        fake_pyautogui.position = lambda: types.SimpleNamespace(x=0, y=0)
        fake_pyautogui.FailSafeException = FakeFailSafeException
        fake_pyautogui.FAILSAFE = True
        fake_pyautogui.PAUSE = 0
        with patch.dict(sys.modules, {"pyautogui": fake_pyautogui}):
            from desktop_app import CameraWorker, FacePilotWindow
            from accessibility_settings import AccessibilityProfileStore
            from gesture_settings import GestureConfigurationStore
            from virtual_keyboard import VirtualKeyboard

        cls.CameraWorker = CameraWorker
        cls.FacePilotWindow = FacePilotWindow
        cls.AccessibilityProfileStore = AccessibilityProfileStore
        cls.GestureConfigurationStore = GestureConfigurationStore
        cls.VirtualKeyboard = VirtualKeyboard

    @classmethod
    def tearDownClass(cls):
        cls.app.setFont(cls._original_font)

    def setUp(self):
        self._settings_dir = tempfile.TemporaryDirectory()
        self._settings_path = str(Path(self._settings_dir.name) / "settings.ini")

    def tearDown(self):
        self._settings_dir.cleanup()

    def make_window(self):
        store = self.AccessibilityProfileStore(
            QSettings(self._settings_path, QSettings.Format.IniFormat)
        )
        gesture_store = self.GestureConfigurationStore(
            QSettings(self._settings_path, QSettings.Format.IniFormat)
        )
        return self.FacePilotWindow(
            accessibility_store=store,
            gesture_store=gesture_store,
        )

    def test_main_window_and_keyboard_overlay_render_with_qt(self):
        with patch.object(cv2, "namedWindow") as named_window, patch.object(
            cv2, "imshow"
        ) as imshow:
            window = self.make_window()
            window.show()
            self.app.processEvents()

            self.assertEqual(window.windowTitle(), "FacePilot")
            self.assertEqual(window.start_button.text(), "Start camera")
            self.assertEqual(window.keyboard_button.text(), "Show keyboard")
            self.assertTrue(window.overlay.testAttribute(
                Qt.WidgetAttribute.WA_ShowWithoutActivating
            ))

            window.keyboard.toggle_visibility()
            self.app.processEvents()

            self.assertTrue(window.keyboard.visible)
            self.assertEqual(window.keyboard_button.text(), "Hide keyboard")
            self.assertTrue(window.overlay.isVisible())
            rendered_keyboard = window.overlay.grab().toImage()
            self.assertFalse(rendered_keyboard.isNull())
            self.assertEqual(
                rendered_keyboard.size(),
                window.overlay.size(),
            )
            named_window.assert_not_called()
            imshow.assert_not_called()
            window.close()
            self.app.processEvents()

    def test_demo_face_mesh_adds_visual_layers_to_preview_frame(self):
        import main

        frame = np.zeros((180, 240, 3), dtype=np.uint8)
        landmarks = [
            types.SimpleNamespace(
                x=0.5 + 0.3 * math.cos(2 * math.pi * index / 478),
                y=0.5 + 0.4 * math.sin(2 * math.pi * index / 478),
                z=0.0,
                visibility=1.0,
                presence=1.0,
            )
            for index in range(478)
        ]

        main.draw_face_mesh_demo(frame, landmarks)

        self.assertGreater(np.count_nonzero(frame), 0)

    def test_macos_keyboard_overlay_stays_front_without_activating(self):
        import desktop_app

        window = self.make_window()
        appkit = types.ModuleType("AppKit")
        appkit.NSFloatingWindowLevel = 3
        appkit.NSWindowCollectionBehaviorCanJoinAllSpaces = 1
        appkit.NSWindowCollectionBehaviorFullScreenAuxiliary = 256
        objc = types.ModuleType("objc")
        native_view = MagicMock()
        native_window = native_view.window.return_value
        objc.objc_object = MagicMock(return_value=native_view)

        with (
            patch.object(
                desktop_app.QApplication, "platformName", return_value="cocoa"
            ),
            patch.dict(sys.modules, {"AppKit": appkit, "objc": objc}),
            patch.object(window.overlay, "_position_overlay"),
            patch.object(window.overlay, "winId", return_value=1234),
            patch.object(window.overlay, "show") as show,
            patch.object(window.overlay, "raise_") as raise_window,
        ):
            window.overlay.show_keyboard(True)

        show.assert_called_once_with()
        raise_window.assert_not_called()
        native_window.setLevel_.assert_called_with(3)
        native_window.setCollectionBehavior_.assert_called_with(257)
        native_window.setHidesOnDeactivate_.assert_called_with(False)
        native_window.orderFrontRegardless.assert_called_once_with()
        self.assertTrue(
            window.overlay.windowFlags()
            & Qt.WindowType.WindowDoesNotAcceptFocus
        )
        self.assertTrue(
            window.overlay.testAttribute(
                Qt.WidgetAttribute.WA_ShowWithoutActivating
            )
        )
        window.close()

    def test_camera_open_failure_releases_camera_and_reports_error(self):
        camera = MagicMock()
        camera.isOpened.return_value = False
        keyboard = self.VirtualKeyboard()
        worker = self.CameraWorker(keyboard, camera_factory=lambda: camera)
        errors = []
        worker.error_raised.connect(errors.append)

        worker.run()

        camera.release.assert_called_once_with()
        self.assertEqual(errors, ["Could not open the camera."])

    def test_camera_permission_callback_returns_none_and_emits_result(self):
        window = self.make_window()
        window.camera_access_result.disconnect(window.camera_access_resolved)
        results = []
        window.camera_access_result.connect(
            results.append, Qt.ConnectionType.QueuedConnection
        )

        callback_result = window._camera_permission_completed(True)
        self.app.processEvents()

        self.assertIsNone(callback_result)
        self.assertEqual(results, [True])
        window.close()

    def test_accessibility_preferences_apply_live_to_window_and_keyboard(self):
        window = self.make_window()
        page = window.accessibility_settings
        self.assertEqual(page.profile_selector.count(), 4)
        page.profile_selector.setCurrentText("Default")
        page.reset_button.click()
        self.assertEqual(page.font_size_slider.value(), 13)
        self.assertIn("everyday use", page.profile_description.text())
        default_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertEqual(default_colors["background"], "#0D1422")
        self.assertEqual(default_colors["accent"], "#6BCAD3")
        self.assertFalse(page.high_contrast_checkbox.isChecked())

        page.font_size_slider.setValue(20)
        self.assertEqual(QApplication.font().pixelSize(), 20)
        self.assertEqual(window.keyboard._accessibility_font_scale, 20 / 13)

        page.high_contrast_checkbox.setChecked(True)
        high_contrast_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertEqual(high_contrast_colors["background"], "#FFFFFF")
        self.assertEqual(high_contrast_colors["accent"], "#005FCC")
        self.assertNotIn("#FFFF00", window.styleSheet())
        self.assertEqual(window.keyboard.SELECTED_COLOR, (204, 95, 0))
        self.assertEqual(window.keyboard.SELECTED_TEXT_COLOR, (255, 255, 255))

        page.focus_mode_checkbox.setChecked(True)
        self.assertTrue(window.direction_label.isHidden())
        page.focus_mode_checkbox.setChecked(False)
        self.assertFalse(window.direction_label.isHidden())

        page.profile_selector.setCurrentText("Dyslexia-friendly")
        self.assertEqual(QApplication.font().pixelSize(), 18)
        self.assertIn("warm paper-like", page.profile_description.text())
        self.assertFalse(page.high_contrast_checkbox.isChecked())
        dyslexia_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertEqual(dyslexia_colors["background"], "#FFF4DD")
        self.assertEqual(dyslexia_colors["accent"], "#365FE8")
        page.profile_selector.setCurrentText("ADHD-friendly")
        adhd_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertEqual(adhd_colors["background"], default_colors["background"])
        self.assertTrue(page.focus_mode_checkbox.isChecked())
        page.profile_selector.setCurrentText("High contrast")
        high_contrast_profile_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertTrue(page.high_contrast_checkbox.isChecked())
        self.assertEqual(
            high_contrast_profile_colors["background"], "#FFFFFF"
        )
        page.profile_selector.setCurrentText("Default")
        self.assertEqual(QApplication.font().pixelSize(), 20)
        self.assertTrue(page.high_contrast_checkbox.isChecked())
        migrated_colors = window._resolve_accessibility_colors(
            page.current_preferences
        )
        self.assertEqual(migrated_colors["background"], "#FFFFFF")
        self.assertNotIn("#FFFF00", window.styleSheet())
        window.close()

    def test_dashboard_camera_badge_tracks_status(self):
        window = self.make_window()

        window.update_camera_status("Camera running")
        self.assertEqual(window.camera_state_label.text(), "LIVE")
        self.assertEqual(window.camera_state_label.property("state"), "live")

        window.show_error("Camera permission was denied")
        self.assertEqual(window.camera_state_label.text(), "ATTENTION")
        self.assertEqual(window.camera_state_label.property("state"), "error")
        window.close()

    def test_gesture_page_saves_mappings_and_shows_live_detection(self):
        window = self.make_window()
        page = window.gesture_settings_page
        tabs = window.centralWidget()

        self.assertEqual(tabs.tabText(tabs.indexOf(page)), "Gestures")
        page._mapping_combos["move_left"].setCurrentIndex(
            page._mapping_combos["move_left"].findData("mouth_left")
        )
        page._mapping_combos["move_right"].setCurrentIndex(
            page._mapping_combos["move_right"].findData("mouth_right")
        )
        page.gesture_selector.setCurrentIndex(
            page.gesture_selector.findData("mouth_left")
        )
        page.threshold_slider.setValue(60)
        page.debounce_slider.setValue(3)
        page.wink_hold_slider.setValue(100)
        page.save_changes()

        saved = window.gesture_store.current_configuration
        self.assertEqual(saved["mappings"]["move_left"], "mouth_left")
        self.assertEqual(saved["thresholds"]["mouth"], 0.6)
        self.assertEqual(saved["direction_debounce_frames"], 3)
        self.assertEqual(saved["minimum_wink_hold_ms"], 100)
        self.assertIn("saved and applied", page.status_label.text())

        page.update_feedback(
            {
                "face_detected": True,
                "active_gestures": ("mouth_left",),
                "scores": {"mouth_left": 0.72},
                "test_mode": False,
            }
        )
        self.assertIn("Detected", page.detection_feedback.text())
        self.assertIn("72%", page.detection_feedback.text())
        window.close()

    def test_worker_processes_a_frame_and_closes_camera_and_landmarker(self):
        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.zeros((96, 128, 3), dtype=np.uint8))
        landmarker = MagicMock()
        landmarker.detect_for_video.return_value = MagicMock(
            face_landmarks=[], face_blendshapes=[]
        )
        worker = self.CameraWorker(
            self.VirtualKeyboard(),
            camera_factory=lambda: camera,
            landmarker_factory=lambda: landmarker,
        )
        frames = []
        errors = []
        metrics = []
        worker.frame_ready.connect(frames.append)
        worker.error_raised.connect(errors.append)
        worker.metrics_changed.connect(lambda *values: metrics.append(values))

        with patch.object(
            worker, "isInterruptionRequested", side_effect=[False, True]
        ), patch("desktop_app.facepilot.draw_hud") as debug_hud:
            worker.run()

        camera.release.assert_called_once_with()
        landmarker.close.assert_called_once_with()
        debug_hud.assert_not_called()
        self.assertEqual(errors, [])
        self.assertEqual(len(frames), 1)
        self.assertEqual(frames[0].shape, (96, 128, 3))
        self.assertEqual(len(metrics), 1)

    def test_gesture_dry_run_reports_actions_without_sending_input(self):
        import desktop_app

        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (
            True,
            np.zeros((96, 128, 3), dtype=np.uint8),
        )
        landmarks = [
            types.SimpleNamespace(
                x=0.5,
                y=0.5,
                z=0.0,
                visibility=1.0,
                presence=1.0,
            )
            for _ in range(478)
        ]
        landmarker = MagicMock()
        landmarker.detect_for_video.return_value = types.SimpleNamespace(
            face_landmarks=[landmarks],
            face_blendshapes=[[
                types.SimpleNamespace(category_name="eyeBlinkLeft", score=0.8),
                types.SimpleNamespace(category_name="eyeBlinkRight", score=0.0),
            ]],
        )
        worker = self.CameraWorker(
            self.VirtualKeyboard(),
            camera_factory=lambda: camera,
            landmarker_factory=lambda: landmarker,
        )
        configuration = copy.deepcopy(worker.gesture_configuration)
        configuration["minimum_wink_hold_ms"] = 0
        worker.set_gesture_configuration(configuration, test_mode=True)
        feedback = []
        worker.gesture_feedback.connect(feedback.append)

        with (
            patch.object(
                worker, "isInterruptionRequested", side_effect=[False, True]
            ),
            patch.object(desktop_app.pyautogui, "click", create=True) as click,
            patch.object(desktop_app.pyautogui, "moveRel", create=True) as move,
        ):
            worker.run()

        click.assert_not_called()
        move.assert_not_called()
        self.assertTrue(feedback[0]["test_mode"])
        self.assertIn("Left click", feedback[0]["test_actions"])

if __name__ == "__main__":
    unittest.main()
