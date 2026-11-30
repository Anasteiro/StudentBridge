from unibridge import readers


def test_pptx_structure(samples):
    d = readers.read_any((samples / "διάλεξη_γράφοι.pptx").read_bytes(), "διάλεξη_γράφοι.pptx")
    assert d.title == "Διακριτά Μαθηματικά: Γράφοι"
    titles = [s.title for s in d.sections]
    assert titles[1] == "2. Βασικοί ορισμοί" and titles[5] == "6. Διαφάνεια 6"
    kinds = {b.kind for b in d.blocks()}
    assert {"paragraph", "list", "image", "table", "notes"} <= kinds
    img = next(b for b in d.blocks() if b.kind == "image")
    assert img.image.startswith("data:image/png;base64,") and img.alt_status == "missing"
    lst = next(b for b in d.blocks() if b.kind == "list")
    assert any(it.startswith("– ") for it in lst.items)      # sub-bullet kept as a level
    table = next(b for b in d.blocks() if b.kind == "table")
    assert table.rows[0] == ["Έννοια", "Κριτήριο", "Δυσκολία"]


def test_docx_structure(samples):
    d = readers.read_any((samples / "σημειώσεις_γράφοι.docx").read_bytes(), "σημειώσεις_γράφοι.docx")
    assert d.title == "Σημειώσεις: Θεωρία Γράφων"
    assert [s.title for s in d.sections] == ["Σημειώσεις: Θεωρία Γράφων", "Δέντρα", "Κύκλοι"]
    blocks = list(d.blocks())
    assert any(b.kind == "heading" and b.text == "Ιδιότητες" and b.level == 3 for b in blocks)
    assert any(b.kind == "list" and len(b.items) == 2 for b in blocks)
    assert any(b.kind == "image" for b in blocks)
    assert any(b.kind == "table" and b.rows[1] == ["n", "n - 1"] for b in blocks)


def test_transcript_drops_repeated_caption_lines(samples):
    d = readers.read_any((samples / "διάλεξη.vtt").read_bytes(), "διάλεξη.vtt")
    text = " ".join(b.text for b in d.blocks())
    assert text.count("Καλησπέρα") == 1 and "-->" not in text and "κύκλο Euler" in text


def test_markdown_and_docling_style_output():
    md = ("# Τίτλος\n\nΠρώτη παράγραφος\nσε δύο γραμμές.\n\n<!-- image -->\n![Image](data:image/png;base64,AAAA)\n\n"
          "## Ενότητα\n\n| Α | Β |\n|---|---|\n| 1 | 2 |\n\n1. ένα\n2. δύο\n")
    d = readers.read_markdown(md)
    assert d.title == "Τίτλος"
    assert d.sections[0].blocks[0].text == "Πρώτη παράγραφος σε δύο γραμμές."
    img = d.sections[0].blocks[1]
    assert img.kind == "image" and img.alt_status == "missing"      # "Image" is not a description
    sec = d.sections[1]
    assert sec.blocks[0].rows == [["Α", "Β"], ["1", "2"]]
    assert sec.blocks[1].ordered and sec.blocks[1].items == ["ένα", "δύο"]


def test_pdf_simple_reader():
    from pypdf import PdfWriter
    import io
    w = PdfWriter(); w.add_blank_page(width=200, height=200)
    buf = io.BytesIO(); w.write(buf)
    d = readers.read_any(buf.getvalue(), "κενό.pdf", use_docling="off")
    assert any("σαρωμένο" in x for x in d.warnings)     # no text -> tells the user it needs OCR


def test_old_greek_encoding_text():
    d = readers.read_any("Γεια σου κόσμε".encode("cp1253"), "παλιό.txt")
    assert d.sections[0].blocks[0].text == "Γεια σου κόσμε"


def test_unsupported_type():
    import pytest
    with pytest.raises(readers.UnsupportedFile):
        readers.read_any(b"x", "file.exe")


def test_office_placeholder_alt_text_is_not_a_description():
    assert readers._alt_status("Picture 3") == "missing"
    assert readers._alt_status("Εικόνα 2") == "missing"
    assert readers._alt_status("graph.png") == "missing"
    assert readers._alt_status("Γράφος με 5 κορυφές και 7 ακμές") == "author"
