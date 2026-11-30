"""ClearNotes pages carry the read-aloud bar outside the settings drawer, with every control labelled."""
import re

from unibridge import checks, readers, render
from unibridge.profiles import PROFILES


def _page() -> str:
    doc = readers.read_markdown("# Ορισμός\n\nΈνας γράφος. Έχει κορυφές.\n")
    return render.render(doc, PROFILES["dyslexia"], served=True, features={"tts": True})


def test_read_aloud_bar_is_visible_and_complete():
    html = _page()
    bar = html.split('<div class="tts"', 1)[1].split("</div>", 1)[0]
    assert "<details" not in html.split('<div class="tts"', 1)[0].split('class="toolbar"', 1)[1], "bar is not in the drawer"
    for name in ("play", "stop", "prev", "next", "prev-sec", "next-sec", "rate", "rate-out", "voice", "progress", "pos"):
        assert f'data-tts="{name}"' in bar, name
    for icon_button in re.findall(r"<button[^>]*data-tts=\"(?:prev|next|prev-sec|next-sec)\"[^>]*>", bar):
        assert "aria-label=" in icon_button
    assert "window.UBSpeech" in html or "UBSpeech" in html
    assert "localService" in html, "only on-device voices"


def test_page_with_read_aloud_bar_still_passes_output_checks():
    assert checks.check_output(_page()) == []
