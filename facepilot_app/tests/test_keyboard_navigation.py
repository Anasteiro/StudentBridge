import sys
import time
import types
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import MagicMock, call, patch

import numpy as np
import cv2

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from gesture_detector import GestureDetector

fake_pyautogui = types.ModuleType("pyautogui")
fake_pyautogui.size = lambda: (1920, 1080)
fake_pyautogui.position = lambda: types.SimpleNamespace(x=0, y=0)
fake_pyautogui.write = lambda text: None
fake_pyautogui.press = lambda key: None
fake_pyautogui.hotkey = lambda *keys: None
with patch.dict(sys.modules, {"pyautogui": fake_pyautogui}):
    import virtual_keyboard as keyboard_module
    from virtual_keyboard import (
        KEY_ROWS,
        MODE_KEYS,
        VirtualKeyboard,
        _MacKeyboardLayout,
        _WindowsKeyboardLayout,
    )


class KeyboardNavigationTests(unittest.TestCase):
    def test_virtual_keyboard_size_scales_with_screen_dimensions(self):
        with patch.object(fake_pyautogui, "size", return_value=(1280, 800)):
            keyboard = VirtualKeyboard()

        self.assertEqual(keyboard.width, 576)
        self.assertEqual(keyboard.full_height, 258)
        self.assertEqual(keyboard.minimized_height, 41)
        frame = keyboard._render()
        self.assertEqual(frame.shape, (258, 576, 3))
        self.assertTrue(all(
            0 <= left < right <= keyboard.width
            and 0 <= top < bottom <= keyboard.full_height
            for left, top, right, bottom, _ in keyboard._hit_regions
        ))

    def test_accessibility_preferences_scale_and_recolor_virtual_keyboard(self):
        keyboard = VirtualKeyboard()
        original_width = keyboard.width
        palette = {
            "background": "#123456",
            "control": "#234567",
            "border": "#345678",
            "foreground": "#456789",
            "muted": "#56789A",
            "keyboard_muted": "#6789AB",
            "accent": "#6789AB",
            "active": "#789ABC",
        }

        keyboard.set_accessibility_preferences(
            {"font_size": 21, "increase_controls": True},
            palette,
        )

        self.assertGreater(keyboard.width, original_width)
        self.assertEqual(keyboard._accessibility_font_scale, 21 / 13)
        self.assertEqual(keyboard.BACKGROUND, (0x56, 0x34, 0x12))
        self.assertEqual(keyboard.TEXT_COLOR, (0x89, 0x67, 0x45))
        self.assertEqual(keyboard.MUTED_COLOR, (0xAB, 0x89, 0x67))

    def test_showing_keyboard_starts_in_gestures_mode(self):
        keyboard = VirtualKeyboard()
        keyboard.mode = "face"

        with patch.object(keyboard, "_set_native_visibility"), \
             patch.object(keyboard, "show"):
            keyboard.set_visible(True)

        self.assertEqual(keyboard.mode, "keyboard")

    def test_keyboard_does_not_inject_text_without_accessibility_permission(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.input_allowed = False

        with patch.object(fake_pyautogui, "write") as write:
            result = keyboard._activate_key(KEY_ROWS[1][0])

        self.assertEqual(
            result, "Enable macOS Accessibility access to type"
        )
        write.assert_not_called()

    def test_qt_managed_keyboard_bypasses_legacy_window_backends(self):
        keyboard = VirtualKeyboard()
        show_overlay = MagicMock()
        render_overlay = MagicMock()
        keyboard.attach_qt_overlay(show_overlay, render_overlay, (0, 0, 800, 200))

        with patch.object(keyboard_module.platform, "system", return_value="Darwin"), \
             patch.object(cv2, "namedWindow") as named_window, \
             patch.object(cv2, "imshow") as imshow:
            keyboard.open()
            keyboard.set_visible(True)
            keyboard.close()

        self.assertEqual(
            [call.args[0] for call in show_overlay.call_args_list],
            [False, True, False],
        )
        self.assertEqual(render_overlay.call_count, 1)
        named_window.assert_not_called()
        imshow.assert_not_called()

    def test_smile_toggles_keyboard_once_until_released(self):
        fake_quartz = types.ModuleType("Quartz")
        with patch.dict(
            sys.modules,
            {"pyautogui": fake_pyautogui, "Quartz": fake_quartz},
        ):
            import main

        keyboard = VirtualKeyboard()
        points = [types.SimpleNamespace(x=0.5, y=0.5)] * 468
        scores = (
            (0.69, 0.69),
            (0.71, 0.71),
            (0.71, 0.71),
            (0.45, 0.45),
            (0.39, 0.39),
            (0.71, 0.71),
            (0.39, 0.39),
        )
        results = []
        for left_smile, right_smile in scores:
            categories = [
                types.SimpleNamespace(category_name="mouthSmileLeft", score=left_smile),
                types.SimpleNamespace(category_name="mouthSmileRight", score=right_smile),
            ]
            results.append(types.SimpleNamespace(
                face_landmarks=[points],
                face_blendshapes=[categories],
            ))
        face_landmarker = MagicMock()
        face_landmarker.detect_for_video.side_effect = results
        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.zeros((100, 300, 3), dtype=np.uint8))

        with ExitStack() as stack:
            stack.enter_context(patch.object(main, "VirtualKeyboard", return_value=keyboard))
            stack.enter_context(patch.object(main, "open_camera", return_value=camera))
            stack.enter_context(patch.object(main, "draw_face_mesh"))
            stack.enter_context(patch.object(main, "draw_hud"))
            stack.enter_context(patch.object(main.mp, "Image"))
            stack.enter_context(patch.object(
                main.vision.FaceLandmarker,
                "create_from_options",
                return_value=face_landmarker,
            ))
            for name in (
                "open", "close", "show", "poll_x11_events", "draw_main_toggle",
                "update_backspace_hold", "_set_native_visibility",
            ):
                stack.enter_context(patch.object(keyboard, name))
            toggle = stack.enter_context(
                patch.object(keyboard, "toggle_visibility", wraps=keyboard.toggle_visibility)
            )
            for name in ("namedWindow", "setMouseCallback", "imshow", "destroyAllWindows"):
                stack.enter_context(patch.object(main.cv2, name))
            stack.enter_context(patch.object(
                main.cv2,
                "waitKey",
                side_effect=[-1] * (len(results) - 1) + [ord("q")],
            ))
            stack.enter_context(patch.object(fake_pyautogui, "FailSafeException", Exception, create=True))
            main.main()

        self.assertEqual(toggle.call_count, 2)
        self.assertFalse(keyboard.visible)

    def test_language_switch_changes_system_group_and_keyboard_labels(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        language_key = next(key for key in KEY_ROWS[-1] if key.action == "language")
        current = ["en"]
        layout = MagicMock()
        layout.current_language.side_effect = lambda: current[0]
        layout.set_language.side_effect = lambda language: current.__setitem__(0, language) or language
        layout.key_label.return_value = ""
        keyboard._keyboard_layout = layout

        self.assertEqual(keyboard._activate_key(language_key), "Language: EL")
        self.assertEqual(current[0], "el")
        self.assertEqual(keyboard.language, "el")
        self.assertEqual(keyboard._activate_key(language_key), "Language: EN")
        self.assertEqual(current[0], "en")
        self.assertEqual(keyboard.language, "en")
        self.assertEqual(layout.set_language.call_args_list[0].args, ("el",))
        self.assertEqual(layout.set_language.call_args_list[1].args, ("en",))

    def test_macos_language_switch_selects_enabled_input_source(self):
        layout = _MacKeyboardLayout.__new__(_MacKeyboardLayout)
        layout._sources = {"en": 100, "el": 200}
        layout._hitoolbox = types.SimpleNamespace(
            TISSelectInputSource=MagicMock(return_value=0)
        )

        self.assertEqual(layout.set_language("el"), "el")
        layout._hitoolbox.TISSelectInputSource.assert_called_once_with(200)
        self.assertEqual(layout.key_label("w", "el", False), "ς")
        self.assertEqual(layout.key_label("w", "el", True), "Σ")

    def test_macos_language_switch_reports_missing_greek_source(self):
        layout = _MacKeyboardLayout.__new__(_MacKeyboardLayout)
        layout._sources = {"en": 100}

        with self.assertRaisesRegex(RuntimeError, "Enable both English and Greek"):
            layout.set_language("el")

    def test_windows_language_switch_requests_layout_for_active_application(self):
        active_layout = [0x04090409]
        user32 = types.SimpleNamespace(
            GetForegroundWindow=MagicMock(return_value=100),
            GetWindowThreadProcessId=MagicMock(return_value=200),
            GetKeyboardLayout=MagicMock(
                side_effect=lambda thread_id: active_layout[0]
            ),
            LoadKeyboardLayoutW=MagicMock(
                side_effect=lambda klid, flags: int(klid, 16)
            ),
            SendMessageTimeoutW=MagicMock(
                side_effect=lambda window, message, wparam, layout, flags,
                timeout, result: active_layout.__setitem__(0, layout.value) or 1
            ),
        )
        layout = _WindowsKeyboardLayout(user32)

        self.assertEqual(layout.current_language(), "en")
        self.assertEqual(layout.set_language("el"), "el")
        self.assertEqual(active_layout[0] & 0xFFFF, 0x0408)
        self.assertEqual(
            user32.SendMessageTimeoutW.call_args.args[0:2],
            (100, layout.WM_INPUTLANGCHANGEREQUEST),
        )
        self.assertEqual(layout.key_label("w", "el", False), "ς")
        self.assertEqual(layout.key_label("w", "el", True), "Σ")

        with layout.use_english_for_shortcut():
            self.assertEqual(layout.current_language(), "en")
        self.assertEqual(layout.current_language(), "el")

    def test_windows_language_switch_reports_missing_greek_layout(self):
        user32 = types.SimpleNamespace(
            GetForegroundWindow=MagicMock(return_value=100),
            GetWindowThreadProcessId=MagicMock(return_value=200),
            GetKeyboardLayout=MagicMock(return_value=0x04090409),
            LoadKeyboardLayoutW=MagicMock(
                side_effect=lambda klid, flags: (
                    0x04090409 if klid == "00000409" else 0x04090409
                )
            ),
            SendMessageTimeoutW=MagicMock(return_value=1),
        )

        with self.assertRaisesRegex(RuntimeError, "Enable English \\(US\\) and Greek"):
            _WindowsKeyboardLayout(user32)

    def test_greek_key_labels_and_typing_use_layout_symbols(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.language = "el"
        layout = MagicMock()
        labels = {"a": ("α", "Α"), "q": (";", ":"), "w": ("ς", "Σ")}
        layout.key_label.side_effect = lambda value, language, shifted: labels.get(
            value, (value, value.upper())
        )[int(shifted)]
        keyboard._keyboard_layout = layout
        alpha = KEY_ROWS[2][1]
        final_sigma = KEY_ROWS[1][1]

        self.assertEqual(keyboard._character_to_type(alpha), "α")
        self.assertEqual(keyboard._character_to_type(final_sigma), "ς")
        keyboard.shift_active = True
        self.assertEqual(keyboard._character_to_type(alpha), "Α")
        keyboard.shift_active = False

        with patch.object(fake_pyautogui, "write") as write:
            self.assertEqual(keyboard._activate_key(alpha), "Typed α")
            write.assert_called_once_with("a")
            self.assertEqual(keyboard._activate_key(final_sigma), "Typed ς")
            write.assert_called_with("w")

    def test_one_shot_ctrl_shift_and_special_keys(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        ctrl = next(key for key in KEY_ROWS[-1] if key.action == "ctrl")
        shift = next(key for key in KEY_ROWS[3] if key.action == "shift")
        backspace = KEY_ROWS[0][-1]
        letter = KEY_ROWS[2][1]

        with patch.object(fake_pyautogui, "hotkey") as hotkey, \
             patch.object(fake_pyautogui, "write") as write:
            keyboard._activate_key(ctrl)
            keyboard._activate_key(shift)
            hotkey.assert_not_called()
            keyboard._activate_key(letter)
            hotkey.assert_called_once_with("ctrl", "shift", "a")
            self.assertFalse(keyboard.ctrl_active)
            self.assertFalse(keyboard.shift_active)
            keyboard._activate_key(letter)
            write.assert_called_once_with("a")

            keyboard._activate_key(shift)
            keyboard._activate_key(letter)
            self.assertEqual(write.call_args.args, ("A",))
            keyboard._activate_key(shift)
            keyboard._activate_key(KEY_ROWS[0][1])
            self.assertEqual(write.call_args.args, ("!",))
            keyboard._activate_key(shift)
            keyboard._activate_key(KEY_ROWS[2][-1])
            self.assertEqual(hotkey.call_args.args, ("shift", "enter"))
            self.assertFalse(keyboard.shift_active)
            keyboard._activate_key(ctrl)
            keyboard._activate_key(backspace)
            self.assertEqual(hotkey.call_args.args, ("ctrl", "backspace"))
            self.assertFalse(keyboard.ctrl_active)
            keyboard._activate_key(ctrl)
            keyboard._activate_key(ctrl)
            self.assertFalse(keyboard.ctrl_active)

    def test_mouse_backspace_hold_accelerates_and_stops(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard._render()
        left, top, right, bottom, _ = next(
            rect for rect in keyboard._hit_regions if rect[4].action == "backspace"
        )
        x, y = (left + right) // 2, (top + bottom) // 2
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "press") as press:
            keyboard._on_keyboard_mouse(cv2.EVENT_LBUTTONDOWN, x, y, 0, None)
            press.assert_called_once_with("backspace")
            clock[0] = 10.17
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 1)
            clock[0] = 10.18
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 2)
            first_interval = keyboard._backspace_next - clock[0]
            clock[0] = 12.0
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 3)
            self.assertLess(keyboard._backspace_next - clock[0], first_interval)
            keyboard._on_keyboard_mouse(cv2.EVENT_LBUTTONUP, x, y, 0, None)
            clock[0] = 13.0
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 3)

            keyboard._on_keyboard_mouse(cv2.EVENT_LBUTTONDOWN, x, y, 0, None)
            keyboard._on_keyboard_mouse(cv2.EVENT_MOUSEMOVE, 0, 0, 0, None)
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 4)
            keyboard._on_keyboard_mouse(cv2.EVENT_LBUTTONDOWN, x, y, 0, None)
            keyboard.set_mode("mouse")
            clock[0] = 14.0
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, 5)

    def test_wink_backspace_hold_preserves_ctrl_and_stops_on_loss(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        ctrl = next(key for key in KEY_ROWS[-1] if key.action == "ctrl")
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "hotkey") as hotkey:
            keyboard._activate_key(ctrl)
            keyboard.selected_key = KEY_ROWS[0][-1]
            keyboard.activate_selected_key("LEFT_WINK")
            hotkey.assert_called_once_with("ctrl", "backspace")
            self.assertFalse(keyboard.ctrl_active)
            clock[0] = 10.5
            keyboard.update_backspace_hold("LEFT_WINK")
            self.assertEqual(hotkey.call_count, 2)
            keyboard.activate_selected_key("LEFT_WINK")
            with patch.object(keyboard, "_set_native_visibility"), \
                 patch.object(keyboard, "_set_x11_mouse_overlay_visible"):
                keyboard.set_visible(False)
            clock[0] = 13.0
            keyboard.update_backspace_hold("LEFT_WINK")
            self.assertEqual(hotkey.call_count, 2)
            self.assertEqual(hotkey.call_args.args, ("ctrl", "backspace"))
            keyboard.update_backspace_hold("OPEN")
            clock[0] = 12.0
            keyboard.update_backspace_hold("LEFT_WINK")
            self.assertEqual(hotkey.call_count, 2)

    def test_backspace_repeat_is_fast_at_20_fps(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("LEFT_WINK")
            for frame in range(1, 21):
                clock[0] = 10.0 + frame * 0.05
                keyboard.update_backspace_hold("LEFT_WINK")
            self.assertGreaterEqual(press.call_count, 10)
            keyboard.update_backspace_hold("OPEN")
            count = press.call_count
            clock[0] = 12.0
            keyboard.update_backspace_hold("OPEN")
            self.assertEqual(press.call_count, count)

    def test_backspace_repeat_is_fast_at_10_fps(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("LEFT_WINK")
            for frame in range(1, 11):
                clock[0] = 10.0 + frame * 0.1
                keyboard.update_backspace_hold("LEFT_WINK")
            self.assertGreaterEqual(press.call_count, 10)

    def test_wink_hold_survives_uncertain_blink_scores_without_extra_clicks(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("LEFT_WINK")
            clock[0] = 10.3
            keyboard.update_backspace_hold(
                "OPEN", left_eye=0.45, right_eye=0.0
            )
            self.assertEqual(press.call_count, 2)

            clock[0] = 10.5
            keyboard.update_backspace_hold(
                "OPEN", left_eye=0.35, right_eye=0.0
            )
            self.assertEqual(press.call_count, 2)
            keyboard.activate_selected_key("LEFT_WINK")
            self.assertEqual(press.call_count, 2)
            keyboard.update_backspace_hold(
                "LEFT_WINK", left_eye=0.9, right_eye=0.0
            )
            self.assertEqual(press.call_count, 3)

            keyboard.update_backspace_hold(
                "OPEN", left_eye=0.1, right_eye=0.0
            )
            clock[0] = 11.0
            keyboard.update_backspace_hold(
                "LEFT_WINK", left_eye=0.9, right_eye=0.0
            )
            self.assertEqual(press.call_count, 3)

    def test_right_wink_pauses_for_other_eye_and_stops_on_both_closed(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        clock = [10.0]
        with patch.object(time, "monotonic", side_effect=lambda: clock[0]), \
             patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("RIGHT_WINK")
            clock[0] = 10.3
            keyboard.update_backspace_hold("OPEN", left_eye=0.48, right_eye=0.9)
            self.assertEqual(press.call_count, 1)
            keyboard.update_backspace_hold("RIGHT_WINK", left_eye=0.4, right_eye=0.45)
            self.assertEqual(press.call_count, 2)
            keyboard.update_backspace_hold("BOTH_CLOSED", left_eye=0.9, right_eye=0.9)
            clock[0] = 11.0
            keyboard.update_backspace_hold("RIGHT_WINK", left_eye=0.0, right_eye=0.9)
            self.assertEqual(press.call_count, 2)

    def test_main_holds_backspace_for_a_simulated_wink(self):
        with patch.dict(sys.modules, {"pyautogui": fake_pyautogui}):
            import main

        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        points = [types.SimpleNamespace(x=0.5, y=0.5)] * 468

        def result(blink):
            categories = [
                types.SimpleNamespace(category_name="eyeBlinkLeft", score=blink),
                types.SimpleNamespace(category_name="eyeBlinkRight", score=0.0),
            ]
            return types.SimpleNamespace(face_landmarks=[points], face_blendshapes=[categories])

        results = (
            [result(0.0)] * 2
            + [result(0.9)] * 2
            + [result(0.45)]
            + [result(0.9)] * 19
            + [result(0.45)]
            + [result(0.9)] * 12
            + [types.SimpleNamespace(face_landmarks=[])]
            + [result(0.9)] * 8
            + [result(0.0)] * 20
            + [result(0.9)] * 5
            + [result(0.0)] * 10
        )
        detector = MagicMock()
        detector.detect_for_video.side_effect = results
        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.zeros((100, 300, 3), dtype=np.uint8))
        press_frames = []

        with ExitStack() as stack:
            stack.enter_context(patch.object(main, "VirtualKeyboard", return_value=keyboard))
            stack.enter_context(patch.object(main, "open_camera", return_value=camera))
            stack.enter_context(patch.object(main, "draw_face_mesh"))
            stack.enter_context(patch.object(main, "draw_hud"))
            stack.enter_context(patch.object(main.mp, "Image"))
            stack.enter_context(patch.object(main.vision.FaceLandmarker, "create_from_options", return_value=detector))
            stack.enter_context(patch.object(
                main.time, "monotonic",
                side_effect=lambda: 100 + detector.detect_for_video.call_count / 20
            ))
            for name in ("open", "close", "show", "poll_x11_events", "draw_main_toggle"):
                stack.enter_context(patch.object(keyboard, name))
            for name in ("namedWindow", "setMouseCallback", "imshow", "destroyAllWindows"):
                stack.enter_context(patch.object(main.cv2, name))
            stack.enter_context(patch.object(
                main.cv2, "waitKey", side_effect=[-1] * (len(results) - 1) + [ord("q")]
            ))
            stack.enter_context(patch.object(
                fake_pyautogui, "press",
                side_effect=lambda key: press_frames.append(
                    (detector.detect_for_video.call_count, key)
                )
            ))
            stack.enter_context(patch.object(fake_pyautogui, "FailSafeException", Exception, create=True))
            main.main()

        self.assertGreater(len(press_frames), 2)
        self.assertEqual(press_frames[0], (3, "backspace"))
        self.assertTrue(any(7 <= frame <= 9 for frame, _ in press_frames))
        self.assertIn((67, "backspace"), press_frames)
        self.assertTrue(all(
            (frame <= 37 or 67 <= frame <= 71) and key == "backspace"
            for frame, key in press_frames
        ))

    def test_face_loss_blocks_backspace_until_eyes_reopen(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        with patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("LEFT_WINK")
            keyboard.update_backspace_hold("OPEN", face_detected=False)
            keyboard.activate_selected_key("LEFT_WINK")
            keyboard.activate_selected_key()
            press.assert_called_once_with("backspace")
            keyboard.update_backspace_hold("OPEN", face_detected=True)
            keyboard.activate_selected_key("LEFT_WINK")
            self.assertEqual(press.call_count, 2)

    def test_face_reacquisition_does_not_treat_partial_wink_as_open(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard.selected_key = KEY_ROWS[0][-1]
        with patch.object(fake_pyautogui, "press") as press:
            keyboard.activate_selected_key("LEFT_WINK")
            keyboard.update_backspace_hold("OPEN", face_detected=False)
            keyboard.update_backspace_hold("OPEN", left_eye=0.45, right_eye=0.0)
            keyboard.activate_selected_key("LEFT_WINK")
            press.assert_called_once_with("backspace")
            keyboard.update_backspace_hold("OPEN", left_eye=0.0, right_eye=0.0)
            keyboard.activate_selected_key("LEFT_WINK")
            self.assertEqual(press.call_count, 2)

    def test_layout_edges_and_wink_activation(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard._render()
        keyboard.selected_key = KEY_ROWS[2][1]
        keyboard.move_selection("right")
        self.assertIs(keyboard.selected_key, KEY_ROWS[2][2])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, KEY_ROWS[2][1])
        keyboard.selected_key = KEY_ROWS[0][-1]
        keyboard.move_selection("right")
        self.assertIs(keyboard.selected_key, KEY_ROWS[0][0])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, KEY_ROWS[0][-1])
        keyboard.move_selection("up")
        self.assertIs(keyboard.selected_key, MODE_KEYS[1])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, MODE_KEYS[1])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])
        keyboard.move_selection("right")
        self.assertIs(keyboard.selected_key, MODE_KEYS[1])
        keyboard.move_selection("left")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])
        keyboard.move_selection("down")
        self.assertIn(keyboard.selected_key, KEY_ROWS[0])
        keyboard.selected_key = MODE_KEYS[0]
        keyboard.move_selection("up")
        self.assertIn(keyboard.selected_key, KEY_ROWS[-1])
        keyboard.selected_key = KEY_ROWS[-1][-1]
        keyboard.move_selection("down")
        self.assertIs(keyboard.selected_key, MODE_KEYS[-1])
        keyboard.selected_key = KEY_ROWS[2][1]
        keyboard.move_selection("up")
        self.assertIn(keyboard.selected_key, KEY_ROWS[1])
        keyboard.move_selection("down")
        self.assertIn(keyboard.selected_key, KEY_ROWS[2])

        detector = GestureDetector()
        with patch("gesture_detector.time.monotonic", return_value=10), \
             patch.object(fake_pyautogui, "write") as write:
            _, events = detector.update({"eyeBlinkLeft": 0.9, "eyeBlinkRight": 0.0})
            self.assertEqual(events, ["LEFT CLICK"])
            keyboard.activate_selected_key()
            write.assert_called_once_with(keyboard.selected_key.value)
        keyboard.visible = False
        self.assertIsNone(keyboard.activate_selected_key())

    def test_mode_keys_only_offer_face_and_gestures(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard._render()
        self.assertEqual([key.label for key in MODE_KEYS], ["Face", "Gestures"])
        keyboard.selected_key = KEY_ROWS[0][0]
        keyboard.move_selection("up")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])
        detector = GestureDetector()
        with patch("gesture_detector.time.monotonic", return_value=10):
            _, events = detector.update({"eyeBlinkLeft": 0.9})
        self.assertEqual(events, ["LEFT CLICK"])
        self.assertEqual(keyboard.activate_selected_key(), "Mode: face")
        self.assertEqual(keyboard.mode, "face")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])
        keyboard.set_mode("keyboard")
        keyboard.move_selection("right")
        self.assertEqual(keyboard.activate_selected_key(), "Mode: keyboard")
        self.assertIs(keyboard.selected_key, MODE_KEYS[1])

        left, top, right, bottom, _ = next(
            rect for rect in keyboard._hit_regions if rect[4] is MODE_KEYS[0]
        )
        keyboard._on_keyboard_mouse(
            cv2.EVENT_LBUTTONDOWN, (left + right) // 2, (top + bottom) // 2, 0, None
        )
        self.assertEqual(keyboard.mode, "face")
        self.assertIs(keyboard.selected_key, MODE_KEYS[0])

    def test_non_x11_hide_destroys_and_show_recreates_window(self):
        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard._opened = True
        keyboard.mode = "keyboard"
        with ExitStack() as stack:
            stack.enter_context(patch.object(
                keyboard_module.platform, "system", return_value="Windows"
            ))
            destroy = stack.enter_context(patch.object(cv2, "destroyWindow"))
            create = stack.enter_context(patch.object(cv2, "namedWindow"))
            stack.enter_context(patch.object(cv2, "setMouseCallback"))
            stack.enter_context(patch.object(cv2, "imshow"))
            stack.enter_context(patch.object(keyboard, "_set_topmost"))
            stack.enter_context(patch.object(keyboard, "show"))
            keyboard.set_visible(False)
            self.assertFalse(keyboard._opened)
            keyboard.set_visible(True)
        destroy.assert_called_once()
        create.assert_called_once()
        self.assertTrue(keyboard._opened)
        self.assertEqual(keyboard.mode, "keyboard")

    def test_face_mode_with_keyboard_tracks_like_hidden_mode_without_typing(self):
        fake_quartz = types.ModuleType("Quartz")
        with patch.dict(
            sys.modules,
            {"pyautogui": fake_pyautogui, "Quartz": fake_quartz},
        ):
            import main

        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.mode = "face"
        points = [types.SimpleNamespace(x=0.5, y=0.5)] * 468
        result = types.SimpleNamespace(
            face_landmarks=[points],
            face_blendshapes=[[]],
        )
        face_landmarker = MagicMock()
        face_landmarker.detect_for_video.return_value = result
        gesture_detector = MagicMock()
        gesture_detector.eye_state = "OPEN"
        gesture_detector.update.side_effect = [
            ("LEFT", ["LEFT CLICK"]),
            ("LEFT", ["LEFT CLICK"]),
        ]
        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.zeros((100, 300, 3), dtype=np.uint8))
        clock = [100.0]

        def monotonic():
            clock[0] += 0.1
            return clock[0]

        with ExitStack() as stack:
            stack.enter_context(patch.object(main, "VirtualKeyboard", return_value=keyboard))
            stack.enter_context(patch.object(main, "GestureDetector", return_value=gesture_detector))
            stack.enter_context(patch.object(main, "open_camera", return_value=camera))
            stack.enter_context(patch.object(main, "draw_face_mesh"))
            stack.enter_context(patch.object(main, "draw_hud"))
            stack.enter_context(patch.object(main.mp, "Image"))
            stack.enter_context(patch.object(
                main.vision.FaceLandmarker,
                "create_from_options",
                return_value=face_landmarker,
            ))
            stack.enter_context(patch.object(main.time, "monotonic", side_effect=monotonic))
            stack.enter_context(patch.object(main, "MIN_SPEED", 100))
            stack.enter_context(patch.object(main, "ACCELERATION", 0))
            stack.enter_context(patch.object(main, "SMOOTHING_TIME", 0.000001))
            for name in (
                "open", "close", "show", "poll_x11_events", "draw_main_toggle",
                "update_backspace_hold",
            ):
                stack.enter_context(patch.object(keyboard, name))
            toggle_face_pointer = stack.enter_context(
                patch.object(keyboard, "toggle_from_face_pointer")
            )
            toggle_face_pointer.return_value = None
            activate_hovered_key = stack.enter_context(
                patch.object(keyboard, "activate_hovered_key")
            )
            pointer_over_keyboard = stack.enter_context(
                patch.object(keyboard, "is_pointer_over_window", side_effect=[False, True])
            )
            for name in ("namedWindow", "setMouseCallback", "imshow", "destroyAllWindows"):
                stack.enter_context(patch.object(main.cv2, name))
            stack.enter_context(patch.object(main.cv2, "waitKey", side_effect=[-1, ord("q")]))
            move = stack.enter_context(patch.object(fake_pyautogui, "moveRel", create=True))
            click = stack.enter_context(
                patch.object(fake_pyautogui, "click", create=True)
            )
            double_click = stack.enter_context(patch.object(main, "execute_double_click"))
            stack.enter_context(patch.object(
                fake_pyautogui, "FailSafeException", Exception, create=True
            ))
            main.main()

        move.assert_called()
        self.assertEqual(sum(call.args[0] for call in move.call_args_list), -11)
        click.assert_called_once_with(button="left")
        double_click.assert_not_called()
        self.assertEqual(toggle_face_pointer.call_count, 2)
        activate_hovered_key.assert_not_called()
        self.assertEqual(pointer_over_keyboard.call_count, 2)

    def test_main_routes_simulated_face_and_wink_to_selected_key(self):
        with patch.dict(sys.modules, {"pyautogui": fake_pyautogui}):
            import main

        keyboard = VirtualKeyboard()
        keyboard.visible = True
        keyboard.set_mode("keyboard")
        keyboard._render()
        points = [types.SimpleNamespace(x=0.5, y=0.5)] * 468
        neutral = {}
        right = {"mouthLeft": 0.6}
        left = {"mouthRight": 0.6}
        up = {"browInnerUp": 0.7, "browOuterUpLeft": 0.7, "browOuterUpRight": 0.7}
        down = {"jawOpen": 0.7}
        wink = {"eyeBlinkLeft": 0.9}

        def result(landmarks, scores):
            categories = [
                types.SimpleNamespace(category_name=name, score=value)
                for name, value in scores.items()
            ]
            return types.SimpleNamespace(
                face_landmarks=[landmarks], face_blendshapes=[categories]
            )

        results = (
            [result(points, right)] * 3
            + [result(points, neutral)] * 2
            + [result(points, right)] * 50
            + [result(points, dict(right, eyeBlinkLeft=0.9))]
            + [result(points, right)] * 10
            + [result(points, left)] * 3
            + [types.SimpleNamespace(face_landmarks=[])]
            + [result(points, left)] * 3
            + [result(points, neutral)] * 2
            + [result(points, right)] * 2
            + [result(points, neutral)] * 2
            + [result(points, up)] * 5
            + [result(points, neutral)] * 2
            + [result(points, down)] * 2
            + [result(points, neutral)] * 2
            + [result(points, left)] * 2
            + [result(points, wink)]
        )
        detector = MagicMock()
        detector.detect_for_video.side_effect = results
        movement_frames = []
        selections_made = []
        move_selection = keyboard.move_selection

        def record_selection(direction):
            movement_frames.append(detector.detect_for_video.call_count)
            previous = keyboard.selected_key
            move_selection(direction)
            selections_made.append((previous, keyboard.selected_key))

        camera = MagicMock()
        camera.isOpened.return_value = True
        camera.read.return_value = (True, np.zeros((100, 300, 3), dtype=np.uint8))

        with ExitStack() as stack:
            stack.enter_context(patch.object(main, "VirtualKeyboard", return_value=keyboard))
            stack.enter_context(patch.object(main, "open_camera", return_value=camera))
            stack.enter_context(patch.object(main, "draw_face_mesh"))
            stack.enter_context(patch.object(main, "draw_hud"))
            stack.enter_context(patch.object(main.mp, "Image"))
            stack.enter_context(patch.object(main.vision.FaceLandmarker, "create_from_options", return_value=detector))
            stack.enter_context(
                patch.object(main.time, "monotonic",
                             side_effect=lambda: 100 + detector.detect_for_video.call_count / 20)
            )
            for name in ("open", "close", "show", "poll_x11_events", "draw_main_toggle"):
                stack.enter_context(patch.object(keyboard, name))
            for name in ("namedWindow", "setMouseCallback", "imshow", "destroyAllWindows"):
                stack.enter_context(patch.object(main.cv2, name))
            stack.enter_context(patch.object(main.cv2, "waitKey", side_effect=[-1] * (len(results) - 1) + [ord("q")]))
            stack.enter_context(patch.object(fake_pyautogui, "write"))
            stack.enter_context(patch.object(fake_pyautogui, "press"))
            move = stack.enter_context(patch.object(fake_pyautogui, "moveRel", create=True))
            selections = stack.enter_context(
                patch.object(keyboard, "move_selection", side_effect=record_selection)
            )
            activations = stack.enter_context(
                patch.object(keyboard, "activate_selected_key", wraps=keyboard.activate_selected_key)
            )
            stack.enter_context(patch.object(fake_pyautogui, "FailSafeException", Exception, create=True))
            main.main()

        first_hold = [frame for frame in movement_frames if frame <= 55]
        self.assertEqual(first_hold[:2], [7, 13])
        self.assertLess(first_hold[-1] - first_hold[-2], first_hold[2] - first_hold[1])
        self.assertLessEqual(first_hold[-1] - first_hold[-2], 2)
        self.assertTrue(any(
            before is KEY_ROWS[2][-1] and after is KEY_ROWS[2][0]
            for before, after in selections_made[:len(first_hold)]
        ))
        self.assertEqual(movement_frames[len(first_hold):], [77, 81, 88, 92])
        self.assertEqual(
            [call.args[0] for call in selections.call_args_list],
            ["right"] * len(first_hold) + ["right", "up", "down", "left"],
        )
        self.assertEqual(activations.call_count, 2)
        move.assert_not_called()

    def test_open_camera_prefers_builtin_and_never_falls_back_to_iphone(self):
        fake_quartz = types.ModuleType("Quartz")
        with patch.dict(
            sys.modules,
            {"pyautogui": fake_pyautogui, "Quartz": fake_quartz},
        ):
            import main

        continuity_camera = MagicMock()
        continuity_camera.deviceType.return_value = "continuity-camera"
        continuity_camera.uniqueID.return_value = "b"
        builtin_camera = MagicMock()
        builtin_camera.deviceType.return_value = "built-in-wide-angle"
        builtin_camera.uniqueID.return_value = "a"
        devices = {
            "video": [continuity_camera, builtin_camera],
            "muxed": [],
        }
        avfoundation = types.SimpleNamespace(
            AVCaptureDevice=types.SimpleNamespace(
                devicesWithMediaType_=MagicMock(
                    side_effect=lambda media_type: devices[media_type]
                )
            ),
            AVMediaTypeVideo="video",
            AVMediaTypeMuxed="muxed",
            AVCaptureDeviceTypeBuiltInWideAngleCamera="built-in-wide-angle",
        )
        unavailable_camera = MagicMock()
        unavailable_camera.isOpened.return_value = False
        empty_camera = MagicMock()
        empty_camera.isOpened.return_value = False
        with (
            patch.object(main.platform, "system", return_value="Darwin"),
            patch.dict(sys.modules, {"AVFoundation": avfoundation}),
            patch.object(
                main.cv2,
                "VideoCapture",
                side_effect=[unavailable_camera, empty_camera],
            ) as capture,
        ):
            self.assertIs(main.open_camera(), empty_camera)

        self.assertEqual(
            capture.call_args_list,
            [
                call(0, main.cv2.CAP_AVFOUNDATION),
                call(),
            ],
        )
        unavailable_camera.release.assert_called_once_with()
        self.assertEqual(
            avfoundation.AVCaptureDevice.devicesWithMediaType_.call_args_list,
            [call("video"), call("muxed")],
        )

        with (
            patch.object(main.platform, "system", return_value="Darwin"),
            patch.dict(
                sys.modules,
                {
                    "AVFoundation": types.SimpleNamespace(
                        AVCaptureDevice=types.SimpleNamespace(
                            devicesWithMediaType_=MagicMock(
                                side_effect=lambda media_type: (
                                    [continuity_camera]
                                    if media_type == "video"
                                    else []
                                )
                            )
                        ),
                        AVMediaTypeVideo="video",
                        AVMediaTypeMuxed="muxed",
                        AVCaptureDeviceTypeBuiltInWideAngleCamera="built-in-wide-angle",
                    )
                },
            ),
            patch.object(main.cv2, "VideoCapture", return_value=empty_camera) as capture,
        ):
            camera = main.open_camera()

        self.assertFalse(camera.isOpened())
        capture.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
