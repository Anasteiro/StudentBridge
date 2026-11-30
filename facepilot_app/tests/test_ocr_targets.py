"""Optional OCR targets: crop → screen boxes, background reading never blocks, and (on Windows with an OCR language)
the real system OCR finds Greek words in a rendered image."""
import platform
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import ocr_targets as O  # noqa: E402


def test_to_screen_boxes_offsets_and_filters():
    words = [(10, 20, 40, 12, "Αρχείο"), (0, 0, 2, 2, "x"), (50, 20, 30, 12, "  ")]
    assert O.to_screen_boxes(words, 100, 200) == [(110, 220, 40, 12)]


class FakeBackend:
    def recognize(self, image):
        time.sleep(0.05)
        return [(5, 5, 30, 10, "OK")]


def test_reader_runs_in_background_and_caches():
    r = O.TargetReader(FakeBackend(), grab=lambda bbox: object())
    assert r.request((500, 500)) is True
    assert r.request((500, 500)) is False, "one read at a time"
    for _ in range(50):
        if r.cached_boxes():
            break
        time.sleep(0.02)
    assert r.cached_boxes() == [(285, 285, 30, 10)]


def test_reader_survives_backend_errors():
    class Boom:
        def recognize(self, image):
            raise RuntimeError("x")
    r = O.TargetReader(Boom(), grab=lambda bbox: object())
    r.request((1, 1)); time.sleep(0.1)
    assert r.cached_boxes() == []


@pytest.mark.skipif(platform.system() != "Windows" or O.make_backend() is None, reason="needs Windows OCR")
def test_windows_ocr_reads_greek_text():
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (440, 120), "white")
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype("arial.ttf", 36)
    d.text((20, 30), "Αποθήκευση αρχείου", fill="black", font=font)
    words = O.make_backend().recognize(img)
    text = " ".join(w[4] for w in words)
    assert "Αποθήκευση" in text, text
    assert all(w[2] > 10 and w[3] > 10 for w in words)
