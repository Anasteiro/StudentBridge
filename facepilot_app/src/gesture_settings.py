"""Persistent gesture configuration and its live desktop settings page."""

import copy
import json

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSlider,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from gesture_config import (
    ACTION_LABELS,
    DEFAULT_GESTURE_CONFIGURATION,
    GESTURE_LABELS,
    GESTURE_THRESHOLD_KEYS,
    MAPPING_OPTIONS,
    normalize_gesture_configuration,
)


class GestureConfigurationStore:
    """Stores validated gesture mappings and calibration in Qt settings."""

    _KEY = "gestures/configuration"

    def __init__(self, settings=None):
        self.settings = settings or QSettings("FacePilot", "FacePilot")
        raw = self.settings.value(self._KEY, "")
        self.load_error = ""
        if not raw:
            self._configuration = copy.deepcopy(DEFAULT_GESTURE_CONFIGURATION)
            return

        try:
            decoded = json.loads(raw)
            self._configuration = normalize_gesture_configuration(decoded)
        except (TypeError, json.JSONDecodeError, ValueError) as error:
            self._configuration = copy.deepcopy(DEFAULT_GESTURE_CONFIGURATION)
            self.load_error = f"Saved gesture settings are invalid: {error}"

    @property
    def current_configuration(self):
        return copy.deepcopy(self._configuration)

    def save(self, configuration):
        normalized = normalize_gesture_configuration(configuration)
        self.settings.setValue(
            self._KEY,
            json.dumps(normalized, ensure_ascii=False),
        )
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            raise OSError("Could not save FacePilot gesture settings.")
        self._configuration = normalized
        self.load_error = ""
        return self.current_configuration

    def reset(self):
        return self.save(DEFAULT_GESTURE_CONFIGURATION)


class GestureSettingsPage(QWidget):
    """Gesture mappings, calibration feedback, and safe dry-run testing."""

    configuration_saved = Signal(object)
    test_configuration_requested = Signal(bool, object)

    def __init__(self, store=None):
        super().__init__()
        self.store = store or GestureConfigurationStore()
        self._draft = self.store.current_configuration
        self._camera_running = False
        self._testing = False
        self._mapping_combos = {}

        page_layout = QVBoxLayout(self)
        page_layout.setContentsMargins(26, 22, 26, 20)
        page_layout.setSpacing(12)
        title = QLabel("Facial gestures")
        title.setObjectName("pageTitle")
        description = QLabel(
            "Choose how detected facial movements control FacePilot."
        )
        description.setObjectName("pageDescription")
        description.setWordWrap(True)
        page_layout.addWidget(title)
        page_layout.addWidget(description)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        content = QWidget()
        columns = QHBoxLayout(content)
        columns.setContentsMargins(0, 0, 0, 0)
        columns.setSpacing(14)

        mappings_group = QGroupBox("Gesture mappings")
        mappings_layout = QFormLayout(mappings_group)
        mappings_layout.setContentsMargins(14, 18, 14, 14)
        mappings_layout.setHorizontalSpacing(12)
        mappings_layout.setVerticalSpacing(9)
        for action, label in ACTION_LABELS.items():
            combo = QComboBox()
            combo.setAccessibleName(label)
            for gesture in MAPPING_OPTIONS[action]:
                combo.addItem(
                    GESTURE_LABELS.get(gesture, "Disabled"),
                    gesture,
                )
            combo.setCurrentIndex(
                combo.findData(self._draft["mappings"][action])
            )
            combo.currentIndexChanged.connect(
                lambda _index, key=action: self._mapping_changed(key)
            )
            self._mapping_combos[action] = combo
            mappings_layout.addRow(label, combo)
        mappings_note = QLabel(
            "Mouth pull, eyebrow raise, jaw opening, winks, held eye closure, "
            "and smile are the gestures currently detected. Directional actions "
            "move the pointer in FacePilot mode and the selection in Keyboard mode."
        )
        mappings_note.setWordWrap(True)
        mappings_layout.addRow(mappings_note)
        columns.addWidget(mappings_group, 1)

        calibration_group = QGroupBox("Live calibration")
        calibration_layout = QVBoxLayout(calibration_group)
        calibration_layout.setContentsMargins(14, 18, 14, 14)
        calibration_layout.setSpacing(10)
        self.camera_preview = QLabel(
            "Start the camera from Dashboard\nto preview and calibrate gestures"
        )
        self.camera_preview.setObjectName("cameraPreview")
        self.camera_preview.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_preview.setWordWrap(True)
        self.camera_preview.setMinimumSize(250, 130)
        self.camera_preview.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        calibration_layout.addWidget(self.camera_preview, 1)

        self.gesture_selector = QComboBox()
        self.gesture_selector.setAccessibleName("Gesture to calibrate")
        for gesture, label in GESTURE_LABELS.items():
            self.gesture_selector.addItem(label, gesture)
        self.gesture_selector.currentIndexChanged.connect(
            self._load_selected_threshold
        )
        self.detection_feedback = QLabel("Camera is stopped")
        self.detection_feedback.setObjectName("statusText")
        self.detection_feedback.setWordWrap(True)

        calibration_form = QFormLayout()
        calibration_form.setHorizontalSpacing(12)
        calibration_form.setVerticalSpacing(8)
        calibration_form.addRow("Calibrate gesture", self.gesture_selector)
        self.threshold_slider, threshold_row, self.threshold_value = (
            self._slider_row(10, 90, "%")
        )
        self.threshold_slider.setAccessibleName("Gesture activation threshold")
        self.threshold_slider.valueChanged.connect(self._threshold_changed)
        calibration_form.addRow("Activation threshold", threshold_row)

        self.sensitivity_slider, sensitivity_row, self.sensitivity_value = (
            self._slider_row(60, 140, "%")
        )
        self.sensitivity_slider.setAccessibleName("Overall gesture sensitivity")
        self.sensitivity_slider.setValue(self._draft["sensitivity_percent"])
        self.sensitivity_slider.valueChanged.connect(
            lambda value: self._set_draft_value("sensitivity_percent", value)
        )
        calibration_form.addRow("Overall sensitivity", sensitivity_row)

        self.debounce_slider, debounce_row, self.debounce_value = (
            self._slider_row(1, 8, " frames")
        )
        self.debounce_slider.setAccessibleName(
            "Consecutive frames to confirm a direction"
        )
        self.debounce_slider.setValue(
            self._draft["direction_debounce_frames"]
        )
        self.debounce_slider.valueChanged.connect(
            lambda value: self._set_draft_value(
                "direction_debounce_frames", value
            )
        )
        calibration_form.addRow("Movement stabilization", debounce_row)

        self.wink_hold_slider, wink_row, self.wink_hold_value = (
            self._slider_row(0, 400, " ms")
        )
        self.wink_hold_slider.setSingleStep(25)
        self.wink_hold_slider.setPageStep(50)
        self.wink_hold_slider.setAccessibleName("Minimum wink duration")
        self.wink_hold_slider.setValue(
            self._draft["minimum_wink_hold_ms"]
        )
        self.wink_hold_slider.valueChanged.connect(
            lambda value: self._set_draft_value(
                "minimum_wink_hold_ms", value
            )
        )
        calibration_form.addRow("Minimum wink duration", wink_row)

        self.double_click_slider, hold_row, self.double_click_value = (
            self._slider_row(250, 1500, " ms")
        )
        self.double_click_slider.setSingleStep(50)
        self.double_click_slider.setPageStep(100)
        self.double_click_slider.setAccessibleName(
            "Both-eyes-closed duration for double click"
        )
        self.double_click_slider.setValue(
            self._draft["double_click_hold_ms"]
        )
        self.double_click_slider.valueChanged.connect(
            lambda value: self._set_draft_value("double_click_hold_ms", value)
        )
        calibration_form.addRow("Double-click hold", hold_row)

        self.cooldown_slider, cooldown_row, self.cooldown_value = (
            self._slider_row(200, 2000, " ms")
        )
        self.cooldown_slider.setSingleStep(50)
        self.cooldown_slider.setPageStep(100)
        self.cooldown_slider.setAccessibleName("Click cooldown")
        self.cooldown_slider.setValue(self._draft["cooldown_ms"])
        self.cooldown_slider.valueChanged.connect(
            lambda value: self._set_draft_value("cooldown_ms", value)
        )
        calibration_form.addRow("Click cooldown", cooldown_row)
        calibration_layout.addLayout(calibration_form)

        threshold_note = QLabel(
            "Lower thresholds detect smaller movements. Mouth pull directions "
            "share a threshold; both winks and held eye closure share one too. "
            "Neutral-pose calibration is not available in the current model; "
            "relax your face between calibration attempts."
        )
        threshold_note.setWordWrap(True)
        calibration_layout.addWidget(threshold_note)
        calibration_layout.addWidget(self.detection_feedback)
        columns.addWidget(calibration_group, 1)
        scroll.setWidget(content)
        page_layout.addWidget(scroll, 1)

        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        page_layout.addWidget(self.status_label)
        button_row = QHBoxLayout()
        button_row.addStretch(1)
        self.reset_button = QPushButton("Reset defaults")
        self.reset_button.clicked.connect(self.reset_defaults)
        self.test_button = QPushButton("Test configuration")
        self.test_button.setEnabled(False)
        self.test_button.clicked.connect(self.toggle_test)
        self.save_button = QPushButton("Save changes")
        self.save_button.setObjectName("primaryAction")
        self.save_button.clicked.connect(self.save_changes)
        button_row.addWidget(self.reset_button)
        button_row.addWidget(self.test_button)
        button_row.addWidget(self.save_button)
        page_layout.addLayout(button_row)

        self.gesture_selector.setCurrentIndex(
            self.gesture_selector.findData("left_wink")
        )
        self._load_selected_threshold()
        if self.store.load_error:
            self.status_label.setText(self.store.load_error)

    @staticmethod
    def _slider_row(minimum, maximum, suffix):
        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(minimum, maximum)
        value_label = QLabel()
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(8)
        row_layout.addWidget(slider, 1)
        row_layout.addWidget(value_label)
        slider.valueChanged.connect(
            lambda value: value_label.setText(f"{value}{suffix}")
        )
        return slider, row, value_label

    def _mapping_changed(self, action):
        self._draft["mappings"][action] = self._mapping_combos[
            action
        ].currentData()
        try:
            normalize_gesture_configuration(self._draft)
            self.status_label.setText("")
        except ValueError as error:
            self.status_label.setText(str(error))

    def _set_draft_value(self, key, value):
        self._draft[key] = value

    def _threshold_changed(self, value):
        gesture = self.gesture_selector.currentData()
        key = GESTURE_THRESHOLD_KEYS[gesture]
        self._draft["thresholds"][key] = value / 100

    def _load_selected_threshold(self, _index=None):
        gesture = self.gesture_selector.currentData()
        key = GESTURE_THRESHOLD_KEYS[gesture]
        self.threshold_slider.blockSignals(True)
        self.threshold_slider.setValue(
            round(self._draft["thresholds"][key] * 100)
        )
        self.threshold_slider.blockSignals(False)
        self.threshold_value.setText(f"{self.threshold_slider.value()}%")

    def set_camera_running(self, running):
        self._camera_running = bool(running)
        if not self._camera_running and self._testing:
            self._testing = False
            self.test_configuration_requested.emit(
                False,
                self.store.current_configuration,
            )
            self.test_button.setText("Test configuration")
        self.test_button.setEnabled(self._camera_running or self._testing)
        if not self._camera_running and not self._testing:
            self.detection_feedback.setText("Camera is stopped")
            self.camera_preview.setPixmap(QPixmap())
            self.camera_preview.setText(
                "Start the camera from Dashboard\nto preview and calibrate gestures"
            )

    def set_camera_frame(self, frame):
        self._latest_frame = frame.copy()
        height, width, _ = frame.shape
        image = QImage(
            frame.data,
            width,
            height,
            frame.strides[0],
            QImage.Format.Format_RGB888,
        ).copy()
        self.camera_preview.setPixmap(
            QPixmap.fromImage(image).scaled(
                self.camera_preview.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        self.camera_preview.setText("")

    def update_feedback(self, feedback):
        if not feedback.get("face_detected"):
            self.detection_feedback.setText("No face detected")
            return

        gesture = self.gesture_selector.currentData()
        score = feedback.get("scores", {}).get(gesture, 0.0)
        detected = gesture in feedback.get("active_gestures", ())
        state = "Detected" if detected else "Waiting for gesture"
        self.detection_feedback.setText(
            f"{state} · {GESTURE_LABELS[gesture]} · score {score:.0%}"
        )
        if feedback.get("test_mode"):
            actions = feedback.get("test_actions", ())
            action_text = ", ".join(actions) if actions else "No mapped action"
            self.status_label.setText(f"Dry run: {action_text}")

    def save_changes(self):
        try:
            configuration = normalize_gesture_configuration(self._draft)
            saved = self.store.save(configuration)
        except (ValueError, OSError) as error:
            self.status_label.setText(f"Could not save gesture settings: {error}")
            return

        self._draft = saved
        if self._testing:
            self._testing = False
            self.test_configuration_requested.emit(False, saved)
            self.test_button.setText("Test configuration")
        self.configuration_saved.emit(saved)
        self.status_label.setText("Gesture settings saved and applied.")

    def reset_defaults(self):
        try:
            saved = self.store.reset()
        except OSError as error:
            self.status_label.setText(f"Could not reset gesture settings: {error}")
            return

        self._draft = saved
        for action, combo in self._mapping_combos.items():
            combo.blockSignals(True)
            combo.setCurrentIndex(combo.findData(saved["mappings"][action]))
            combo.blockSignals(False)
        self.sensitivity_slider.setValue(saved["sensitivity_percent"])
        self.debounce_slider.setValue(saved["direction_debounce_frames"])
        self.wink_hold_slider.setValue(saved["minimum_wink_hold_ms"])
        self.double_click_slider.setValue(saved["double_click_hold_ms"])
        self.cooldown_slider.setValue(saved["cooldown_ms"])
        self._load_selected_threshold()
        if self._testing:
            self._testing = False
            self.test_configuration_requested.emit(False, saved)
            self.test_button.setText("Test configuration")
        self.configuration_saved.emit(saved)
        self.status_label.setText("Default gesture settings restored.")

    def toggle_test(self):
        if not self._camera_running and not self._testing:
            self.status_label.setText("Start the camera before testing gestures.")
            return

        if self._testing:
            self._testing = False
            configuration = self.store.current_configuration
            self.test_configuration_requested.emit(False, configuration)
            self.test_button.setText("Test configuration")
            self.status_label.setText("Dry run stopped.")
            return

        try:
            configuration = normalize_gesture_configuration(self._draft)
        except ValueError as error:
            self.status_label.setText(str(error))
            return
        self._testing = True
        self.test_button.setText("Stop test")
        self.test_configuration_requested.emit(True, configuration)
        self.status_label.setText(
            "Dry run active: detected actions are shown here but not sent to your system."
        )

    def resizeEvent(self, event):
        super().resizeEvent(event)
        frame = getattr(self, "_latest_frame", None)
        if frame is not None:
            self.set_camera_frame(frame)
