"""PySide6 desktop application and background camera/gesture worker."""

import copy
import math
import platform
import time
from pathlib import Path

import cv2
import mediapipe as mp
import pyautogui
from PySide6.QtCore import QRectF, Qt, QThread, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QFormLayout,
    QGroupBox,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QSizePolicy,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

import eye_gaze
import main as facepilot
from eye_tracking import EyeSettingsStore, EyeTrackingController, EyeTrackingPage
from accessibility_settings import AccessibilitySettingsPage
from gesture_detector import GestureDetector
from permissions import (
    accessibility_permission_granted,
    camera_permission_status,
    request_camera_permission,
)
from design_system import SHADOW, build_stylesheet, resolve_colors
from gesture_config import (
    ACTION_LABELS,
    DEFAULT_GESTURE_CONFIGURATION,
    normalize_gesture_configuration,
)
from gesture_settings import GestureConfigurationStore, GestureSettingsPage
from virtual_keyboard import VirtualKeyboard


MODEL_PATH = str(Path(__file__).resolve().with_name("face_landmarker.task"))


class CameraWorker(QThread):
    """Owns the camera and MediaPipe detector; publishes frames to the GUI."""

    frame_ready = Signal(object)
    status_changed = Signal(str)
    metrics_changed = Signal(str, str, str)
    error_raised = Signal(str)
    keyboard_visibility_requested = Signal()
    keyboard_selection_requested = Signal(str)
    keyboard_activation_requested = Signal(str, object)
    keyboard_hold_update_requested = Signal(str, bool, float, float)
    keyboard_backspace_stop_requested = Signal()
    gesture_feedback = Signal(object)
    eye_observation = Signal(object)   # optional eye tracking: features only, never images

    def __init__(
        self, keyboard, camera_factory=None, landmarker_factory=None,
        input_allowed=True, gesture_configuration=None,
    ):
        super().__init__()
        self.keyboard = keyboard
        self.camera_factory = camera_factory or facepilot.open_camera
        self.landmarker_factory = landmarker_factory or self._create_landmarker
        self.input_allowed = input_allowed
        self.cursor_speed_percent = 100
        self.gesture_configuration = normalize_gesture_configuration(
            gesture_configuration or DEFAULT_GESTURE_CONFIGURATION
        )
        self.test_configuration = False
        self.eye_enabled = False
        self._keyboard_navigation_ready = False
        self._keyboard_repeat_direction = None
        self._keyboard_repeat_started = 0.0
        self._keyboard_repeat_next = 0.0

    @staticmethod
    def _create_landmarker():
        options = vision.FaceLandmarkerOptions(
            base_options=python.BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
            output_face_blendshapes=True,
            output_facial_transformation_matrixes=True,
        )
        return vision.FaceLandmarker.create_from_options(options)

    def run(self):
        camera = None
        detector = None
        final_status = "Camera stopped"
        try:
            camera = self.camera_factory()
            if not camera.isOpened():
                raise RuntimeError("Could not open the camera.")
            if hasattr(cv2, "CAP_PROP_READ_TIMEOUT_MSEC"):
                try:
                    camera.set(cv2.CAP_PROP_READ_TIMEOUT_MSEC, 1000)
                except cv2.error:
                    pass
            detector = self.landmarker_factory()
            self.status_changed.emit(
                "Camera running"
                if self.input_allowed
                else "Tracking only — Accessibility access is needed for system input"
            )
            self._process_camera(camera, detector)
        except pyautogui.FailSafeException:
            final_status = "Stopped by mouse failsafe"
        except (cv2.error, ImportError, OSError, RuntimeError, ValueError) as error:
            self.error_raised.emit(str(error))
            final_status = f"Error: {error}"
        finally:
            self.keyboard_backspace_stop_requested.emit()
            try:
                if camera is not None:
                    camera.release()
            finally:
                if detector is not None:
                    detector.close()
            self.status_changed.emit(final_status)

    def _process_camera(self, camera, detector):
        active_configuration = copy.deepcopy(self.gesture_configuration)
        gesture_detector = GestureDetector(active_configuration)
        start_time = time.monotonic()
        last_cursor_update = start_time
        current_direction = "CENTER"
        direction_start = None
        current_speed = move_x = move_y = fps = 0.0
        left_eye = right_eye = 0.0
        eye_state = "OPEN"

        while not self.isInterruptionRequested():
            if self.gesture_configuration != active_configuration:
                active_configuration = copy.deepcopy(
                    self.gesture_configuration
                )
                gesture_detector.set_configuration(active_configuration)
            success, frame = camera.read()
            if not success:
                raise RuntimeError("Could not read a camera frame.")

            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            timestamp = int((time.monotonic() - start_time) * 1000)
            result = detector.detect_for_video(
                mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame),
                timestamp,
            )

            keyboard_face_mode = (
                self.keyboard.visible
                and not self.keyboard.minimized
                and self.keyboard.mode == "face"
            )
            keyboard_mode = (
                self.keyboard.visible
                and not self.keyboard.minimized
                and self.keyboard.mode == "keyboard"
            )
            face_mode = (
                keyboard_face_mode
                or not self.keyboard.visible
                or self.keyboard.minimized
            )
            direction = "NO FACE"
            events = []
            face_direction = "CENTER"
            blendshapes = {}
            face_landmarks = None

            if result.face_landmarks:
                face_landmarks = result.face_landmarks[0]
                if result.face_blendshapes:
                    blendshapes = {
                        category.category_name: category.score
                        for category in result.face_blendshapes[0]
                    }
                if face_mode or keyboard_mode:
                    face_direction, events = gesture_detector.update(blendshapes)
                    direction = face_direction if face_mode else "CENTER"
                else:
                    gesture_detector.reset()
                    face_direction = "CENTER"
                    direction = "CENTER"

                if keyboard_mode and not self.test_configuration:
                    self._navigate_keyboard(
                        face_direction, timestamp, gesture_detector
                    )
                else:
                    self._keyboard_navigation_ready = False
                    self._keyboard_repeat_direction = None
                eye_state = gesture_detector.eye_state
                left_eye = blendshapes.get("eyeBlinkLeft", 0.0)
                right_eye = blendshapes.get("eyeBlinkRight", 0.0)
            else:
                gesture_detector.reset()
                self._keyboard_navigation_ready = False
                self._keyboard_repeat_direction = None
                left_eye = right_eye = 0.0
                eye_state = "OPEN"

            if self.eye_enabled:
                matrix = None
                matrices = getattr(result, "facial_transformation_matrixes", None)
                if face_landmarks is not None and matrices:
                    matrix = matrices[0]
                observation = eye_gaze.extract(
                    face_landmarks, matrix,
                    (blendshapes.get("eyeBlinkLeft", 0.0), blendshapes.get("eyeBlinkRight", 0.0)),
                )
                self.eye_observation.emit({
                    "obs": observation,
                    "t": time.monotonic(),
                    "head_moving": face_mode and direction not in ("CENTER", "NO FACE"),
                })

            test_actions = []
            if face_direction != "CENTER":
                movement_action = {
                    "LEFT": "move_left",
                    "RIGHT": "move_right",
                    "UP": "move_up",
                    "DOWN": "move_down",
                }.get(face_direction)
                if movement_action is not None:
                    test_actions.append(ACTION_LABELS[movement_action])
            test_actions.extend(
                ACTION_LABELS[action]
                for event, action in (
                    ("LEFT CLICK", "left_click"),
                    ("RIGHT CLICK", "right_click"),
                    ("DOUBLE CLICK", "double_click"),
                    ("SMILE", "keyboard_toggle"),
                )
                if event in events
            )
            self.gesture_feedback.emit(
                {
                    "face_detected": face_landmarks is not None,
                    "active_gestures": gesture_detector.active_gestures,
                    "scores": gesture_detector.gesture_scores,
                    "test_mode": self.test_configuration,
                    "test_actions": test_actions,
                }
            )

            if self.test_configuration:
                self._keyboard_navigation_ready = False
                self._keyboard_repeat_direction = None
            else:
                self._handle_events(
                    events, eye_state, keyboard_mode, keyboard_face_mode, ""
                )

            now = time.monotonic()
            frame_dt = now - last_cursor_update
            movement_dt = min(frame_dt, 0.05)
            last_cursor_update = now
            if self.test_configuration:
                current_direction = "CENTER"
                direction_start = None
                current_speed = move_x = move_y = 0.0
                target_speed = 0.0
            elif face_mode:
                if direction not in ("CENTER", "NO FACE"):
                    if direction != current_direction:
                        current_direction = direction
                        direction_start = now
                    held_time = now - direction_start
                    target_speed = min(
                        (
                            facepilot.MIN_SPEED
                            + facepilot.ACCELERATION * held_time
                        ) * self.cursor_speed_percent / 100,
                        facepilot.MAX_SPEED * self.cursor_speed_percent / 100,
                    )
                else:
                    current_direction = "CENTER"
                    direction_start = None
                    target_speed = 0.0
            else:
                current_direction = "CENTER"
                direction_start = None
                current_speed = move_x = move_y = 0.0
                target_speed = 0.0

            alpha = 1 - math.exp(-movement_dt / facepilot.SMOOTHING_TIME)
            current_speed += (target_speed - current_speed) * alpha
            dx = dy = 0.0
            if current_direction == "LEFT":
                dx = -current_speed * movement_dt * facepilot.LEFT_MOVEMENT_MULTIPLIER
            elif current_direction == "RIGHT":
                dx = current_speed * movement_dt
            elif current_direction == "UP":
                dy = -current_speed * movement_dt
            elif current_direction == "DOWN":
                dy = current_speed * movement_dt
            move_x += dx
            move_y += dy
            pixel_x, pixel_y = int(move_x), int(move_y)
            move_x -= pixel_x
            move_y -= pixel_y
            if (
                self.input_allowed
                and face_mode
                and not self.test_configuration
                and (pixel_x or pixel_y)
            ):
                pyautogui.moveRel(pixel_x, pixel_y, duration=0)

            instant_fps = 1 / max(frame_dt, 0.001)
            if fps == 0:
                fps = instant_fps
            else:
                fps_alpha = 1 - math.exp(-frame_dt / facepilot.FPS_SMOOTHING_TIME)
                fps += (instant_fps - fps) * fps_alpha
            if face_mode:
                display_direction = direction
            elif keyboard_mode and self._keyboard_repeat_direction:
                display_direction = "GESTURES: HOLD TO REPEAT"
            elif keyboard_mode and not self._keyboard_navigation_ready:
                display_direction = "GESTURES: RETURN TO NEUTRAL"
            else:
                display_direction = self.keyboard.mode.upper()
            if face_landmarks is not None:
                facepilot.draw_face_mesh_demo(frame, face_landmarks)
            if not self.test_configuration:
                keyboard_eye_state = eye_state
                if eye_state in ("LEFT_WINK", "RIGHT_WINK"):
                    wink_gesture = (
                        "left_wink"
                        if eye_state == "LEFT_WINK"
                        else "right_wink"
                    )
                    wink_action = gesture_detector.action_by_gesture.get(
                        wink_gesture
                    )
                    if (
                        not gesture_detector.wink_triggered
                        or wink_action not in ("left_click", "right_click")
                    ):
                        keyboard_eye_state = "OPEN"
                self.keyboard_hold_update_requested.emit(
                    keyboard_eye_state,
                    bool(result.face_landmarks),
                    left_eye,
                    right_eye,
                )
            self.metrics_changed.emit(
                display_direction, eye_state, f"{fps:.1f} FPS"
            )
            self.frame_ready.emit(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

    def set_gesture_configuration(self, configuration, test_mode=False):
        self.gesture_configuration = normalize_gesture_configuration(
            configuration
        )
        self.test_configuration = bool(test_mode)

    def _navigate_keyboard(self, direction, timestamp, detector):
        if (
            detector.eye_state != "OPEN"
            or self.keyboard.is_wink_backspace_held
        ):
            self._keyboard_navigation_ready = False
            self._keyboard_repeat_direction = None
        elif (
            direction == "CENTER"
            and detector.last_direction == "CENTER"
            and detector.direction_frames >= detector.debounce_frames
        ):
            self._keyboard_navigation_ready = True
            self._keyboard_repeat_direction = None
        elif detector.last_direction != direction:
            self._keyboard_repeat_direction = None
        elif direction != "CENTER":
            navigation_time = timestamp / 1000
            if self._keyboard_navigation_ready:
                self.keyboard_selection_requested.emit(direction.lower())
                self._keyboard_navigation_ready = False
                self._keyboard_repeat_direction = direction
                self._keyboard_repeat_started = navigation_time
                self._keyboard_repeat_next = navigation_time + facepilot.KEY_REPEAT_DELAY
            elif (
                direction == self._keyboard_repeat_direction
                and navigation_time >= self._keyboard_repeat_next
            ):
                self.keyboard_selection_requested.emit(direction.lower())
                held_time = navigation_time - self._keyboard_repeat_started
                interval = max(
                    facepilot.KEY_REPEAT_MIN_INTERVAL,
                    facepilot.KEY_REPEAT_INTERVAL
                    - facepilot.KEY_REPEAT_ACCELERATION
                    * (held_time - facepilot.KEY_REPEAT_DELAY),
                )
                self._keyboard_repeat_next = navigation_time + interval
            elif direction != self._keyboard_repeat_direction:
                self._keyboard_repeat_direction = None

    def _handle_events(
        self, events, eye_state, keyboard_mode, keyboard_face_mode, last_event
    ):
        for event in events:
            if event == "SMILE":
                self.keyboard_visibility_requested.emit()
                last_event = "Keyboard visibility toggled"
                self._keyboard_navigation_ready = False
                self._keyboard_repeat_direction = None
                break
            if keyboard_mode:
                if event in ("LEFT CLICK", "RIGHT CLICK", "DOUBLE CLICK"):
                    hold_source = (
                        eye_state
                        if event != "DOUBLE CLICK"
                        and eye_state in ("LEFT_WINK", "RIGHT_WINK")
                        else None
                    )
                    self.keyboard_activation_requested.emit(
                        "selected", hold_source
                    )
                    last_event = "Keyboard key activated"
            elif event == "LEFT CLICK":
                if keyboard_face_mode and self.keyboard.pointer_over_window:
                    self.keyboard_activation_requested.emit(
                        "hovered",
                        eye_state if eye_state == "LEFT_WINK" else None,
                    )
                elif not self.input_allowed:
                    last_event = "Accessibility permission required for clicking"
                else:
                    pyautogui.click(button="left")
                    last_event = event
            elif event == "RIGHT CLICK":
                if keyboard_face_mode and self.keyboard.pointer_over_window:
                    continue
                if not self.input_allowed:
                    last_event = "Accessibility permission required for clicking"
                elif not keyboard_face_mode:
                    pyautogui.click(button="right")
                    last_event = event
            elif event == "DOUBLE CLICK":
                if keyboard_face_mode and self.keyboard.pointer_over_window:
                    self.keyboard_activation_requested.emit("hovered", None)
                elif not self.input_allowed:
                    last_event = "Accessibility permission required for clicking"
                else:
                    facepilot.execute_double_click()
                    last_event = event
        return last_event


class KeyboardOverlay(QWidget):
    """Frameless top-level Qt window that never takes focus from other apps."""

    def __init__(self, keyboard):
        super().__init__(
            None,
            Qt.WindowType.Tool
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.WindowDoesNotAcceptFocus,
        )
        self.keyboard = keyboard
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WidgetAttribute.WA_X11DoNotAcceptFocus, True)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setWindowOpacity(keyboard.WINDOW_OPACITY)
        self.setFixedSize(keyboard.width, keyboard.full_height)
        self._update_keyboard_geometry()

    def set_frame(self, frame):
        height, width = frame.shape[:2]
        if self.size().width() != width or self.size().height() != height:
            self.setFixedSize(width, height)
        if self.isVisible():
            self._position_overlay()
        self._update_keyboard_geometry()
        self.update()

    @staticmethod
    def _keyboard_color(color):
        return QColor(color[2], color[1], color[0])

    def paintEvent(self, event):
        keyboard = self.keyboard
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)

        background = self._keyboard_color(keyboard.BACKGROUND)
        border = self._keyboard_color(keyboard.KEY_BORDER)
        panel = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        painter.setBrush(background)
        painter.setPen(QPen(border, 1))
        painter.drawRoundedRect(panel, 15, 15)

        if not keyboard.minimized:
            self._draw_keyboard_header(painter)

        for left, top, right, bottom, key in keyboard._hit_regions:
            self._draw_keyboard_key(
                painter,
                QRectF(left, top, right - left, bottom - top),
                key,
            )
        painter.end()

    def _draw_keyboard_header(self, painter):
        keyboard = self.keyboard
        accent = self._keyboard_color(keyboard.ACCENT_COLOR)
        muted = self._keyboard_color(keyboard.MUTED_COLOR)
        control = self._keyboard_color(keyboard.KEY_COLOR)

        brand = QRectF(13, 11, 27, 27)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(accent)
        painter.drawRoundedRect(brand, 8, 8)
        self._draw_keyboard_text(
            painter,
            brand,
            "FP",
            self._keyboard_color(keyboard.BACKGROUND),
            12,
            QFont.Weight.Bold,
        )

        self._draw_keyboard_text(
            painter,
            QRectF(49, 8, 180, 22),
            "FacePilot",
            self._keyboard_color(keyboard.TEXT_COLOR),
            14,
            QFont.Weight.DemiBold,
        )
        self._draw_keyboard_text(
            painter,
            QRectF(49, 28, 330, 17),
            "Wink to select  ·  Hold Backspace to repeat",
            muted,
            9,
            QFont.Weight.Medium,
        )

        if self.width() >= 460:
            statuses = (
                ("CAPS", keyboard.caps_lock),
                ("SHIFT", keyboard.shift_active),
                ("CTRL", keyboard.ctrl_active),
            )
            right = self.width() - 13
            font = QFont(self.font())
            font.setPixelSize(8)
            font.setWeight(QFont.Weight.DemiBold)
            metrics = QFontMetrics(font)
            for label, active in statuses:
                pill_width = metrics.horizontalAdvance(label) + 18
                pill = QRectF(right - pill_width, 13, pill_width, 20)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(
                    self._keyboard_color(keyboard.ACTIVE_COLOR)
                    if active
                    else control
                )
                painter.drawRoundedRect(pill, 8, 8)
                self._draw_keyboard_text(
                    painter,
                    pill,
                    label,
                    self._keyboard_color(
                        keyboard.ACTIVE_TEXT_COLOR
                        if active
                        else keyboard.MUTED_COLOR
                    ),
                    8,
                    QFont.Weight.DemiBold,
                )
                right -= pill_width + 5

        painter.setPen(QPen(self._keyboard_color(keyboard.KEY_BORDER), 1))
        painter.drawLine(13, 48, self.width() - 13, 48)

    def _draw_keyboard_key(self, painter, rect, key):
        keyboard = self.keyboard
        is_hovered = key is keyboard.hovered_key
        is_selected = key is keyboard.selected_key
        is_activated = (
            key is keyboard._last_activated
            and time.monotonic() - keyboard._last_activated_at < 0.3
        )
        modifier_active = (
            key.action == "shift" and keyboard.shift_active
        ) or (
            key.action == "ctrl" and keyboard.ctrl_active
        ) or (
            key.action == "caps_lock" and keyboard.caps_lock
        )
        mode_active = key.action == "mode" and key.value == keyboard.mode
        is_active = is_activated or modifier_active or mode_active

        fill = keyboard.KEY_COLOR
        label = keyboard.TEXT_COLOR
        outline = keyboard.KEY_BORDER
        if is_hovered:
            fill = keyboard.HOVER_COLOR
            label = keyboard.HOVER_TEXT_COLOR
            outline = keyboard.ACCENT_COLOR
        if is_selected:
            fill = keyboard.SELECTED_COLOR
            label = keyboard.SELECTED_TEXT_COLOR
            outline = keyboard.ACCENT_COLOR
        if is_active:
            fill = keyboard.ACTIVE_COLOR
            label = keyboard.ACTIVE_TEXT_COLOR
            outline = keyboard.ACTIVE_COLOR

        shadow = QRectF(rect).adjusted(0, 1, 0, 2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(0, 0, 0, 45))
        painter.drawRoundedRect(shadow, 6, 6)
        painter.setPen(QPen(self._keyboard_color(outline), 1))
        painter.setBrush(self._keyboard_color(fill))
        painter.drawRoundedRect(rect.adjusted(0.5, 0, -0.5, -1), 6, 6)

        if key.action == "character":
            label_text = keyboard._character_to_type(key)
            self._draw_keyboard_text(
                painter,
                rect.adjusted(2, 1, -2, -1),
                label_text,
                self._keyboard_color(label),
                min(
                    rect.height() * 0.67,
                    14 * keyboard._accessibility_font_scale,
                ),
                QFont.Weight.Medium,
            )
            shifted_label = keyboard._character_to_type(
                key, not keyboard._character_shifted(key)
            )
            if shifted_label != label_text:
                self._draw_keyboard_text(
                    painter,
                    rect.adjusted(1, 2, -5, -1),
                    shifted_label,
                    self._keyboard_color(keyboard.MUTED_COLOR),
                    min(9, 8 * keyboard._accessibility_font_scale),
                    QFont.Weight.Normal,
                    Qt.AlignmentFlag.AlignRight
                    | Qt.AlignmentFlag.AlignTop,
                )
            return

        label_text = (
            ("EL" if keyboard._render_language == "el" else "EN")
            if key.action == "language"
            and keyboard._render_language in ("en", "el")
            else key.label
        )
        self._draw_keyboard_text(
            painter,
            rect.adjusted(4, 1, -4, -1),
            label_text,
            self._keyboard_color(label),
            min(rect.height() * 0.62, 12 * keyboard._accessibility_font_scale),
            QFont.Weight.DemiBold,
        )

    def _draw_keyboard_text(
        self,
        painter,
        rect,
        text,
        color,
        pixel_size,
        weight,
        alignment=Qt.AlignmentFlag.AlignCenter,
    ):
        font = QFont(self.font())
        font.setPixelSize(max(7, round(pixel_size)))
        font.setWeight(weight)
        while (
            font.pixelSize() > 7
            and QFontMetrics(font).horizontalAdvance(text) > rect.width()
        ):
            font.setPixelSize(font.pixelSize() - 1)
        painter.setFont(font)
        painter.setPen(color)
        painter.drawText(rect, alignment, text)

    def show_keyboard(self, visible):
        if visible:
            self._position_overlay()
            native_window = (
                self._macos_native_window()
                if QApplication.platformName() == "cocoa"
                else None
            )
            self.show()
            if native_window is not None:
                native_window.orderFrontRegardless()
            else:
                self.raise_()
        else:
            self.hide()
        self._update_keyboard_geometry()

    def _macos_native_window(self):
        import objc

        from AppKit import (
            NSFloatingWindowLevel,
            NSWindowCollectionBehaviorCanJoinAllSpaces,
            NSWindowCollectionBehaviorFullScreenAuxiliary,
        )

        native_view = objc.objc_object(c_void_p=int(self.winId()))
        native_window = native_view.window()
        if native_window is None:
            raise RuntimeError("Could not access the macOS keyboard overlay window.")
        native_window.setLevel_(NSFloatingWindowLevel)
        native_window.setCollectionBehavior_(
            NSWindowCollectionBehaviorCanJoinAllSpaces
            | NSWindowCollectionBehaviorFullScreenAuxiliary
        )
        native_window.setHidesOnDeactivate_(False)
        return native_window

    def _position_overlay(self):
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        available = screen.availableGeometry()
        self.move(
            available.x() + max(0, (available.width() - self.width()) // 2),
            available.bottom() - self.height(),
        )

    def _update_keyboard_geometry(self):
        self.keyboard.update_qt_overlay_geometry(
            self.x(), self.y(), max(self.width(), 1), max(self.height(), 1)
        )

    def moveEvent(self, event):
        self._update_keyboard_geometry()
        super().moveEvent(event)

    def mouseMoveEvent(self, event):
        self._send_mouse_event(cv2.EVENT_MOUSEMOVE, event)
        super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._send_mouse_event(cv2.EVENT_LBUTTONDOWN, event)
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._send_mouse_event(cv2.EVENT_LBUTTONUP, event)
        super().mouseReleaseEvent(event)

    def _send_mouse_event(self, event_code, event):
        point = event.position().toPoint()
        self.keyboard._on_keyboard_mouse(
            event_code, point.x(), point.y(), 0, None
        )
        self.keyboard.show()


class FacePilotWindow(QMainWindow):
    """Responsive control window and camera preview."""

    show_keyboard_requested = Signal(bool)
    keyboard_frame_requested = Signal(object)
    camera_access_result = Signal(bool)

    def __init__(self, accessibility_store=None, gesture_store=None):
        super().__init__()
        self.setWindowTitle("FacePilot")
        self.resize(960, 680)
        self.setMinimumSize(760, 600)
        self._system_font = QApplication.instance().font()
        self.camera_access_result.connect(
            self.camera_access_resolved,
            Qt.ConnectionType.QueuedConnection,
        )
        self.keyboard = VirtualKeyboard()
        self.overlay = KeyboardOverlay(self.keyboard)
        self.keyboard.attach_qt_overlay(
            self.show_keyboard_requested.emit,
            self.keyboard_frame_requested.emit,
        )
        self.show_keyboard_requested.connect(
            self.update_keyboard_visibility,
            Qt.ConnectionType.QueuedConnection,
        )
        self.keyboard_frame_requested.connect(
            self.overlay.set_frame, Qt.ConnectionType.QueuedConnection
        )
        self.keyboard.open()
        self.keyboard_render_timer = QTimer(self)
        self.keyboard_render_timer.setInterval(33)
        self.keyboard_render_timer.timeout.connect(self.keyboard.show)
        self.keyboard_render_timer.start()

        tabs = QTabWidget(self)
        tabs.setObjectName("mainNavigation")
        tabs.setDocumentMode(True)
        self.gesture_store = gesture_store or GestureConfigurationStore()
        dashboard = QWidget()
        dashboard.setObjectName("dashboardPage")
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(26, 20, 26, 22)
        layout.setSpacing(14)
        self._dashboard_layout = layout
        header = QHBoxLayout()
        header.setSpacing(12)
        brand_mark = QLabel("FP")
        brand_mark.setObjectName("brandMark")
        brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_mark.setFixedSize(46, 46)
        title = QLabel("FacePilot")
        title.setObjectName("title")
        subtitle = QLabel("Hands-free control, made simple")
        subtitle.setObjectName("subtitle")
        brand_text = QVBoxLayout()
        brand_text.setSpacing(1)
        brand_text.addWidget(title)
        brand_text.addWidget(subtitle)
        brand_text_widget = QWidget()
        brand_text_widget.setLayout(brand_text)
        self.start_button = QPushButton("Start camera")
        self.start_button.setObjectName("primaryAction")
        self.start_button.clicked.connect(self.toggle_camera)
        self.keyboard_button = QPushButton("Show keyboard")
        self.keyboard_button.setObjectName("secondaryAction")
        self.keyboard_button.clicked.connect(self.keyboard.toggle_visibility)
        self.mode_selector = QComboBox()
        self.mode_selector.setObjectName("modeSelector")
        self.mode_selector.setAccessibleName("Interaction mode")
        self.mode_selector.setMinimumWidth(220)
        self.mode_selector.addItem("FacePilot", "face")
        self.mode_selector.addItem("Mouse", "mouse")
        self.mode_selector.addItem("Keyboard navigation", "keyboard")
        self.mode_selector.currentIndexChanged.connect(
            self.change_interaction_mode
        )
        header.addWidget(brand_mark)
        header.addWidget(brand_text_widget)
        header.addStretch(1)
        header.addWidget(self.keyboard_button)
        header.addWidget(self.start_button)
        layout.addLayout(header)

        mode_row = QHBoxLayout()
        mode_label = QLabel("Interaction mode")
        mode_label.setObjectName("fieldLabel")
        mode_row.addWidget(mode_label)
        mode_row.addWidget(self.mode_selector)
        mode_row.addStretch(1)
        layout.addLayout(mode_row)

        permissions = QFrame()
        permissions.setObjectName("permissions")
        permission_layout = QVBoxLayout(permissions)
        permission_layout.setContentsMargins(14, 12, 14, 12)
        permission_layout.setSpacing(10)
        permission_status_row = QHBoxLayout()
        permission_status_row.setSpacing(10)
        self.camera_permission_label = QLabel("Camera: checking")
        self.accessibility_permission_label = QLabel("Accessibility: checking")
        self.camera_permission_label.setObjectName("permissionLabel")
        self.accessibility_permission_label.setObjectName("permissionLabel")
        self.camera_permission_label.setWordWrap(True)
        self.accessibility_permission_label.setWordWrap(True)
        self.accessibility_button = QPushButton("Request access")
        self.accessibility_button.clicked.connect(
            self.request_accessibility_permission
        )
        self.open_privacy_settings_button = QPushButton("Privacy settings")
        self.open_privacy_settings_button.clicked.connect(
            self.open_privacy_settings
        )
        self.refresh_permissions_button = QPushButton("Recheck")
        self.refresh_permissions_button.clicked.connect(self.refresh_permissions)
        permission_status_row.addWidget(self.camera_permission_label, 1)
        permission_status_row.addWidget(self.accessibility_permission_label, 2)
        permission_action_row = QHBoxLayout()
        permission_action_row.addStretch(1)
        permission_action_row.addWidget(self.accessibility_button)
        permission_action_row.addWidget(self.open_privacy_settings_button)
        permission_action_row.addWidget(self.refresh_permissions_button)
        permission_layout.addLayout(permission_status_row)
        permission_layout.addLayout(permission_action_row)
        layout.addWidget(permissions)

        preview_frame = QFrame()
        preview_frame.setObjectName("previewFrame")
        preview_layout = QVBoxLayout(preview_frame)
        preview_layout.setContentsMargins(16, 14, 16, 16)
        preview_layout.setSpacing(10)
        preview_header = QHBoxLayout()
        preview_title = QLabel("Camera preview")
        preview_title.setObjectName("sectionTitle")
        self.camera_state_label = QLabel("STANDBY")
        self.camera_state_label.setObjectName("statusBadge")
        self.camera_state_label.setProperty("state", "idle")
        preview_header.addWidget(preview_title)
        preview_header.addStretch(1)
        preview_header.addWidget(self.camera_state_label)
        preview_layout.addLayout(preview_header)
        self.preview = QLabel(
            "Your camera preview will appear here\n"
            "Start the camera to begin hands-free control"
        )
        self.preview.setObjectName("cameraPreview")
        self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview.setWordWrap(True)
        self.preview.setMinimumSize(480, 120)
        self.preview.setSizePolicy(
            QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
        )
        preview_layout.addWidget(self.preview)
        layout.addWidget(preview_frame, 1)

        metrics_frame = QFrame()
        metrics_frame.setObjectName("metricsFrame")
        footer = QHBoxLayout(metrics_frame)
        footer.setContentsMargins(14, 10, 14, 10)
        footer.setSpacing(10)
        self.status_label = QLabel("Ready")
        self.status_label.setObjectName("statusText")
        self.direction_label = QLabel("Direction: —")
        self.gesture_label = QLabel("Eyes: —")
        self.fps_label = QLabel("— FPS")
        for item in (self.direction_label, self.gesture_label, self.fps_label):
            item.setObjectName("metric")
        footer.addWidget(self.status_label)
        footer.addStretch(1)
        for item in (
            self.direction_label,
            self.gesture_label,
            self.fps_label,
        ):
            footer.addWidget(item)
        layout.addWidget(metrics_frame)

        settings = QWidget()
        settings.setObjectName("settingsPage")
        settings_layout = QVBoxLayout(settings)
        settings_layout.setContentsMargins(26, 24, 26, 24)
        settings_layout.setSpacing(16)
        settings_title = QLabel("Control settings")
        settings_title.setObjectName("pageTitle")
        settings_description = QLabel(
            "Fine-tune pointer movement and gesture response."
        )
        settings_description.setObjectName("pageDescription")
        settings_description.setWordWrap(True)
        settings_layout.addWidget(settings_title)
        settings_layout.addWidget(settings_description)

        pointer_group = QGroupBox("Pointer movement")
        pointer_layout = QFormLayout(pointer_group)
        self.cursor_speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.cursor_speed_slider.setRange(50, 200)
        self.cursor_speed_slider.setValue(100)
        self.cursor_speed_value = QLabel("100%")
        self.cursor_speed_slider.valueChanged.connect(
            lambda value: self.cursor_speed_value.setText(f"{value}%")
        )
        self.cursor_speed_slider.valueChanged.connect(
            lambda _value: self.update_worker_settings()
        )
        cursor_speed_row = QHBoxLayout()
        cursor_speed_row.addWidget(self.cursor_speed_slider)
        cursor_speed_row.addWidget(self.cursor_speed_value)
        cursor_speed_widget = QWidget()
        cursor_speed_widget.setLayout(cursor_speed_row)
        pointer_layout.addRow("Cursor speed", cursor_speed_widget)

        settings_layout.addWidget(pointer_group)
        settings_layout.addStretch(1)

        tabs.addTab(dashboard, "Dashboard")
        tabs.addTab(settings, "Settings")
        self.gesture_settings_page = GestureSettingsPage(
            store=self.gesture_store
        )
        self.gesture_settings_page.configuration_saved.connect(
            self.apply_gesture_configuration
        )
        self.gesture_settings_page.test_configuration_requested.connect(
            self.set_gesture_test_mode
        )
        tabs.addTab(self.gesture_settings_page, "Gestures")
        self.accessibility_settings = AccessibilitySettingsPage(
            store=accessibility_store
        )
        self.accessibility_settings.preferences_changed.connect(
            self.apply_accessibility_preferences
        )
        tabs.addTab(self.accessibility_settings, "Accessibility")
        self.eye = EyeTrackingController(
            EyeSettingsStore(getattr(self.gesture_store, "settings", None)),
            input_allowed=lambda: self._accessibility_permission_granted,
        )
        self.eye_page = EyeTrackingPage(
            self.eye,
            camera_running=lambda: getattr(self, "worker", None) is not None and self.worker.isRunning(),
        )
        self.eye.status_changed.connect(self._eye_settings_changed)
        tabs.addTab(self.eye_page, "Eye tracking")
        self.setCentralWidget(tabs)
        cards = (
            permissions,
            metrics_frame,
            pointer_group,
            *self.gesture_settings_page.findChildren(QGroupBox),
            *self.accessibility_settings.findChildren(QGroupBox),
        )
        for card in cards:
            shadow = QGraphicsDropShadowEffect(card)
            shadow.setBlurRadius(SHADOW["blur"])
            shadow.setOffset(0, SHADOW["offset_y"])
            card.setGraphicsEffect(shadow)
        self.worker = None
        self._camera_permission_granted = False
        self._accessibility_permission_granted = False
        self.apply_accessibility_preferences(
            self.accessibility_settings.current_preferences
        )
        if platform.system() == "Darwin":
            self.refresh_permissions()
        else:
            self.camera_permission_label.setText(
                "Camera: managed by the camera backend"
            )
            self.accessibility_permission_label.setText(
                "Accessibility: not required on this platform"
            )
            self._camera_permission_granted = True
            self._accessibility_permission_granted = True
            self.accessibility_button.hide()
            self.open_privacy_settings_button.hide()

    def _eye_settings_changed(self, _state, _message):
        if getattr(self, "worker", None) is not None:
            self.worker.eye_enabled = self.eye.settings.enabled

    def apply_accessibility_preferences(self, preferences):
        app = QApplication.instance()
        font = QFont(self._system_font)
        if preferences["font_family"]:
            font.setFamily(preferences["font_family"])
        font.setPixelSize(preferences["font_size"])
        font.setLetterSpacing(
            QFont.SpacingType.AbsoluteSpacing,
            preferences["letter_spacing"],
        )
        font.setWordSpacing(preferences["word_spacing"])
        app.setFont(font)

        compact_dashboard = (
            preferences["font_size"] >= 16
            or preferences["density"] == "spacious"
        )
        horizontal_margin = 20 if compact_dashboard else 26
        self._dashboard_layout.setContentsMargins(
            horizontal_margin,
            14 if compact_dashboard else 20,
            horizontal_margin,
            16 if compact_dashboard else 22,
        )
        self._dashboard_layout.setSpacing(10 if compact_dashboard else 14)
        self.preview.setMinimumHeight(
            max(80, 180 - (preferences["font_size"] - 13) * 20)
        )

        colors = resolve_colors(preferences)
        self.setStyleSheet(build_stylesheet(colors, preferences))
        shadow_alpha = 0 if preferences["high_contrast"] else SHADOW["alpha"]
        shadow_color = QColor(20, 32, 52, shadow_alpha)
        if QColor(colors["background"]).lightness() < 128:
            shadow_color = QColor(
                0, 0, 0, 0 if preferences["high_contrast"] else 40
            )
        cards_with_shadows = (
            *self.findChildren(QFrame),
            *self.findChildren(QGroupBox),
        )
        for card in cards_with_shadows:
            shadow = card.graphicsEffect()
            if isinstance(shadow, QGraphicsDropShadowEffect):
                shadow.setColor(shadow_color)
        self.keyboard.set_accessibility_preferences(preferences, colors)
        if preferences["focus_mode"]:
            self.direction_label.hide()
            self.gesture_label.hide()
            self.fps_label.hide()
        else:
            self.direction_label.show()
            self.gesture_label.show()
            self.fps_label.show()
        if self.keyboard.visible:
            self.keyboard.show()

    @staticmethod
    def _resolve_accessibility_colors(preferences):
        return resolve_colors(preferences)

    def toggle_camera(self):
        if self.worker is not None and self.worker.isRunning():
            self.stop_camera()
        else:
            self.start_camera()

    def start_camera(self):
        if self.worker is not None and self.worker.isRunning():
            return
        if not self._camera_permission_granted:
            self.update_camera_status("Requesting camera permission…")
            try:
                request_camera_permission(self._camera_permission_completed)
            except (ImportError, RuntimeError, AttributeError) as error:
                self.show_error(f"Camera permission check failed: {error}")
            return

        self.keyboard.input_allowed = self._accessibility_permission_granted
        self.worker = CameraWorker(
            self.keyboard,
            input_allowed=self._accessibility_permission_granted,
            gesture_configuration=self.gesture_store.current_configuration,
        )
        self.worker.cursor_speed_percent = self.cursor_speed_slider.value()
        self.worker.frame_ready.connect(self.update_preview)
        self.worker.status_changed.connect(self.update_camera_status)
        self.worker.metrics_changed.connect(self.update_metrics)
        self.worker.gesture_feedback.connect(
            self.gesture_settings_page.update_feedback,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.error_raised.connect(self.show_error)
        self.worker.finished.connect(self.camera_finished)
        self.worker.keyboard_visibility_requested.connect(
            self.toggle_keyboard_from_gesture,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.keyboard_selection_requested.connect(
            self.move_keyboard_selection,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.keyboard_activation_requested.connect(
            self.activate_keyboard_action,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.keyboard_hold_update_requested.connect(
            self.update_keyboard_backspace_hold,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.keyboard_backspace_stop_requested.connect(
            self.stop_keyboard_backspace,
            Qt.ConnectionType.QueuedConnection,
        )
        self.worker.eye_enabled = self.eye.settings.enabled
        self.worker.eye_observation.connect(
            self.eye.on_observation, Qt.ConnectionType.QueuedConnection
        )
        self.worker.start()
        self.eye_page.show_state("ready" if self.eye.settings.enabled else "off", "")
        self.start_button.setText("Stop camera")
        self.update_camera_status(
            "Starting camera…"
            if self._accessibility_permission_granted
            else "Tracking only — grant Accessibility access to control the Mac"
        )

    def stop_camera(self):
        if self.worker is not None and self.worker.isRunning():
            self.worker.requestInterruption()
            self.update_camera_status("Stopping camera…")
            self.start_button.setEnabled(False)

    def camera_finished(self):
        self.start_button.setText("Start camera")
        self.start_button.setEnabled(True)
        self.gesture_settings_page.set_camera_running(False)
        self.worker = None
        self.eye.camera_stopped()

    def update_preview(self, frame):
        self._latest_frame = frame.copy()
        self.gesture_settings_page.set_camera_frame(frame)
        height, width, _ = frame.shape
        image = QImage(
            frame.data, width, height, frame.strides[0], QImage.Format.Format_RGB888
        ).copy()
        pixmap = QPixmap.fromImage(image).scaled(
            self.preview.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )
        self.preview.setPixmap(pixmap)
        self.preview.setText("")

    def update_metrics(self, direction, eyes, fps):
        self.direction_label.setText(f"Direction: {direction}")
        self.gesture_label.setText(f"Eyes: {eyes}")
        self.fps_label.setText(fps)

    def update_camera_status(self, status):
        self.status_label.setText(status)
        normalized = status.casefold()
        self.gesture_settings_page.set_camera_running(
            "running" in normalized or "tracking only" in normalized
        )
        if "running" in normalized or "tracking only" in normalized:
            label, state = "LIVE", "live"
        elif "starting" in normalized or "requesting" in normalized:
            label, state = "STARTING", "working"
        elif "stopping" in normalized:
            label, state = "STOPPING", "working"
        elif "error" in normalized or "not granted" in normalized:
            label, state = "ATTENTION", "error"
        else:
            label, state = "STANDBY", "idle"
        if (
            self.camera_state_label.text() != label
            or self.camera_state_label.property("state") != state
        ):
            self.camera_state_label.setText(label)
            self.camera_state_label.setProperty("state", state)
            style = self.camera_state_label.style()
            style.unpolish(self.camera_state_label)
            style.polish(self.camera_state_label)
            self.camera_state_label.update()

    def update_keyboard_visibility(self, visible):
        self.overlay.show_keyboard(visible)
        self.keyboard_button.setText(
            "Hide keyboard" if visible else "Show keyboard"
        )
        mode = self.keyboard.mode if visible else "face"
        index = self.mode_selector.findData(mode)
        if index >= 0:
            self.mode_selector.blockSignals(True)
            self.mode_selector.setCurrentIndex(index)
            self.mode_selector.blockSignals(False)

    def change_interaction_mode(self, index):
        mode = self.mode_selector.itemData(index)
        if mode in ("mouse", "keyboard") and not self.keyboard.visible:
            self.keyboard.set_visible(True)
        self.keyboard.set_mode(mode)
        self.keyboard.show()
        self.update_keyboard_visibility(self.keyboard.visible)

    def toggle_keyboard_from_gesture(self):
        self.keyboard.toggle_visibility()

    def move_keyboard_selection(self, direction):
        self.keyboard.move_selection(direction)

    def activate_keyboard_action(self, target, hold_source):
        if target == "selected":
            result = self.keyboard.activate_selected_key(hold_source)
        else:
            result = self.keyboard.activate_hovered_key(hold_source)
        if result:
            self.status_label.setText(result)
        self.update_keyboard_visibility(self.keyboard.visible)

    def update_keyboard_backspace_hold(
        self, eye_state, face_detected, left_eye, right_eye
    ):
        self.keyboard.update_backspace_hold(
            eye_state, face_detected, left_eye, right_eye
        )

    def stop_keyboard_backspace(self):
        self.keyboard._stop_backspace_hold()

    def show_error(self, message):
        self.update_camera_status(f"Error: {message}")

    def _camera_permission_completed(self, granted):
        self.camera_access_result.emit(bool(granted))

    def camera_access_resolved(self, granted):
        self.refresh_permissions()
        if granted:
            self.start_camera()
        else:
            self.show_error(
                "Camera access was not granted. Enable it in Privacy & Security > Camera."
            )

    def refresh_permissions(self):
        try:
            camera = camera_permission_status()
            self._camera_permission_granted = camera.granted
            self.camera_permission_label.setText(f"Camera: {camera.label}")
        except (ImportError, RuntimeError, AttributeError) as error:
            self.camera_permission_label.setText(
                f"Camera: permission status unavailable ({error})"
            )
            self._camera_permission_granted = False

        try:
            self._accessibility_permission_granted = (
                accessibility_permission_granted()
            )
            self.accessibility_permission_label.setText(
                "Accessibility: granted"
                if self._accessibility_permission_granted
                else "Accessibility: required for mouse and keyboard control"
            )
        except (ImportError, RuntimeError, AttributeError) as error:
            self.accessibility_permission_label.setText(
                f"Accessibility: status unavailable ({error})"
            )
            self._accessibility_permission_granted = False

        if self.worker is not None:
            self.worker.input_allowed = self._accessibility_permission_granted
        self.keyboard.input_allowed = self._accessibility_permission_granted

    def request_accessibility_permission(self):
        try:
            self._accessibility_permission_granted = (
                accessibility_permission_granted(prompt=True)
            )
            self.refresh_permissions()
            if not self._accessibility_permission_granted:
                self.status_label.setText(
                    "Enable FacePilot in System Settings > Privacy & Security > Accessibility, then recheck."
                )
        except (ImportError, RuntimeError, AttributeError) as error:
            self.show_error(f"Accessibility permission check failed: {error}")

    def open_privacy_settings(self):
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices

        if not QDesktopServices.openUrl(
            QUrl("x-apple.systempreferences:com.apple.preference.security")
        ):
            self.show_error("Could not open macOS Privacy & Security settings.")

    def update_worker_settings(self):
        if self.worker is not None:
            self.worker.cursor_speed_percent = self.cursor_speed_slider.value()

    def apply_gesture_configuration(self, configuration):
        if self.worker is not None and self.worker.isRunning():
            self.worker.set_gesture_configuration(configuration)

    def set_gesture_test_mode(self, enabled, configuration):
        if self.worker is None or not self.worker.isRunning():
            self.gesture_settings_page.set_camera_running(False)
            return
        if enabled:
            self.worker.keyboard_backspace_stop_requested.emit()
        selected = (
            configuration
            if enabled
            else self.gesture_store.current_configuration
        )
        self.worker.set_gesture_configuration(
            selected,
            test_mode=enabled,
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        latest_frame = getattr(self, "_latest_frame", None)
        if latest_frame is not None:
            self.update_preview(latest_frame)

    def closeEvent(self, event):
        if self.worker is not None and self.worker.isRunning():
            self.worker.requestInterruption()
            if not self.worker.wait(250):
                self.status_label.setText("Waiting for camera to stop…")
                event.ignore()
                QTimer.singleShot(100, self.close)
                return
        self.keyboard.close()
        self.eye.shutdown()
        event.accept()


def launch():
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE = 0
    app = QApplication.instance() or QApplication([])
    window = FacePilotWindow()
    window.show()
    return app.exec()
