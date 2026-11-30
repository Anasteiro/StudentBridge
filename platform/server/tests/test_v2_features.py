"""v0.2: word frequency, fonts, formulas/code, Word export, corrected originals, Greek voice."""
import io
import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from unibridge import checks, lexicon, office, readers
from unibridge.adapter import Adapter
from unibridge.profiles import PROFILES
from unibridge.render import font_faces, render
from unibridge.tts import TTS, document_texts


# ---------------------------------------------------------------- word frequency
def test_rare_words_greek():
    assert lexicon.AVAILABLE
    assert lexicon.is_rare("προσπίπτουν") and not lexicon.is_rare("φοιτητές")
    assert not lexicon.is_rare("ΕΚΠΑ") and not lexicon.is_rare("σπίτι")     # acronyms and short words never
    assert lexicon.rare_words("Οι ακμές προσπίπτουν. Προσπίπτουν!") == ["προσπίπτουν"]


def test_guard_rejects_harder_words():
    from unibridge.guards import check_rewrite
    orig = "Οι φοιτητές πρέπει να δηλώσουν το μάθημα στη γραμματεία του τμήματος μέχρι την Παρασκευή."
    harder = ("Οι φοιτητές οφείλουν να προβούν σε εγγραφή στο μάθημα, ενώπιον της γραμματειακής υποστήριξης, "
              "προθεσμιακώς έως την Παρασκευή.")
    v = check_rewrite(orig, harder)
    assert not v.ok and any("δύσκολες" in p for p in v.problems)


# ---------------------------------------------------------------- fonts, highlights, literal blocks
def test_fonts_are_embedded_with_greek():
    css = font_faces()
    assert "UB Didact Gothic" in css and "U+0370-03FF" in css and css.count("@font-face") >= 15


def test_render_marks_rare_words_glossary_and_formulas():
    d = readers.read_markdown("# Γράφοι\n\nΟι ακμές που προσπίπτουν σε μια κορυφή ορίζουν τον βαθμό, και Σ deg(v) = 2|E|.\n\n"
                              "```\nfor v in G:\n    print(v)\n```\n")
    d.sections[0].glossary = [("προσπίπτουν", "Ακουμπούν, συνδέονται.")]
    html = render(d, PROFILES["dyslexia"])
    assert 'class="gl" tabindex="0">προσπίπτουν<span class="tip">' in html
    assert '<span class="math">2|E|</span>.' in html
    assert '<figure class="literal"><pre tabindex="0"><code>for v in G:\n    print(v)</code></pre>' in html
    assert checks.check_output(html) == []


def test_sentences_wrapped_for_read_aloud():
    d = readers.read_markdown("# Α\n\nΠρώτη πρόταση. Δεύτερη πρόταση;\n")
    html = render(d, PROFILES["clean"])
    assert html.count('<span class="s">') >= 2


def test_partial_preview_banner():
    d = readers.read_markdown("# Α\n\nΚείμενο.\n")
    assert "Η προσαρμογή συνεχίζεται (1/4)" in render(d, PROFILES["clean"], partial=(1, 4))


def test_pptx_code_font_is_literal():
    from pptx import Presentation
    from pptx.util import Inches
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Κώδικας"
    tf = s.shapes.add_textbox(Inches(1), Inches(2), Inches(6), Inches(2)).text_frame
    tf.text = "x = x + 1  # αύξηση"
    tf.paragraphs[0].runs[0].font.name = "Consolas"
    buf = io.BytesIO(); prs.save(buf)
    d = readers.read_any(buf.getvalue(), "κώδικας.pptx")
    assert any(b.literal for b in d.blocks())


# ---------------------------------------------------------------- Word export and corrected originals
def test_docx_export_opens_and_keeps_structure(samples):
    import docx
    d = readers.read_any((samples / "διάλεξη_γράφοι.pptx").read_bytes(), "διάλεξη_γράφοι.pptx")
    Adapter(None).adapt(d, PROFILES["dyslexia"])
    data = office.export_docx(d, PROFILES["dyslexia"])
    w = docx.Document(io.BytesIO(data))
    text = "\n".join(p.text for p in w.paragraphs)
    assert "Βασικοί ορισμοί" in text and w.core_properties.title == d.title
    assert w.core_properties.language == "el-GR"
    assert len(w.tables) == 1 and w.tables[0].cell(0, 0).text == "Έννοια"
    assert len(w.inline_shapes) == 1


def test_fix_pptx_adds_draft_alt_title_and_stays_readable(samples):
    from pptx import Presentation
    raw = (samples / "διάλεξη_γράφοι.pptx").read_bytes()
    d = readers.read_any(raw, "διάλεξη_γράφοι.pptx")
    img = next(b for b in d.blocks() if b.kind == "image")
    img.alt, img.alt_status = "Γράφος με 5 κορυφές και 7 ακμές.", "draft"
    fixed, changes = office.fix_original(raw, "διάλεξη_γράφοι.pptx", d)
    prs = Presentation(io.BytesIO(fixed))
    descrs = [c.get("descr") for sl in prs.slides for c in sl.shapes._spTree.xpath(".//p:pic//p:cNvPr")]
    assert "Γράφος με 5 κορυφές και 7 ακμές. (δημιουργήθηκε αυτόματα)" in descrs
    assert prs.core_properties.title
    again = readers.read_any(fixed, "x.pptx")        # still a valid file our reader understands
    assert next(b for b in again.blocks() if b.kind == "image").alt_status == "draft"
    assert changes


def test_fix_docx_sets_language(samples):
    import docx
    raw = (samples / "σημειώσεις_γράφοι.docx").read_bytes()
    d = readers.read_any(raw, "σημειώσεις_γράφοι.docx")
    fixed, changes = office.fix_original(raw, "σημειώσεις_γράφοι.docx", d)
    assert docx.Document(io.BytesIO(fixed)).core_properties.language == "el-GR"
    assert any("γλώσσα" in c for c in changes)


# ---------------------------------------------------------------- Greek voice (with a fake Piper server)
def _wav(seconds=0.1, rate=22050):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"\x01\x00" * int(rate * seconds))
    return buf.getvalue()


class FakePiper(BaseHTTPRequestHandler):
    texts = []

    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        FakePiper.texts.append(body["text"])
        data = _wav()
        self.send_response(200); self.send_header("Content-Type", "audio/wav"); self.end_headers()
        self.wfile.write(data)


@pytest.fixture
def piper():
    srv = HTTPServer(("127.0.0.1", 0), FakePiper)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_tts_sentence_and_cache(piper, tmp_path):
    FakePiper.texts.clear()
    t = TTS(tmp_path, tmp_path / "c", base_url=piper)
    a = t.wav("Καλημέρα σας.")
    b = t.wav("Καλημέρα σας.")
    assert a == b and a[:4] == b"RIFF" and FakePiper.texts == ["Καλημέρα σας."]


def test_document_audio_is_mp3(piper, tmp_path, samples):
    d = readers.read_any((samples / "κείμενο.md").read_bytes(), "κείμενο.md")
    texts = document_texts(d)
    assert texts[0] == d.title
    data, ext = TTS(tmp_path, tmp_path / "c", base_url=piper).document_audio(texts[:3])
    import importlib.util
    expected = "mp3" if importlib.util.find_spec("lameenc") else "wav"     # MP3 needs the optional voice extras
    assert ext == expected and len(data) > 100


def test_tts_not_available_without_voice(tmp_path):
    assert not TTS(tmp_path, tmp_path / "c").available()
