"""FacePilot optional eye tracking: webcam gaze estimation, calibration and the gaze + head fusion policy.

Pure Python + NumPy (no camera, no Qt), so every part is unit-tested and the same code runs on Windows and macOS.

Design (see docs/FACEPILOT_EYE_TRACKING.md for the study of the two reference projects and the evaluation):

* Features come from the MediaPipe Face Landmarker FacePilot already runs (478 landmarks incl. both irises + the
  facial transformation matrix): head yaw/pitch/roll, head position, and each iris' position inside its eye.
  The idea of regressing head pose + iris offsets to screen points, with polynomial terms only on the gaze-direction
  features, honest leave-one-point-out grading and a One Euro filter, follows bugraskl/eye-tracker (MIT).
  This is an independent implementation, not copied code.
* A webcam gives roughly 2-5 degrees of gaze error: good enough to say *where on the screen* someone looks, not
  *which 20-pixel button*. So gaze never clicks by itself by default. It only *jumps* the pointer to the region the
  user looks at ("MAGIC pointing", Zhai et al., CHI 1999); the existing head gestures then fine-tune and the existing
  wink/eye gestures click. Gaze movement and activation stay separate.
* Optional dwell click (off by default) needs high confidence, a still pointer, a configurable time and a visible
  progress ring, and is re-armed only after the gaze leaves the spot (no repeated "Midas touch" clicks).
* Optional target snapping: when text/target boxes near the gaze are known (OCR, ocr_targets.py), the jump lands on
  the nearest target centre. The idea of using gaze only to narrow the OCR search area comes from
  wolfmanstout/talon-gaze-ocr (Apache-2.0); that project needs a Tobii tracker and Talon, so only the idea is used.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np

# ------------------------------------------------------------------------------------------------ landmarks
# MediaPipe Face Landmarker (478 points). "A"/"B" are the two eyes as they appear in the (mirrored) frame.
EYE_A = {"outer": 33, "inner": 133, "top": 159, "bottom": 145, "iris": 468}
EYE_B = {"outer": 263, "inner": 362, "top": 386, "bottom": 374, "iris": 473}
FEATURE_NAMES = ("yaw", "pitch", "iris_u", "iris_v", "roll", "head_x", "head_y", "head_z")
GAZE_FEATURES = (0, 1, 2, 3)      # only these get polynomial terms (head position/roll stay linear: posture-robust)
BLINK_OPENNESS = 0.14             # eyelid gap / eye width below this = closed or blinking


def _pt(lms, i):
    p = lms[i]
    return np.array([p.x, p.y, getattr(p, "z", 0.0)], dtype=float)


def _eye(lms, e):
    outer, inner = _pt(lms, e["outer"]), _pt(lms, e["inner"])
    axis = inner[:2] - outer[:2]
    width = float(np.linalg.norm(axis)) or 1e-6
    ax = axis / width
    normal = np.array([-ax[1], ax[0]])
    iris = _pt(lms, e["iris"])[:2]
    mid = (outer[:2] + inner[:2]) / 2
    rel = iris - mid
    u = float(np.dot(rel, ax) / width)          # -0.5..0.5 along the eye
    v = float(np.dot(rel, normal) / width)      # up/down, in eye widths
    gap = float(np.linalg.norm(_pt(lms, e["top"])[:2] - _pt(lms, e["bottom"])[:2]))
    return u, v, gap / width


def head_pose(matrix) -> tuple[float, float, float, float, float, float]:
    """yaw, pitch, roll (degrees) and translation (x, y, z) from MediaPipe's 4x4 facial transformation matrix."""
    m = np.asarray(matrix, dtype=float).reshape(4, 4)
    r = m[:3, :3]
    yaw = math.degrees(math.atan2(-r[2, 0], math.hypot(r[2, 1], r[2, 2])))
    pitch = math.degrees(math.atan2(r[2, 1], r[2, 2]))
    roll = math.degrees(math.atan2(r[1, 0], r[0, 0]))
    return yaw, pitch, roll, float(m[0, 3]), float(m[1, 3]), float(m[2, 3])


@dataclass
class Observation:
    features: np.ndarray | None      # FEATURE_NAMES order, or None when nothing usable was seen
    confidence: float                # 0..1
    reason: str = ""                 # why confidence is low (shown to the user)


def extract(landmarks, matrix=None, blink_scores=(0.0, 0.0)) -> Observation:
    """One frame → features + confidence. landmarks: 478 MediaPipe points (objects with .x .y .z)."""
    if landmarks is None or len(landmarks) < 478:
        return Observation(None, 0.0, "Δεν φαίνεται πρόσωπο" if landmarks is None else "Δεν φαίνονται οι ίριδες")
    ua, va, oa = _eye(landmarks, EYE_A)
    ub, vb, ob = _eye(landmarks, EYE_B)
    if matrix is not None:
        yaw, pitch, roll, hx, hy, hz = head_pose(matrix)
    else:   # rough fallback from the landmarks alone
        nose, a, b = _pt(landmarks, 1), _pt(landmarks, 33), _pt(landmarks, 263)
        mid = (a + b) / 2
        w = float(np.linalg.norm(b[:2] - a[:2])) or 1e-6
        yaw, pitch = (nose[0] - mid[0]) / w * 60, (nose[1] - mid[1]) / w * 60
        roll = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        hx, hy, hz = mid[0], mid[1], w
    openness = min(oa, ob)
    conf, reason = 1.0, ""
    if openness < BLINK_OPENNESS or max(blink_scores) > 0.5:
        return Observation(None, 0.0, "Κλειστά μάτια / βλεφάρισμα")
    if openness < BLINK_OPENNESS * 1.6:
        conf *= 0.6; reason = "Μισόκλειστα μάτια"
    if abs(yaw) > 35 or abs(pitch) > 30:
        conf *= 0.4; reason = "Το κεφάλι είναι πολύ στραμμένο"
    if max(abs(ua), abs(ub)) > 0.45:
        conf *= 0.5; reason = "Η ίριδα δεν φαίνεται καθαρά"
    if abs(ua - ub) > 0.18:          # the two eyes disagree: glare, glasses, occlusion
        conf *= 0.6; reason = reason or "Τα δύο μάτια δεν συμφωνούν (αντανάκλαση;)"
    f = np.array([yaw, pitch, (ua + ub) / 2, (va + vb) / 2, roll, hx, hy, hz], dtype=float)
    return Observation(f, float(conf), reason)


# ------------------------------------------------------------------------------------------------ smoothing
class OneEuro:
    """One Euro filter (Casiez, Roussel & Vogel, CHI 2012): smooth when still, responsive when moving."""

    def __init__(self, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        self.min_cutoff, self.beta, self.d_cutoff = min_cutoff, beta, d_cutoff
        self.x = self.dx = self.t = None

    @staticmethod
    def _a(cutoff, dt):
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / dt)

    def reset(self):
        self.x = self.dx = self.t = None

    def __call__(self, x, t):
        if not math.isfinite(x):
            return x if self.x is None else self.x
        if self.x is None:
            self.x, self.dx, self.t = x, 0.0, t
            return x
        dt = t - self.t
        if dt <= 0:
            return self.x
        dx = (x - self.x) / dt
        self.dx = self.dx + self._a(self.d_cutoff, dt) * (dx - self.dx)
        cutoff = self.min_cutoff + self.beta * abs(self.dx)
        self.x = self.x + self._a(cutoff, dt) * (x - self.x)
        self.t = t
        return self.x


class PointSmoother:
    """2-D One Euro; smoothing 0 (light) .. 1 (heavy). Values in pixels."""

    def __init__(self, smoothing=0.6):
        self.fx, self.fy = OneEuro(), OneEuro()
        self.set_smoothing(smoothing)

    def set_smoothing(self, s):
        s = min(max(float(s), 0.0), 1.0)
        for f in (self.fx, self.fy):
            f.min_cutoff = 6.0 + (0.4 - 6.0) * s
            f.beta = 0.004 + (0.0006 - 0.004) * s

    def reset(self):
        self.fx.reset(); self.fy.reset()

    def __call__(self, x, y, t):
        return self.fx(x, t), self.fy(y, t)


# ------------------------------------------------------------------------------------------------ model
def _design(z: np.ndarray, degree: int) -> np.ndarray:
    cols = [np.ones((z.shape[0], 1)), z]
    if degree >= 2:
        g = z[:, GAZE_FEATURES]
        k = g.shape[1]
        cols.append(np.stack([g[:, i] * g[:, j] for i in range(k) for j in range(i, k)], axis=1))
    return np.concatenate(cols, axis=1)


@dataclass
class GazeModel:
    """Ridge regression from standardised features to normalised screen coordinates (0..1)."""
    degree: int = 1
    alpha: float = 1.0
    mean: np.ndarray | None = None
    std: np.ndarray | None = None
    lo: np.ndarray | None = None
    hi: np.ndarray | None = None
    coef: np.ndarray | None = None
    cv_error: float = float("nan")          # leave-one-point-out error, normalised units
    screen: tuple[int, int] = (1920, 1080)

    def _z(self, x):
        x = np.clip(np.atleast_2d(x), self.lo, self.hi)     # never extrapolate a pose never seen in calibration
        return (x - self.mean) / self.std

    @staticmethod
    def _solve(a, y, alpha):
        reg = alpha * np.eye(a.shape[1]); reg[0, 0] = 0.0     # don't shrink the intercept
        return np.linalg.solve(a.T @ a + reg, a.T @ y)

    def fit(self, x, y_norm, groups, degrees=(1, 2), alphas=(0.01, 0.1, 1.0, 10.0)):
        x, y_norm, groups = np.asarray(x, float), np.asarray(y_norm, float), np.asarray(groups)
        self.mean, self.std = x.mean(0), x.std(0) + 1e-6
        span = x.max(0) - x.min(0)
        self.lo, self.hi = x.min(0) - 0.25 * span, x.max(0) + 0.25 * span
        best = None
        for d in degrees:
            for a in alphas:
                err = self._lopo(x, y_norm, groups, d, a)
                if best is None or err < best[0] - 1e-4:
                    best = (err, d, a)
        self.cv_error, self.degree, self.alpha = best
        self.coef = self._solve(_design(self._z(x), self.degree), y_norm, self.alpha)
        return self

    def _lopo(self, x, y, groups, degree, alpha):
        errs = []
        for g in np.unique(groups):
            tr, te = groups != g, groups == g
            if tr.sum() < 4:
                continue
            m = GazeModel(mean=self.mean, std=self.std, lo=self.lo, hi=self.hi)
            a = _design(m._z(x[tr]), degree)
            coef = self._solve(a, y[tr], alpha)
            pred = _design(m._z(x[te]), degree) @ coef
            errs.append(np.linalg.norm(pred.mean(0) - y[te].mean(0)))
        return float(np.mean(errs)) if errs else float("inf")

    def predict_norm(self, f) -> np.ndarray:
        return (_design(self._z(f), self.degree) @ self.coef)[0]

    def predict(self, f) -> tuple[float, float]:
        n = self.predict_norm(f)
        return float(n[0] * self.screen[0]), float(n[1] * self.screen[1])

    @property
    def fitted(self):
        return self.coef is not None

    def to_dict(self):
        if not self.fitted:
            return {}
        return {"degree": self.degree, "alpha": self.alpha, "cv_error": self.cv_error, "screen": list(self.screen),
                **{k: getattr(self, k).tolist() for k in ("mean", "std", "lo", "hi", "coef")}}

    @classmethod
    def from_dict(cls, d):
        if not d or "coef" not in d:
            return cls()
        m = cls(degree=int(d["degree"]), alpha=float(d["alpha"]), cv_error=float(d.get("cv_error", "nan")),
                screen=tuple(d.get("screen", (1920, 1080))))
        for k in ("mean", "std", "lo", "hi", "coef"):
            setattr(m, k, np.asarray(d[k], float))
        if m.coef.shape[0] != _design(np.zeros((1, len(FEATURE_NAMES))), m.degree).shape[1]:
            return cls()     # saved by an incompatible version: recalibrate
        return m


def grade(cv_error_norm: float, screen=(1920, 1080)) -> tuple[str, float]:
    """Honest grade from the leave-one-point-out error (each dot predicted by a model that never saw it)."""
    px = cv_error_norm * math.hypot(*screen) / math.sqrt(2)
    frac = px / min(screen)
    label = ("Πολύ καλή" if frac < 0.08 else "Καλή" if frac < 0.14 else "Μέτρια" if frac < 0.22 else "Χαμηλή")
    return label, px


# ------------------------------------------------------------------------------------------------ calibration
def calibration_points(n=9, margin=0.1):
    """3x3 (or 5) normalised targets, centre first is avoided so the eye has to travel."""
    if n == 5:
        return [(0.5, 0.5), (margin, margin), (1 - margin, margin), (margin, 1 - margin), (1 - margin, 1 - margin)]
    xs = (margin, 0.5, 1 - margin)
    order = [(0, 0), (1, 0), (2, 0), (2, 1), (1, 1), (0, 1), (0, 2), (1, 2), (2, 2)]
    return [(xs[i], xs[j]) for i, j in order]


@dataclass
class Calibration:
    """Feed observations while a dot is shown. Each dot: settle (eyes travel), then collect; low-confidence frames
    are not used. Short: about 1.6 s per dot (9 dots ≈ 15 s) instead of long sessions."""
    points: list = field(default_factory=calibration_points)
    settle_s: float = 0.6
    collect_s: float = 1.0
    min_samples: int = 6
    index: int = 0
    started: float | None = None
    samples: list = field(default_factory=list)        # (features, target, group)
    skipped: list = field(default_factory=list)
    _got: int = 0

    @property
    def done(self):
        return self.index >= len(self.points)

    @property
    def target(self):
        return None if self.done else self.points[self.index]

    def progress(self, t) -> float:
        """0..1 for the current dot (drawn as a shrinking/filling ring)."""
        if self.started is None or self.done:
            return 0.0
        return min(1.0, (t - self.started) / (self.settle_s + self.collect_s))

    def feed(self, obs: Observation, t: float) -> bool:
        """Returns True when the dot changed (next dot or finished)."""
        if self.done:
            return False
        if self.started is None:
            self.started = t
        el = t - self.started
        if el >= self.settle_s and obs.features is not None and obs.confidence >= 0.5:
            self.samples.append((obs.features.copy(), self.target, self.index))
            self._got += 1
        if el >= self.settle_s + self.collect_s:
            if self._got < self.min_samples:
                if el < self.settle_s + 3 * self.collect_s:    # give it more time when the face was lost briefly
                    return False
                self.skipped.append(self.index)
                self.samples = [s for s in self.samples if s[2] != self.index]
            self.index += 1
            self.started, self._got = t, 0
            return True
        return False

    def fit(self, screen=(1920, 1080)) -> GazeModel:
        groups = {s[2] for s in self.samples}
        if len(groups) < 5:
            raise ValueError("Πολύ λίγα σημεία βαθμονόμησης (χρειάζονται τουλάχιστον 5). Δοκίμασε με καλύτερο φως.")
        x = np.stack([s[0] for s in self.samples])
        y = np.array([s[1] for s in self.samples], float)
        g = np.array([s[2] for s in self.samples])
        m = GazeModel(screen=tuple(screen))
        degrees = (1, 2) if len(groups) >= 9 else (1,)
        return m.fit(x, y, g, degrees=degrees)


# ------------------------------------------------------------------------------------------------ fusion policy
@dataclass
class EyeSettings:
    enabled: bool = False
    jump_fraction: float = 0.16      # gaze this far (share of the short screen side) from the pointer → jump
    settle_ms: int = 300             # the gaze must rest this long before a jump (quick glances do nothing)
    cooldown_ms: int = 600
    min_confidence: float = 0.55
    smoothing: float = 0.6
    dwell_click: bool = False        # off by default: activation stays with the face gestures
    dwell_ms: int = 1200
    dwell_radius_fraction: float = 0.06
    dwell_needs_head: bool = True    # dwell arms only after a head fine-tune: reading text never clicks
    snap_to_targets: bool = False
    snap_radius_fraction: float = 0.08
    show_indicator: bool = True

    def clamp(self):
        self.jump_fraction = min(max(float(self.jump_fraction), 0.06), 0.4)
        self.settle_ms = int(min(max(self.settle_ms, 120), 1500))
        self.cooldown_ms = int(min(max(self.cooldown_ms, 200), 3000))
        self.min_confidence = min(max(float(self.min_confidence), 0.2), 0.95)
        self.smoothing = min(max(float(self.smoothing), 0.0), 1.0)
        self.dwell_ms = int(min(max(self.dwell_ms, 500), 4000))
        self.dwell_radius_fraction = min(max(float(self.dwell_radius_fraction), 0.02), 0.15)
        self.snap_radius_fraction = min(max(float(self.snap_radius_fraction), 0.02), 0.2)
        return self


@dataclass
class Decision:
    state: str                              # off | paused | uncalibrated | low | tracking
    gaze: tuple | None = None               # smoothed gaze point (px)
    jump_to: tuple | None = None            # move the pointer here
    click: bool = False                     # dwell click now
    dwell: float = 0.0                      # 0..1 progress of the dwell ring
    message: str = ""


class EyePolicy:
    """Turns gaze into at most: a pointer jump, a dwell click. Head control and manual mouse always win."""

    def __init__(self, settings: EyeSettings | None = None, screen=(1920, 1080)):
        self.s = (settings or EyeSettings()).clamp()
        self.screen = screen
        self.model = GazeModel(screen=screen)
        self.smoother = PointSmoother(self.s.smoothing)
        self.paused = False
        self._anchor = None; self._anchor_t = 0.0
        self._last_jump = -1e9
        self._dwell_start = None; self._dwell_armed = True; self._last_click = -1e9
        self._last_pointer = None; self._manual_until = 0.0; self._head_until = 0.0
        self._expect = None; self._intent = False

    def update_settings(self, s: EyeSettings):
        self.s = s.clamp(); self.smoother.set_smoothing(s.smoothing)

    def _short(self):
        return min(self.screen)

    def _reset_motion(self):
        self._anchor = None; self._dwell_start = None

    def step(self, obs: Observation, t: float, pointer: tuple, head_moving: bool, targets=None) -> Decision:
        s = self.s
        if not s.enabled:
            return Decision("off")
        if self.paused:
            self._reset_motion(); return Decision("paused", message="Παύση ματιού · το κεφάλι λειτουργεί κανονικά")
        if not self.model.fitted:
            return Decision("uncalibrated", message="Χρειάζεται βαθμονόμηση")
        # Manual mouse movement (pointer moved, and not by us) or head control → gaze waits.
        if self._last_pointer is not None and pointer is not None:
            moved = math.dist(pointer, self._last_pointer)
            expected = self._expect is not None and math.dist(pointer, self._expect) < 3
            if moved > 4 and not expected and not head_moving:
                self._manual_until = t + 1.0
        self._last_pointer, self._expect = pointer, None
        if head_moving:
            self._head_until = t + 0.5
            self._intent = True          # the user is aiming: a following dwell is meant
        if obs.features is None or obs.confidence < s.min_confidence:
            self._reset_motion()
            return Decision("low", message=obs.reason or "Χαμηλή βεβαιότητα · μόνο έλεγχος με το κεφάλι")
        gx, gy = self.model.predict(obs.features)
        gx = min(max(gx, 0.0), self.screen[0] - 1.0); gy = min(max(gy, 0.0), self.screen[1] - 1.0)
        g = self.smoother(gx, gy, t)
        d = Decision("tracking", gaze=g)
        busy = t < self._manual_until or t < self._head_until
        # --- jump: gaze rests far from the pointer ---
        rest = 0.05 * self._short()
        if self._anchor is None or math.dist(g, self._anchor) > rest:
            self._anchor, self._anchor_t = g, t
        far = pointer is None or math.dist(g, pointer) > s.jump_fraction * self._short()
        if (far and not busy and t - self._anchor_t >= s.settle_ms / 1000 and t - self._last_jump >= s.cooldown_ms / 1000):
            target = g
            if s.snap_to_targets and targets:
                target = snap(g, targets, s.snap_radius_fraction * self._short())
            d.jump_to = (int(round(target[0])), int(round(target[1])))
            self._last_jump = t; self._expect = d.jump_to
            self._dwell_start = None; self._dwell_armed = True; self._intent = False
            return d
        # --- optional dwell click: still pointer, gaze resting on it ---
        intent = self._intent or not s.dwell_needs_head
        if (s.dwell_click and intent and pointer is not None and not busy
                and obs.confidence >= max(s.min_confidence, 0.7)):
            near = math.dist(g, pointer) <= s.dwell_radius_fraction * self._short()
            if near and self._dwell_armed and t - self._last_click > 1.5:
                if self._dwell_start is None:
                    self._dwell_start = t
                d.dwell = min(1.0, (t - self._dwell_start) / (s.dwell_ms / 1000))
                if d.dwell >= 1.0:
                    d.click = True; self._last_click = t; self._dwell_armed = False; self._dwell_start = None
                    self._intent = False
            else:
                self._dwell_start = None
                if not near:
                    self._dwell_armed = True     # re-armed only after the gaze leaves the spot
        else:
            self._dwell_start = None
        return d


def snap(point, boxes, radius):
    """Nearest target box (x, y, w, h) centre within radius of the point, else the point itself."""
    best, bd = point, radius
    for (x, y, w, h) in boxes:
        cx, cy = x + w / 2, y + h / 2
        dx = max(x - point[0], 0, point[0] - (x + w)); dy = max(y - point[1], 0, point[1] - (y + h))
        dist = math.hypot(dx, dy)
        if dist <= bd:
            if dist < bd or math.dist((cx, cy), point) < math.dist(best, point):
                best, bd = (cx, cy), dist
    return best
