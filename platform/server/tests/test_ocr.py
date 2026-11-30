"""Scanned PDFs (owner's synola.pdf): printed scans are read by the computer's own OCR; handwriting, which a
print recogniser turns into fragments, is refused in plain Greek, never shown as garbage. No Windows needed here."""
from unibridge import ocr, readers


def test_paragraphs_from_line_positions():
    L = lambda t, y, x=10: {"t": t, "x": x, "y": y, "h": 20}
    paras = ocr.paragraphs([L("Ένα σύνολο είναι μια συλ-", 0), L("λογή αντικειμένων.", 24),
                            L("Δεύτερη παράγραφος εδώ.", 80)])
    assert paras == ["Ένα σύνολο είναι μια συλλογή αντικειμένων.", "Δεύτερη παράγραφος εδώ."]


def test_handwriting_garbage_is_not_text():
    garbage = ["ύ νοΩα ανακ ε.Α)Ο3 δ ι 6υνοΩου < f 21 3 N Γενι 4 Ξ < % 'J α.) o i εταχ νοΩο C"] * 3
    assert not ocr.looks_like_text(garbage)
    good = ["Ένα σύνολο είναι μια συλλογή αντικειμένων τα οποία ονομάζονται στοιχεία του συνόλου και γράφουμε "
            "ότι ανήκουν σε αυτό όταν περιέχονται σε αυτό"]
    assert ocr.looks_like_text(good)


def _scanned_pdf():
    from pypdf import PdfWriter
    w = PdfWriter()
    w.add_blank_page(width=200, height=200)
    import io
    b = io.BytesIO(); w.write(b)
    return b.getvalue()


def test_scanned_pdf_uses_ocr_when_it_reads_real_words(monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda: True)
    monkeypatch.setattr(ocr, "ocr_pdf", lambda data: [(1, ["Κεφάλαιο Σύνολα", "Ένα σύνολο είναι μια συλλογή "
        "αντικειμένων τα οποία ονομάζονται στοιχεία του συνόλου και γράφουμε ότι ανήκουν σε αυτό πάντα"])])
    d = readers.read_any(_scanned_pdf(), "scan.pdf")
    assert d.reader == "windows-ocr" and readers.SCANNED_OCR in d.warnings
    assert "συλλογή" in " ".join(b.text for s in d.sections for b in s.blocks)
    assert readers.SCANNED_MARK not in d.warnings


def test_handwritten_or_no_ocr_says_so_plainly(monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda: True)
    monkeypatch.setattr(ocr, "ocr_pdf", lambda data: [(1, ["ύ νοΩα ανακ ε.Α)Ο3 δ"] * 10)])
    d = readers.read_any(_scanned_pdf(), "notes.pdf")
    assert readers.SCANNED_NO in d.warnings and readers.SCANNED_MARK not in d.warnings
    assert not any("Docling" in w or "DOCLING" in w for w in d.warnings)      # never an install instruction
    monkeypatch.setattr(ocr, "available", lambda: False)                     # Linux/Mac: same plain message
    assert readers.SCANNED_NO in readers.read_any(_scanned_pdf(), "notes.pdf").warnings
