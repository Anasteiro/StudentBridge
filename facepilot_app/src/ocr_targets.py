"""Optional: text targets near the gaze, so a gaze jump can land on a word/button label instead of between them.

Only a small square of the screen around the estimated gaze is read (gaze narrows the search: the idea comes from
wolfmanstout/talon-gaze-ocr, Apache-2.0; no code from it is used). Recognition runs on this computer with the
operating system's own OCR:
  * Windows 10/11: Windows.Media.Ocr (WinRT) through the `winrt-*` packages. Tested.
  * macOS: Apple Vision (VNRecognizeTextRequest) through pyobjc. Written but NOT tested here (no Mac available);
    needs the Screen Recording permission. If anything is missing, the feature stays switched off.
The screenshot crop lives only in memory and is discarded after reading; nothing is saved or sent anywhere.
"""
from __future__ import annotations

import platform
import threading
import time

RADIUS = 220          # half side of the square read around the gaze, in screen pixels


class _WinRtOcr:
    def __init__(self):
        import asyncio  # noqa: F401
        from winrt.windows.media.ocr import OcrEngine
        # Greek first (StudentBridge's material is Greek; the Greek recogniser also reads Latin letters), else the
        # languages of the user's profile.
        greek = [lang for lang in OcrEngine.available_recognizer_languages if lang.language_tag.lower().startswith("el")]
        self.engine = (OcrEngine.try_create_from_language(greek[0]) if greek else None) or             OcrEngine.try_create_from_user_profile_languages()
        if self.engine is None:
            raise RuntimeError("no OCR language installed")

    def recognize(self, image):
        import asyncio
        from winrt.windows.graphics.imaging import BitmapPixelFormat, SoftwareBitmap
        from winrt.windows.storage.streams import DataWriter

        img = image.convert("RGBA")
        writer = DataWriter()
        writer.write_bytes(img.tobytes())
        bmp = SoftwareBitmap(BitmapPixelFormat.RGBA8, img.width, img.height)
        bmp.copy_from_buffer(writer.detach_buffer())

        async def run():
            return await self.engine.recognize_async(bmp)

        res = asyncio.run(run())
        out = []
        for line in res.lines:
            for w in line.words:
                r = w.bounding_rect
                out.append((float(r.x), float(r.y), float(r.width), float(r.height), w.text))
        return out


class _VisionOcr:            # macOS, untested in this environment
    def __init__(self):
        import Vision  # noqa: F401  (pyobjc-framework-Vision)
        import Quartz  # noqa: F401

    def recognize(self, image):
        import io

        import Quartz
        import Vision
        from Foundation import NSData

        buf = io.BytesIO(); image.save(buf, "PNG")
        data = NSData.dataWithBytes_length_(buf.getvalue(), len(buf.getvalue()))
        src = Quartz.CGImageSourceCreateWithData(data, None)
        cg = Quartz.CGImageSourceCreateImageAtIndex(src, 0, None)
        req = Vision.VNRecognizeTextRequest.alloc().init()
        req.setRecognitionLanguages_(["el-GR", "en-US"])
        handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(cg, None)
        handler.performRequests_error_([req], None)
        out, w, h = [], image.width, image.height
        for obs in req.results() or []:
            text = obs.topCandidates_(1)[0].string()
            bb = obs.boundingBox()       # normalised, origin bottom-left
            out.append((bb.origin.x * w, (1 - bb.origin.y - bb.size.height) * h, bb.size.width * w, bb.size.height * h, text))
        return out


def make_backend():
    try:
        if platform.system() == "Windows":
            return _WinRtOcr()
        if platform.system() == "Darwin":
            return _VisionOcr()
    except Exception:  # noqa: BLE001  missing package, no OCR language, no permission
        return None
    return None


def to_screen_boxes(words, left, top, scale=1.0):
    """Crop-relative word boxes → screen boxes (x, y, w, h); tiny/empty words dropped."""
    out = []
    for (x, y, w, h, text) in words:
        if not str(text).strip() or w < 4 or h < 4:
            continue
        out.append((left + x / scale, top + y / scale, w / scale, h / scale))
    return out


class TargetReader:
    """Reads text boxes around a point in the background; the newest result is kept for a few seconds."""

    def __init__(self, backend, grab=None, ttl=3.0):
        self.backend, self.ttl = backend, ttl
        self.grab = grab or _grab
        self._boxes, self._at, self._centre = [], 0.0, None
        self._busy = False
        self._lock = threading.Lock()

    def request(self, point):
        with self._lock:
            if self._busy:
                return False
            if self._centre and time.monotonic() - self._at < 0.5 and \
                    abs(point[0] - self._centre[0]) < RADIUS / 2 and abs(point[1] - self._centre[1]) < RADIUS / 2:
                return False
            self._busy = True
        threading.Thread(target=self._run, args=(tuple(point),), daemon=True).start()
        return True

    def _run(self, point):
        try:
            left, top = max(0, int(point[0] - RADIUS)), max(0, int(point[1] - RADIUS))
            img = self.grab((left, top, left + 2 * RADIUS, top + 2 * RADIUS))
            boxes = to_screen_boxes(self.backend.recognize(img), left, top) if img is not None else []
            with self._lock:
                self._boxes, self._at, self._centre = boxes, time.monotonic(), point
        except Exception:  # noqa: BLE001  OCR must never break pointer control
            pass
        finally:
            with self._lock:
                self._busy = False

    def cached_boxes(self):
        with self._lock:
            return list(self._boxes) if time.monotonic() - self._at < self.ttl else []


def _grab(bbox):
    from PIL import ImageGrab
    return ImageGrab.grab(bbox=bbox, all_screens=False)


def make_reader():
    b = make_backend()
    return TargetReader(b) if b is not None else None
