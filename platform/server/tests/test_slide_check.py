"""«Έλεγξε τις διαφάνειές μου»: a lecturer's deck, checked by code, findings in plain Greek."""
import io

from fastapi.testclient import TestClient

import app as server_app
from unibridge import readers, slide_check

client = TestClient(server_app.app)


def deck() -> bytes:
    from pptx import Presentation
    from pptx.util import Inches, Pt
    from PIL import Image
    prs = Presentation()
    s1 = prs.slides.add_slide(prs.slide_layouts[1])          # title + body
    s1.shapes.title.text = "Γράφοι"
    s1.placeholders[1].text = "Ένας γράφος έχει κορυφές και ακμές."
    s2 = prs.slides.add_slide(prs.slide_layouts[6])          # blank: no title
    tb = s2.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(4)).text_frame
    long = " ".join(["λέξη"] * 35) + "."
    tb.text = long
    tb.paragraphs[0].runs[0].font.size = Pt(12)
    img = io.BytesIO()
    Image.new("RGB", (40, 40), "white").save(img, "PNG")
    img.seek(0)
    s2.shapes.add_picture(img, Inches(1), Inches(5))
    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()


def test_findings_page_by_page():
    r = slide_check.check(deck(), "lecture.pptx", lambda d, n: readers.read_any(d, n))
    kinds = {(f["page"], f["kind"]) for f in r["findings"]}
    assert (2, "image_no_alt") in kinds and (2, "no_title") in kinds and (2, "long_sentence") in kinds
    assert (2, "small_font") in kinds and not any(p == 1 for p, _ in kinds)      # slide 1 is fine
    assert r["first"][0]["kind"] == "image_no_alt" and r["first"][0]["pages"] == [2]
    assert all(f["title"] and f["fix"] for f in r["findings"])


def test_api_upload_and_refusals():
    ok = client.post("/api/lecturer/check", files={"file": ("lecture.pptx", deck())})
    assert ok.status_code == 200 and ok.json()["counts"]["image_no_alt"] == 1
    assert client.post("/api/lecturer/check", files={"file": ("x.exe", b"MZ")}).status_code == 400
    assert client.post("/api/lecturer/check", files={"file": ("lecture.pptx", deck())},
                       headers={"Origin": "chrome-extension://abc"}).status_code == 403
    assert client.get("/api/lecturer/check/nope").status_code == 404


def test_pdf_without_image_extraction_says_so():
    from unibridge.model import Block, Document, Section
    doc = Document(title="x", source_name="x.pdf", source_type="pdf",
                   sections=[Section(title="Σελίδα 1", blocks=[Block(kind="paragraph", text="Κείμενο.")])])
    r = slide_check.check(b"", "x.pdf", lambda d, n: doc)
    assert r["images_checked"] is False and "ΔΕΝ σημαίνει" in r["method"]
