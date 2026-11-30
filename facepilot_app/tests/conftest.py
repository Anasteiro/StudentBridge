"""Load MediaPipe and OpenCV once, before any test patches sys.modules. Several tests import `main` inside
patch.dict(sys.modules, ...), which removes every module imported inside the block when it ends; MediaPipe 0.10.x's
native bindings cannot be imported a second time in the same process."""
try:
    import cv2  # noqa: F401
    import mediapipe  # noqa: F401
    from mediapipe.tasks.python import vision  # noqa: F401
except ImportError:
    pass

# macOS: PyObjC cannot be reloaded either ("Reload of objc._objc detected"); load it, and the real pyautogui that
# imports it, once up front.
import platform  # noqa: E402

if platform.system() == "Darwin":
    try:
        import objc  # noqa: F401
        import AppKit  # noqa: F401
        import Foundation  # noqa: F401
        import Quartz  # noqa: F401
        import AVFoundation  # noqa: F401
        import ApplicationServices  # noqa: F401
        import pyautogui  # noqa: F401
    except Exception:  # noqa: BLE001  headless runner without a display: tests decide what to skip
        pass
