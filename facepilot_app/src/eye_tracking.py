"""Qt side of FacePilot's optional eye tracking: settings, calibration window, gaze indicator, controller, tab.

The camera worker (desktop_app.CameraWorker) only extracts features from frames it already has and emits them; all
decisions run here (eye_gaze.EyePolicy). Nothing is stored except the settings and the calibration numbers (QSettings
on this computer). No image, gaze point or feature ever leaves the computer.
"""
from __future__ import annotations

import json
import time
from dataclasses import asdict

import pyautogui
from PySide6.QtCore import QObject, QPointF, QRectF, QSettings, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (
    QCheckBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

import eye_gaze as E

try:   # optional: text targets near the gaze (Windows OCR / macOS Vision); absent → feature hidden
    import ocr_targets
except Exception:  # noqa: BLE001
    ocr_targets = None


class EyeSettingsStore:
    KEY, MODEL_KEY = "eye/settings", "eye/model"

    def __init__(self, settings=None):
        self.qs = settings or QSettings("FacePilot", "FacePilot")

    def load(self) -> E.EyeSettings:
        try:
            d = json.loads(self.qs.value(self.KEY, "") or "{}")
            s = E.EyeSettings(**{k: v for k, v in d.items() if k in E.EyeSettings.__dataclass_fields__})
        except (TypeError, ValueError):
            s = E.EyeSettings()
        s.enabled = bool(s.enabled)
        return s.clamp()

    def save(self, s: E.EyeSettings):
        self.qs.setValue(self.KEY, json.dumps(asdict(s)))

    def load_model(self, screen) -> E.GazeModel:
        try:
            m = E.GazeModel.from_dict(json.loads(self.qs.value(self.MODEL_KEY, "") or "{}"))
        except (TypeError, ValueError):
            m = E.GazeModel()
        if m.fitted and tuple(m.screen) != tuple(screen):
            return E.GazeModel(screen=screen)     # another display setup: recalibrate
        m.screen = tuple(screen)
        return m

    def save_model(self, m: E.GazeModel):
        self.qs.setValue(self.MODEL_KEY, json.dumps(m.to_dict()))

    def forget_model(self):
        self.qs.remove(self.MODEL_KEY)


def _screen_ratio():
    """pyautogui pixels per Qt logical pixel on the primary screen (Windows DPI scaling; 1 on macOS)."""
    scr = QGuiApplication.primaryScreen()
    w = scr.geometry().width() if scr else 0
    try:
        return pyautogui.size()[0] / w if w else 1.0
    except Exception:  # noqa: BLE001
        return 1.0


class GazeIndicator(QWidget):
    """Click-through ring where the eyes are estimated to look, with the dwell progress. Never takes focus."""

    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint |
                         Qt.WindowType.Tool | Qt.WindowType.WindowTransparentForInput |
                         Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.resize(64, 64)
        self.dwell, self.low = 0.0, False

    def show_at(self, x, y, dwell=0.0, low=False):
        self.dwell, self.low = dwell, low
        self.move(int(x - 32), int(y - 32))
        if not self.isVisible():
            self.show()
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        c = QColor(150, 150, 150, 170) if self.low else QColor(60, 140, 255, 200)
        p.setPen(QPen(QColor(255, 255, 255, 200), 5)); p.drawEllipse(QRectF(10, 10, 44, 44))
        p.setPen(QPen(c, 3)); p.drawEllipse(QRectF(10, 10, 44, 44))
        if self.dwell > 0:
            p.setPen(QPen(QColor(255, 191, 0), 6))
            p.drawArc(QRectF(6, 6, 52, 52), 90 * 16, int(-360 * 16 * self.dwell))


class CalibrationWindow(QWidget):
    """Full-screen dots. Space starts/pauses, Esc cancels, R restarts, Enter saves. About 15 s."""

    finished = Signal(object)     # GazeModel or None

    def __init__(self, screen_px):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("FacePilot · Βαθμονόμηση ματιών")
        self.setAccessibleName("FacePilot eye calibration")
        self.screen_px = screen_px
        self.cal = E.Calibration()
        self.phase = "intro"           # intro | running | paused | result | error
        self.result, self.error, self.face_ok, self._t = None, "", True, 0.0
        self.timer = QTimer(self); self.timer.timeout.connect(self.update); self.timer.start(33)
        scr = QGuiApplication.primaryScreen()
        if scr:
            self.setGeometry(scr.geometry())

    def feed(self, o: E.Observation, t: float):
        self.face_ok = o.features is not None
        if self.phase != "running":
            return
        self._t = t
        self.cal.feed(o, t)
        if self.cal.done:
            try:
                self.result = self.cal.fit(self.screen_px)
                self.phase = "result"
            except ValueError as e:
                self.error, self.phase = str(e), "error"

    def keyPressEvent(self, e):
        k = e.key()
        if k == Qt.Key.Key_Escape:
            self._close(None)
        elif k == Qt.Key.Key_Space and self.phase in ("intro", "running", "paused"):
            self.phase = "running" if self.phase != "running" else "paused"
            if self.phase == "running":
                self.cal.started = None
        elif k == Qt.Key.Key_R:
            self.cal, self.phase, self.result = E.Calibration(), "running", None
        elif k in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and self.phase == "result":
            self._close(self.result)

    def _close(self, model):
        self.timer.stop(); self.finished.emit(model); self.close()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QColor(17, 19, 24))
        p.setPen(QColor(236, 238, 243)); f = QFont(self.font()); f.setPointSize(18); p.setFont(f)
        w, h = self.width(), self.height()
        text = {
            "intro": "Βαθμονόμηση ματιών (περίπου 15 δευτερόλεπτα)\n\nΚάθισε όπως κάθεσαι συνήθως. Κοίτα κάθε κουκκίδα "
                     "με φυσικό τρόπο,\nκαι με το κεφάλι αν θέλεις. Δεν χρειάζεται να μείνεις ακίνητος.\n\n"
                     "Space: έναρξη · Esc: ακύρωση",
            "paused": "Παύση · Space: συνέχεια · R: από την αρχή · Esc: ακύρωση",
            "error": f"Η βαθμονόμηση δεν ολοκληρώθηκε.\n{self.error}\n\nR: ξανά · Esc: κλείσιμο",
        }.get(self.phase)
        if self.phase == "result":
            label, px = E.grade(self.result.cv_error, self.screen_px)
            skipped = f"\nΠαραλείφθηκαν {len(self.cal.skipped)} σημεία (δεν φαινόταν το πρόσωπο)." if self.cal.skipped else ""
            text = (f"Ακρίβεια: {label} · περίπου {px:.0f} px από το σημείο που κοιτάς\n"
                    f"(μετρημένο σε σημεία που το μοντέλο δεν είδε){skipped}\n\n"
                    "Το βλέμμα θα μεταφέρει τον δείκτη κοντά· το κεφάλι κάνει τη λεπτή κίνηση.\n\n"
                    "Enter: αποθήκευση · R: ξανά · Esc: ακύρωση")
        if text:
            p.drawText(QRectF(0, h * 0.3, w, h * 0.4), Qt.AlignmentFlag.AlignCenter, text)
        if self.phase in ("running", "paused") and self.cal.target:
            tx, ty = self.cal.target
            c = QPointF(tx * w, ty * h)
            prog = self.cal.progress(time.monotonic()) if self.phase == "running" else 0
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(255, 191, 0)); p.drawEllipse(c, 9, 9)
            p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor(255, 255, 255), 3))
            p.drawEllipse(c, 34 - 22 * prog, 34 - 22 * prog)
            p.setPen(QColor(170, 176, 189))
            msg = f"Σημείο {self.cal.index + 1} από {len(self.cal.points)}"
            if not self.face_ok:
                msg += " · Δεν φαίνεται το πρόσωπο: έλεγξε κάμερα και φως"
            p.drawText(QRectF(0, h - 60, w, 40), Qt.AlignmentFlag.AlignCenter, msg)


class EyeTrackingController(QObject):
    """Receives observations from the camera worker (queued signal), runs the policy, moves/clicks the pointer."""

    status_changed = Signal(str, str)      # state, message

    def __init__(self, store: EyeSettingsStore | None = None, input_allowed=lambda: True):
        super().__init__()
        self.store = store or EyeSettingsStore()
        self.input_allowed = input_allowed
        self.ratio = _screen_ratio()
        try:
            self.screen_px = tuple(int(v) for v in pyautogui.size())
        except Exception:  # noqa: BLE001
            self.screen_px = (1920, 1080)
        self.policy = E.EyePolicy(self.store.load(), self.screen_px)
        self.policy.model = self.store.load_model(self.screen_px)
        self.indicator = GazeIndicator()
        self.calibration = None
        self.ocr = ocr_targets.make_reader() if ocr_targets else None
        self._state = ""
        self.stats = {"jumps": 0, "dwell_clicks": 0, "low_frames": 0, "frames": 0}

    @property
    def settings(self):
        return self.policy.s

    def set_settings(self, s: E.EyeSettings):
        self.policy.update_settings(s); self.store.save(self.policy.s)
        if not s.enabled or not s.show_indicator:
            self.indicator.hide()
        self._emit(force=True)

    def set_paused(self, paused: bool):
        self.policy.paused = paused
        if paused:
            self.indicator.hide()
        self._emit(force=True)

    def _emit(self, state=None, msg="", force=False):
        if state is None:
            s = self.policy.s
            state = "off" if not s.enabled else "paused" if self.policy.paused else \
                ("uncalibrated" if not self.policy.model.fitted else "ready")
        if force or state != self._state:
            self._state = state
            self.status_changed.emit(state, msg)

    def start_calibration(self):
        self.calibration = CalibrationWindow(self.screen_px)
        self.calibration.finished.connect(self._calibrated)
        self.indicator.hide()
        self.calibration.showFullScreen(); self.calibration.activateWindow(); self.calibration.setFocus()

    def _calibrated(self, model):
        self.calibration = None
        if model is not None:
            self.policy.model = model; self.store.save_model(model)
        self._emit(force=True)

    def forget_calibration(self):
        self.store.forget_model(); self.policy.model = E.GazeModel(screen=self.screen_px); self._emit(force=True)

    def camera_stopped(self):
        self.indicator.hide(); self._emit("off" if not self.policy.s.enabled else "camera", "Η κάμερα είναι κλειστή")

    def on_observation(self, payload):
        o, t, head_moving = payload["obs"], payload["t"], payload["head_moving"]
        if self.calibration is not None:
            self.calibration.feed(o, t); return
        s = self.policy.s
        if not s.enabled:
            return
        try:
            pointer = tuple(pyautogui.position())
        except Exception:  # noqa: BLE001
            pointer = None
        targets = None
        if s.snap_to_targets and self.ocr is not None and self.policy.model.fitted and o.features is not None:
            targets = self.ocr.cached_boxes()
        d = self.policy.step(o, t, pointer, head_moving, targets)
        self.stats["frames"] += 1
        if d.state == "low":
            self.stats["low_frames"] += 1
        allowed = self.input_allowed()
        if (s.snap_to_targets and self.ocr is not None and d.gaze is not None and not d.jump_to and pointer is not None
                and abs(d.gaze[0] - pointer[0]) + abs(d.gaze[1] - pointer[1]) > s.jump_fraction * min(self.screen_px)):
            self.ocr.request(d.gaze)                  # read the text where the eyes rest, before the jump happens
        if d.jump_to and allowed:
            try:
                pyautogui.moveTo(*d.jump_to, duration=0)
                self.stats["jumps"] += 1
            except pyautogui.FailSafeException:
                self.set_paused(True)
        if d.click and allowed:
            try:
                pyautogui.click(); self.stats["dwell_clicks"] += 1
            except pyautogui.FailSafeException:
                self.set_paused(True)
        if s.show_indicator and d.gaze is not None:
            self.indicator.show_at(d.gaze[0] / self.ratio, d.gaze[1] / self.ratio, d.dwell, low=False)
        elif d.state in ("low", "paused"):
            self.indicator.hide()
        self._emit(d.state, d.message)

    def shutdown(self):
        self.indicator.close()
        if self.calibration is not None:
            self.calibration.close()


class EyeTrackingPage(QWidget):
    """«Eye tracking» tab: optional, off by default, clearly separate from head control."""

    STATE_TEXT = {
        "off": "Off · head and face control work as usual",
        "uncalibrated": "On · needs calibration (about 15 s)",
        "ready": "On · calibrated · start the camera",
        "tracking": "Tracking · look somewhere to bring the pointer there",
        "low": "Low confidence · gaze ignored, head control only",
        "paused": "Paused · head and face control work as usual",
        "camera": "Camera is off",
    }

    def __init__(self, controller: EyeTrackingController, camera_running=lambda: False):
        super().__init__()
        self.c, self.camera_running = controller, camera_running
        self.setObjectName("eyeTrackingPage")
        lay = QVBoxLayout(self); lay.setContentsMargins(26, 24, 26, 24); lay.setSpacing(14)
        title = QLabel("Eye tracking (optional)"); title.setObjectName("pageTitle")
        desc = QLabel("Look at a place to bring the pointer near it; your head gestures still fine-tune and click. "
                      "Uses the same camera image, on this computer only.")
        desc.setObjectName("pageDescription"); desc.setWordWrap(True)
        lay.addWidget(title); lay.addWidget(desc)

        top = QGroupBox("Status"); tl = QVBoxLayout(top)
        self.enable = QCheckBox("Use eye tracking"); self.enable.setAccessibleName("Use eye tracking")
        self.state = QLabel(); self.state.setObjectName("statusText"); self.state.setWordWrap(True)
        self.state.setAccessibleName("Eye tracking status")
        row = QHBoxLayout()
        self.calibrate = QPushButton("Calibrate…"); self.calibrate.setObjectName("primaryAction")
        self.pause = QPushButton("Pause eyes  (F8)"); self.pause.setCheckable(True)
        self.forget = QPushButton("Forget calibration")
        for b in (self.calibrate, self.pause, self.forget):
            row.addWidget(b)
        row.addStretch(1)
        tl.addWidget(self.enable); tl.addWidget(self.state); tl.addLayout(row)
        lay.addWidget(top)

        opts = QGroupBox("Behaviour"); form = QFormLayout(opts)
        self.jump = self._slider(6, 40, "%")
        self.settle = self._slider(120, 1000, " ms", step=20)
        self.smooth = self._slider(0, 100, "%")
        self.dwell = QCheckBox("Click by looking (dwell) · off by default")
        self.dwell_ms = self._slider(500, 3000, " ms", step=100)
        self.indicator = QCheckBox("Show where the eyes are looking")
        self.snap = QCheckBox("Snap to text near the gaze (OCR)")
        if self.c.ocr is None:
            self.snap.setEnabled(False)
            self.snap.setToolTip("Not available on this computer: needs the system text recognition.")
        form.addRow("Jump when gaze is this far", self.jump[0])
        form.addRow("Gaze must rest", self.settle[0])
        form.addRow("Smoothing", self.smooth[0])
        form.addRow(self.dwell); form.addRow("Dwell time", self.dwell_ms[0])
        form.addRow(self.indicator); form.addRow(self.snap)
        lay.addWidget(opts)
        tips = QLabel("Tips: light on your face, camera at eye height, recalibrate after moving the laptop. "
                      "Low light or strong glasses glare lowers confidence: then gaze is ignored and head control "
                      "keeps working. Rest your eyes: you can pause any time.")
        tips.setWordWrap(True); tips.setObjectName("pageDescription")
        lay.addWidget(tips); lay.addStretch(1)

        self._load()
        self.enable.toggled.connect(self._save)
        for w in (self.dwell, self.indicator, self.snap):
            w.toggled.connect(self._save)
        for s in (self.jump, self.settle, self.smooth, self.dwell_ms):
            s[1].valueChanged.connect(self._save)
        self.calibrate.clicked.connect(self.c.start_calibration)
        self.forget.clicked.connect(self.c.forget_calibration)
        self.pause.toggled.connect(self.c.set_paused)
        QShortcut(QKeySequence(Qt.Key.Key_F8), self.window() or self, activated=self.pause.toggle)
        self.c.status_changed.connect(self.show_state)
        self.show_state(self.c._state or "off", "")

    @staticmethod
    def _slider(lo, hi, suffix, step=1):
        w = QWidget(); h = QHBoxLayout(w); h.setContentsMargins(0, 0, 0, 0)
        s = QSlider(Qt.Orientation.Horizontal); s.setRange(lo, hi); s.setSingleStep(step); s.setPageStep(step * 5)
        v = QLabel(); v.setMinimumWidth(70)
        s.valueChanged.connect(lambda x: v.setText(f"{x}{suffix}"))
        h.addWidget(s); h.addWidget(v)
        return w, s, v

    def _load(self):
        s = self.c.settings
        self.enable.setChecked(s.enabled)
        self.jump[1].setValue(int(s.jump_fraction * 100)); self.settle[1].setValue(s.settle_ms)
        self.smooth[1].setValue(int(s.smoothing * 100)); self.dwell.setChecked(s.dwell_click)
        self.dwell_ms[1].setValue(s.dwell_ms); self.indicator.setChecked(s.show_indicator)
        self.snap.setChecked(s.snap_to_targets and self.c.ocr is not None)
        for t in (self.jump, self.settle, self.smooth, self.dwell_ms):
            t[1].valueChanged.emit(t[1].value())
        self._sync_enabled()

    def _sync_enabled(self):
        on = self.enable.isChecked()
        for w in (self.calibrate, self.pause, self.forget, self.dwell, self.indicator, self.jump[0], self.settle[0],
                  self.smooth[0], self.dwell_ms[0]):
            w.setEnabled(on)
        self.dwell_ms[0].setEnabled(on and self.dwell.isChecked())
        self.calibrate.setEnabled(on and self.camera_running())
        self.snap.setEnabled(on and self.c.ocr is not None)

    def _save(self, *_):
        s = self.c.settings
        s.enabled = self.enable.isChecked(); s.jump_fraction = self.jump[1].value() / 100
        s.settle_ms = self.settle[1].value(); s.smoothing = self.smooth[1].value() / 100
        s.dwell_click = self.dwell.isChecked(); s.dwell_ms = self.dwell_ms[1].value()
        s.show_indicator = self.indicator.isChecked(); s.snap_to_targets = self.snap.isChecked()
        self.c.set_settings(s)
        self._sync_enabled()

    def show_state(self, state, msg):
        text = self.STATE_TEXT.get(state, state)
        if msg and state in ("low", "uncalibrated"):
            text = f"{text} · {msg}"
        self.state.setText(text)
        self.calibrate.setEnabled(self.enable.isChecked() and self.camera_running())
        self.calibrate.setToolTip("" if self.camera_running() else "Start the camera first")
