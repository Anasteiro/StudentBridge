"""Camera → MediaPipe Face Landmarker → blendshape scores. Frames live only in memory for one step: never stored,
never sent (no network code exists in FacePilot Desktop). The model file is bundled with the app."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path


def resource(name: str) -> Path:
    """A file shipped with the app: next to the code, or inside the PyInstaller bundle."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    for p in (base / name, base / "models" / name, Path(__file__).resolve().parents[1] / "models" / name):
        if p.exists():
            return p
    raise FileNotFoundError(f"{name} λείπει (facepilot/models/{name}: τρέξε facepilot/setup.py)")


class CameraError(RuntimeError):
    pass


class Tracker:
    def __init__(self, camera: int = 0):
        import cv2
        import mediapipe as mp
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        self.cv2, self.mp = cv2, mp
        opts = vision.FaceLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=str(resource("face_landmarker.task"))),
            running_mode=vision.RunningMode.VIDEO, num_faces=1, output_face_blendshapes=True)
        self.detector = vision.FaceLandmarker.create_from_options(opts)
        backend = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY
        self.cam = cv2.VideoCapture(camera, backend)
        if not self.cam.isOpened():
            self.cam = cv2.VideoCapture(camera, cv2.CAP_ANY)
        if not self.cam.isOpened():
            self.detector.close()
            raise CameraError("Δεν βρέθηκε κάμερα (ή τη χρησιμοποιεί άλλο πρόγραμμα).")
        self.t0 = time.monotonic()
        self.last_ms = -1

    def read(self) -> tuple[float, dict | None]:
        ok, frame = self.cam.read()
        if not ok:
            raise CameraError("Η κάμερα σταμάτησε να στέλνει εικόνα.")
        rgb = self.cv2.cvtColor(self.cv2.flip(frame, 1), self.cv2.COLOR_BGR2RGB)
        t = time.monotonic() - self.t0
        ms = max(self.last_ms + 1, int(t * 1000))             # MediaPipe needs strictly increasing timestamps
        self.last_ms = ms
        res = self.detector.detect_for_video(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb), ms)
        del frame, rgb                                         # nothing kept
        if not res.face_blendshapes:
            return t, None
        return t, {c.category_name: c.score for c in res.face_blendshapes[0]}

    def close(self) -> None:
        try:
            self.cam.release()
        finally:
            self.detector.close()


class ReplayTracker:
    """Plays a recorded fixture (blendshape scores only, no images) at real speed: tests and `--demo`."""

    def __init__(self, fixture: str, path: Path | None = None, realtime: bool = True):
        p = path or Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "frames.json"
        self.frames = json.loads(p.read_text(encoding="utf-8"))[fixture]
        self.i, self.realtime, self.t0 = 0, realtime, time.monotonic()

    def read(self) -> tuple[float, dict | None]:
        if self.i >= len(self.frames):
            raise CameraError("τέλος εγγραφής")
        f = self.frames[self.i]
        self.i += 1
        if self.realtime:
            time.sleep(max(0.0, f["t"] - (time.monotonic() - self.t0)))
        return f["t"], f["bs"]

    def close(self) -> None:
        pass
