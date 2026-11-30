"""Readers: every input format -> one Document (see model.py).

Fast, light readers are always available (python-pptx, python-docx, pypdf). For PDFs, IBM's Docling is used
when it is installed (setup_docling.bat), because it understands page layout, reading order and tables far
better than plain text extraction. If Docling is missing or fails, we fall back - the tool never stops working
because an optional part is absent.

Design rule taken from Equalify Reflow: don't try to *repair* a PDF. Extract the content and rebuild it in a
format that is accessible by nature (HTML).
"""
from __future__ import annotations

import base64
import io
import logging
import re
import unicodedata
from pathlib import Path

from .model import Block, Document, Section

log = logging.getLogger("unibridge.readers")

MAX_IMAGE_SIDE = 1400          # px; bigger pictures are scaled down so the output page stays light
BROWSER_IMAGE_TYPES = {"image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml"}
SUPPORTED = {".pptx", ".docx", ".pdf", ".txt", ".md", ".vtt", ".srt"}


class UnsupportedFile(ValueError):
    pass


# ---------------------------------------------------------------------------------------------- helpers

def _clean(s: str) -> str:
    s = s.replace(" ", " ").replace("\x0b", " ").replace("\t", " ")
    return re.sub(r"[ ]{2,}", " ", s).strip()


# LaTeX/beamer PDFs put the Greek accent BEFORE a capital as a separate glyph ("΄Αλγεβρα") and leak icon-font
# glyph names ("/hand-point-right"). Fixed here so every reader, the adapter and the signer see normal Greek.
_SPACING_ACCENT = re.compile(r"[΄´ʹ]\s?([ΑΕΗΙΟΥΩ])")
_ICON_TOKEN = re.compile(r"(?<!\S)/[a-z]{2,}(?:-[a-z0-9]+)+(?![A-Za-z0-9/_-])\s?")   # may be glued to the next word


_VEC_ARROW = re.compile("⃗(\\w)")             # \vec{a}: the arrow comes out BEFORE its letter
_PRIVATE_USE = re.compile("[-]")       # TeX extension glyphs (big matrix brackets): boxes in any font


def fix_pdf_text(s: str) -> str:
    s = _SPACING_ACCENT.sub(lambda m: unicodedata.normalize("NFC", m.group(1) + "́"), s)
    s = _VEC_ARROW.sub(lambda m: m.group(1) + "⃗", s)   # combining mark after its base: a⃗1
    s = s.replace("⁄=", "≠")                              # \neq extracted as fraction slash + "="
    s = _PRIVATE_USE.sub(" ", s)
    return _ICON_TOKEN.sub("", s)


def _repeated_lines(pages: list[list[str]]) -> set[str]:
    """Running headers/footers ("Name (site) Course 3 / 8"): lines that come back on at least 40 % of the pages
    (numbers ignored). Only for documents of 4+ pages, so a short handout keeps everything."""
    if len(pages) < 4:
        return set()
    seen: dict[str, int] = {}
    for lines in pages:
        for key in {_chrome_key(ln) for ln in lines if len(ln.strip()) >= 8}:
            seen[key] = seen.get(key, 0) + 1
    return {k for k, n in seen.items() if n >= max(3, 0.4 * len(pages))}


def _chrome_key(line: str) -> str:
    """Exact text, except that a page counter ("3 / 8", "12/40") is ignored. Other numbers count, so slide titles
    like "Παράδειγμα 1", "Παράδειγμα 2" are never mistaken for a footer."""
    s = line.strip()
    return re.sub(r"\d+", "#", s) if re.search(r"\d+\s*/\s*\d+\s*$", s) else s


def _content(raw: str, chrome: set[str]) -> str:
    return " ".join(w for ln in raw.splitlines() if _chrome_key(ln) not in chrome
                    for w in ln.split() if not re.fullmatch(r"\d{1,4}", w))


def _overlay_of_next(raws: list[str], i: int, chrome: set[str]) -> bool:
    """True when page i is an earlier build of page i+1 (beamer \\pause / overlays): all its words come first on the
    next page (≥ 95 % of its words, counted with repeats). Only the complete slide is kept, so the same bullet is
    not read, adapted and signed 4 times."""
    if i + 1 >= len(raws):
        return False
    from collections import Counter
    a, b = Counter(_content(raws[i], chrome).split()), Counter(_content(raws[i + 1], chrome).split())
    na, nb = sum(a.values()), sum(b.values())
    if na < 4 or nb <= na:
        return False
    return sum((a & b).values()) >= 0.95 * na


def image_data_uri(blob: bytes, content_type: str) -> str:
    """Turn picture bytes into a data: URI the browser can show. Converts formats browsers can't show
    (TIFF, BMP, ...) to PNG and scales very large pictures down. Returns '' when it can't be shown (EMF/WMF)."""
    ct = (content_type or "").lower()
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(blob))
        needs_resize = max(im.size) > MAX_IMAGE_SIDE
        if needs_resize or ct not in BROWSER_IMAGE_TYPES:
            im.thumbnail((MAX_IMAGE_SIDE, MAX_IMAGE_SIDE))
            out = io.BytesIO()
            if im.mode in ("RGBA", "LA", "P"):
                im.save(out, "PNG", optimize=True)
                ct = "image/png"
            else:
                im.convert("RGB").save(out, "JPEG", quality=85)
                ct = "image/jpeg"
            blob = out.getvalue()
    except Exception:
        if ct not in BROWSER_IMAGE_TYPES:
            return ""   # e.g. EMF/WMF vector drawings from old Office files
    return f"data:{ct};base64,{base64.b64encode(blob).decode()}"


MONO_FONTS = ("consolas", "courier", "menlo", "monaco", "fira code", "fira mono", "source code", "cascadia",
              "lucida console", "dejavu sans mono", "jetbrains", "ubuntu mono", "roboto mono")
_CODE_WORDS = re.compile(r"(^|[\s(])(def|return|for|while|if|else|int|void|printf|print|import|include|class|"
                         r"public|static|let|const|var|function|begin|end|then)\b")
_MATH_SYMBOLS = set("=≤≥<>∑∏∫√^∈∉∀∃→⇒⇔↔⊆⊂⊇∪∩¬∧∨≡≠≈∞∆∂{}[]|+*/_")


def is_literal(text: str, mono_font: bool = False) -> bool:
    """A formula or a piece of code: must be shown exactly, never rewritten."""
    t = text.strip()
    if not t:
        return False
    if mono_font:
        return True
    greek_words = len(re.findall(r"[\u0370-\u03ff\u1f00-\u1fff]{2,}", t))
    symbols = sum(1 for c in t if c in _MATH_SYMBOLS)
    if greek_words <= 2 and symbols >= 2 and symbols / max(1, len(t.replace(" ", ""))) >= 0.12:
        return True                                  # e.g.  Σ deg(v) = 2|E|
    if greek_words <= 1 and (t.endswith((";", "{", "}", ":")) or "==" in t or "->" in t) and _CODE_WORDS.search(t):
        return True                                  # e.g.  for i in range(n):
    return False


def _alt_status(alt: str) -> str:
    a = (alt or "").strip().lower()
    # Office auto-fills things like "Picture 3" / "Εικόνα 3" / file names: that is not a description.
    if not a or re.fullmatch(r"(picture|image|εικόνα|graphic|γραφικό|content placeholder|θέση περιεχομένου)\s*\d*", a) \
            or re.search(r"\.(png|jpe?g|gif|bmp|emf|wmf|tiff?)$", a):
        return "missing"
    if "automatically generated" in a or "δημιουργήθηκε αυτόματα" in a:
        return "draft"
    return "author"


# ---------------------------------------------------------------------------------------------- PowerPoint

def read_pptx(data: bytes, name: str) -> Document:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE, PP_PLACEHOLDER

    prs = Presentation(io.BytesIO(data))
    doc = Document(title=Path(name).stem, source_name=name, source_type="pptx", reader="python-pptx")

    def shape_alt(shape) -> str:
        found = shape._element.xpath(".//p:cNvPr")
        return _clean(found[0].get("descr", "")) if found else ""

    def walk(shapes):
        """Shapes in reading order: top-to-bottom, then left-to-right (rows grouped within ~1/2 cm)."""
        def key(s):
            top = s.top if s.top is not None else 0
            left = s.left if s.left is not None else 0
            return (round(top / 180000), left)
        for s in sorted(shapes, key=key):
            if s.shape_type == MSO_SHAPE_TYPE.GROUP:
                yield from walk(s.shapes)
            else:
                yield s

    for n, slide in enumerate(prs.slides, start=1):
        sec = Section(title="")
        title_shape = slide.shapes.title
        if title_shape is not None and title_shape.has_text_frame:
            sec.title = _clean(title_shape.text_frame.text)
        for shape in walk(slide.shapes):
            if title_shape is not None and shape.shape_id == title_shape.shape_id:
                continue
            if shape.is_placeholder and shape.placeholder_format.type in (
                    PP_PLACEHOLDER.SLIDE_NUMBER, PP_PLACEHOLDER.DATE, PP_PLACEHOLDER.FOOTER):
                continue
            if getattr(shape, "has_table", False) and shape.has_table:
                rows = [[_clean(c.text) for c in r.cells] for r in shape.table.rows]
                if any(any(c for c in r) for r in rows):
                    sec.blocks.append(Block(kind="table", rows=rows))
                continue
            if shape.shape_type == MSO_SHAPE_TYPE.PICTURE or (
                    shape.is_placeholder and hasattr(shape, "image")):
                try:
                    uri = image_data_uri(shape.image.blob, shape.image.content_type)
                except Exception:
                    uri = ""
                alt = shape_alt(shape)
                sec.blocks.append(Block(kind="image", image=uri, alt=alt if _alt_status(alt) != "missing" else "",
                                        alt_status=_alt_status(alt)))
                continue
            if getattr(shape, "has_chart", False) and shape.has_chart:
                chart = shape.chart
                title = _clean(chart.chart_title.text_frame.text) if chart.has_title else ""
                sec.blocks.append(Block(kind="image", image="", alt=f"Γράφημα: {title}" if title else "",
                                        alt_status="draft" if title else "missing"))
                continue
            if not shape.has_text_frame:
                continue
            raw = []
            for p in shape.text_frame.paragraphs:
                t = _clean("".join(r.text for r in p.runs) or p.text)
                fonts = [(r.font.name or "").lower() for r in p.runs if r.text.strip()]
                mono = bool(fonts) and all(any(m in f for m in MONO_FONTS) for f in fonts)
                raw.append((p.level, t, mono))
            literal = [(t, mono) for _, t, mono in raw if t and is_literal(t, mono)]
            paras = [(lvl, t) for lvl, t, mono in raw if t and not is_literal(t, mono)]
            for t, _ in literal:
                sec.blocks.append(Block(kind="paragraph", text=t, literal=True))
            if not paras:
                continue
            is_body = shape.is_placeholder and shape.placeholder_format.type in (
                PP_PLACEHOLDER.BODY, PP_PLACEHOLDER.OBJECT, PP_PLACEHOLDER.SUBTITLE)
            if is_body and shape.placeholder_format.type == PP_PLACEHOLDER.SUBTITLE:
                sec.blocks.append(Block(kind="paragraph", text=" ".join(t for _, t in paras)))
            elif len(paras) > 1 and (is_body or any(lvl > 0 for lvl, _ in paras)):
                # Sub-bullets are indented with an en dash so the hierarchy is not lost.
                sec.blocks.append(Block(kind="list", items=[("– " * lvl) + t for lvl, t in paras]))
            else:
                for _, t in paras:
                    sec.blocks.append(Block(kind="paragraph", text=t))
        if slide.has_notes_slide:
            notes = _clean(slide.notes_slide.notes_text_frame.text) if slide.notes_slide.notes_text_frame else ""
            if notes:
                sec.blocks.append(Block(kind="notes", text=notes))
        if not sec.title:
            sec.title = f"Διαφάνεια {n}"
        sec.title = f"{n}. {sec.title}" if not sec.title.startswith(f"{n}.") else sec.title
        doc.sections.append(sec)
    if prs.core_properties.title:
        doc.title = prs.core_properties.title
    elif doc.sections and doc.sections[0].title:
        doc.title = re.sub(r"^1\.\s*", "", doc.sections[0].title)
    return doc


# ---------------------------------------------------------------------------------------------- Word

_HEADING_STYLE = re.compile(r"^(heading|επικεφαλίδα|title|τίτλος)\s*(\d)?", re.I)


def read_docx(data: bytes, name: str) -> Document:
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    d = docx.Document(io.BytesIO(data))
    doc = Document(title=Path(name).stem, source_name=name, source_type="docx", reader="python-docx")
    sec = Section()
    doc.sections.append(sec)
    pending_list: Block | None = None

    def flush_list():
        nonlocal pending_list
        if pending_list and pending_list.items:
            sec.blocks.append(pending_list)
        pending_list = None

    def images_in(p) -> list[Block]:
        out = []
        for drawing in p._element.xpath(".//w:drawing"):
            blips = drawing.xpath(".//a:blip")
            props = drawing.xpath(".//wp:docPr")
            alt = _clean(props[0].get("descr", "")) if props else ""
            if not blips:
                continue
            rid = blips[0].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed")
            uri = ""
            try:
                part = d.part.related_parts[rid]
                uri = image_data_uri(part.blob, part.content_type)
            except Exception:
                pass
            st = _alt_status(alt)
            out.append(Block(kind="image", image=uri, alt=alt if st != "missing" else "", alt_status=st))
        return out

    for el in d.element.body.iterchildren():
        tag = el.tag.split("}")[-1]
        if tag == "tbl":
            flush_list()
            t = Table(el, d)
            rows = []
            for r in t.rows:
                cells, last = [], None
                for c in r.cells:            # merged cells repeat; keep each once
                    if c._tc is last:
                        continue
                    last = c._tc
                    cells.append(_clean(c.text))
                rows.append(cells)
            if any(any(c for c in r) for r in rows):
                sec.blocks.append(Block(kind="table", rows=rows))
            continue
        if tag != "p":
            continue
        p = Paragraph(el, d)
        pics = images_in(p)
        text = _clean(p.text)
        style = (p.style.name if p.style is not None else "") or ""
        m = _HEADING_STYLE.match(style)
        if m and text:
            flush_list()
            level = 1 if m.group(1).lower() in ("title", "τίτλος") else int(m.group(2) or 1)
            if level <= 2:
                if m.group(1).lower() in ("title", "τίτλος"):
                    doc.title = text
                if sec.blocks or sec.title:
                    sec = Section(title=text)
                    doc.sections.append(sec)
                else:
                    sec.title = text
            else:
                sec.blocks.append(Block(kind="heading", text=text, level=min(6, level)))
            continue
        run_fonts = [(r.font.name or "").lower() for r in p.runs if r.text.strip()]
        mono = (bool(run_fonts) and all(any(m in f for m in MONO_FONTS) for f in run_fonts)) or \
            any(k in style.lower() for k in ("code", "κώδικ", "html preformatted"))
        if text and is_literal(p.text, mono):
            flush_list()
            sec.blocks.append(Block(kind="paragraph", text=p.text.strip(), literal=True))
            sec.blocks.extend(pics)
            continue
        is_list = el.pPr is not None and el.pPr.numPr is not None or "list" in style.lower() or "λίστα" in style.lower()
        if text and is_list:
            if pending_list is None:
                pending_list = Block(kind="list", ordered="number" in style.lower() or "αρίθμ" in style.lower())
            pending_list.items.append(text)
        elif text:
            flush_list()
            sec.blocks.append(Block(kind="paragraph", text=text))
        if pics:
            flush_list()
            sec.blocks.extend(pics)
    flush_list()
    if d.core_properties.title:
        doc.title = d.core_properties.title
    doc.sections = [s for s in doc.sections if s.blocks or s.title]
    for s in doc.sections:
        if not s.title:
            s.title = doc.title
    return doc


# ---------------------------------------------------------------------------------------------- PDF

def _docling_available() -> bool:
    try:
        import docling  # noqa: F401
        return True
    except Exception:
        return False


SCANNED_MARK = "__scanned__"
SCANNED_OCR = ("Το PDF είναι σαρωμένο: το κείμενο διαβάστηκε με αναγνώριση κειμένου σε αυτόν τον υπολογιστή και μπορεί "
               "να έχει λάθη. Το πρωτότυπο αρχείο είναι πάντα διαθέσιμο.")
SCANNED_NO = ("Αυτό το PDF είναι εικόνες σελίδων (σαρωμένο ή χειρόγραφο) και δεν διαβάστηκε αξιόπιστα σε αυτόν τον "
              "υπολογιστή: η αναγνώριση κειμένου διαβάζει τυπωμένο κείμενο, όχι χειρόγραφα. Το πρωτότυπο αρχείο είναι "
              "πάντα διαθέσιμο.")


def _ocr_scanned(data: bytes, name: str, plain: Document) -> Document:
    """A scanned PDF: printed pages through the computer's own OCR; anything unreadable (handwriting) is said plainly."""
    from . import ocr
    plain.warnings = [w for w in plain.warnings if w != SCANNED_MARK]
    if ocr.available():
        try:
            pages = ocr.ocr_pdf(data)
            paras = [x for _, ps in pages for x in ps]
            if ocr.looks_like_text(paras):
                md = "\n\n".join(f"## Σελίδα {n}\n\n" + "\n\n".join(ps) for n, ps in pages if ps)
                doc = read_markdown(md, plain.title or Path(name).stem, source_type="pdf")
                doc.source_name, doc.reader = name, "windows-ocr"
                doc.warnings.append(SCANNED_OCR)
                return doc
        except Exception as e:
            log.warning("OCR failed on %s: %s", name, e)
    plain.warnings.append(SCANNED_NO)
    return plain


def read_pdf(data: bytes, name: str, use_docling: str = "auto", docling_ocr: bool = False) -> Document:
    if use_docling != "off" and _docling_available():
        try:
            return read_with_docling(data, name, ocr=docling_ocr)
        except Exception as e:  # never let the optional reader take the tool down
            log.warning("Docling failed on %s, using the simple PDF reader: %s", name, e)
            doc = read_pdf_simple(data, name)
            if SCANNED_MARK in doc.warnings:
                return _ocr_scanned(data, name, doc)
            doc.warnings.append("Ο προηγμένος αναγνώστης PDF (Docling) απέτυχε· χρησιμοποιήθηκε ο απλός.")
            return doc
    doc = read_pdf_simple(data, name)
    if SCANNED_MARK in doc.warnings:
        return _ocr_scanned(data, name, doc)
    if use_docling != "off":
        # Student-facing: what it means for them, never an install instruction (owner review).
        doc.warnings.append("Σε πίνακες και σε σελίδες με στήλες, η σειρά του κειμένου μπορεί να μην είναι ακριβώς "
                            "όπως στο πρωτότυπο. Το πρωτότυπο αρχείο είναι πάντα διαθέσιμο.")
    return doc


_BULLET = re.compile(r"^\s*([•▪●◦‣\-–*]|\d+[.)])\s+")


def read_pdf_simple(data: bytes, name: str) -> Document:
    from pypdf import PdfReader

    r = PdfReader(io.BytesIO(data))
    doc = Document(title=Path(name).stem, source_name=name, source_type="pdf", reader="pypdf")
    if r.metadata and r.metadata.title:
        doc.title = _clean(str(r.metadata.title))
    total_chars = 0
    raws = [fix_pdf_text(page.extract_text() or "") for page in r.pages]
    chrome = _repeated_lines([x.splitlines() for x in raws])
    for n, raw in enumerate(raws, start=1):
        total_chars += len(raw.strip())
        if _overlay_of_next(raws, n - 1, chrome):
            continue              # beamer step-by-step slide: the next page shows the same and more
        sec = Section(title=f"Σελίδα {n}")
        para: list[str] = []
        items: list[str] = []

        def end_para():
            if para:
                sec.blocks.append(Block(kind="paragraph", text=_clean(" ".join(para))))
                para.clear()

        def end_list():
            if items:
                sec.blocks.append(Block(kind="list", items=list(items)))
                items.clear()

        lines = [ln.rstrip() for ln in raw.splitlines()]
        for i, ln in enumerate(lines):
            s = ln.strip()
            if not s:
                end_para(); end_list()
                continue
            if chrome and _chrome_key(s) in chrome:
                continue          # running header/footer
            if re.fullmatch(r"\d{1,4}", s) and (i == 0 or i == len(lines) - 1):
                continue          # page number
            if _BULLET.match(s):
                end_para()
                items.append(_clean(_BULLET.sub("", s)))
                continue
            if items and not para:
                items[-1] = _clean(items[-1] + " " + s)
                continue
            if para and para[-1].endswith("-") and s[:1].islower():
                para[-1] = para[-1][:-1] + s       # word hyphenated across lines
            else:
                para.append(s)
            # a short line ending a sentence closes the paragraph
            if s.endswith((".", ":", "!", ";", "?")) and len(s) < 60:
                end_para()
        end_para(); end_list()
        if sec.blocks:
            doc.sections.append(sec)
    if len(r.pages) and total_chars < 40 * len(r.pages):
        doc.warnings.append(SCANNED_MARK)
    return doc


def read_with_docling(data: bytes, name: str, ocr: bool = False) -> Document:
    """PDF (or anything Docling reads) -> Markdown with embedded pictures -> our Document.
    Going through Markdown keeps us independent of Docling's internal classes, which change between versions."""
    import tempfile

    from docling.datamodel.base_models import InputFormat
    from docling.datamodel.pipeline_options import PdfPipelineOptions
    from docling.document_converter import DocumentConverter, PdfFormatOption
    from docling_core.types.doc import ImageRefMode

    opts = PdfPipelineOptions()
    opts.do_ocr = ocr
    opts.generate_picture_images = True
    opts.images_scale = 1.5
    if ocr:
        try:
            from docling.datamodel.pipeline_options import EasyOcrOptions
            opts.ocr_options = EasyOcrOptions(lang=["el", "en"])
        except Exception:
            pass
    conv = DocumentConverter(format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=opts)})
    suffix = Path(name).suffix or ".pdf"
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / f"input{suffix}"
        p.write_bytes(data)
        result = conv.convert(str(p))
    md = result.document.export_to_markdown(image_mode=ImageRefMode.EMBEDDED)
    doc = read_markdown(md, name, source_type="pdf")
    doc.reader = "docling"
    return doc


# ---------------------------------------------------------------------------------------------- text / Markdown

_MD_IMAGE = re.compile(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$")


def read_markdown(text: str, name: str = "Κείμενο", source_type: str = "text") -> Document:
    """Plain text or Markdown (what people paste, and what Docling produces)."""
    doc = Document(title=Path(name).stem if "." in name else name, source_name=name, source_type=source_type,
                   reader="markdown")
    sec = Section()
    doc.sections.append(sec)
    para: list[str] = []
    lst: Block | None = None
    table: list[list[str]] = []

    def end_para():
        if para:
            t = _clean(" ".join(para))
            sec.blocks.append(Block(kind="paragraph", text=t, literal=is_literal(t)))
            para.clear()

    def end_list():
        nonlocal lst
        if lst and lst.items:
            sec.blocks.append(lst)
        lst = None

    def end_table():
        if table:
            sec.blocks.append(Block(kind="table", rows=[list(r) for r in table]))
            table.clear()

    fence: list[str] | None = None
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.rstrip()
        s = line.strip()
        if s.startswith("```"):
            if fence is None:
                end_para(); end_list(); end_table()
                fence = []
            else:
                if fence:
                    sec.blocks.append(Block(kind="paragraph", text="\n".join(fence), literal=True))
                fence = None
            continue
        if fence is not None:
            fence.append(line)
            continue
        if s.startswith("<!--") and s.endswith("-->"):
            continue  # Docling leaves markers like <!-- image -->
        if not s:
            end_para(); end_list(); end_table()
            continue
        if s.startswith("|") and s.endswith("|"):
            end_para(); end_list()
            cells = [_clean(c) for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue   # the |---|---| separator line
            table.append(cells)
            continue
        end_table()
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            end_para(); end_list()
            level, title = len(m.group(1)), _clean(m.group(2).strip("# "))
            if level <= 2:
                if not doc.sections[0].blocks and not doc.sections[0].title and level == 1 and doc.title in ("Κείμενο", ""):
                    doc.title = title
                if sec.blocks or sec.title:
                    sec = Section(title=title)
                    doc.sections.append(sec)
                else:
                    sec.title = title
            else:
                sec.blocks.append(Block(kind="heading", text=title, level=level))
            continue
        m = _MD_IMAGE.match(s)
        if m:
            end_para(); end_list()
            alt, src = m.group(1).strip(), m.group(2)
            st = _alt_status(alt)
            sec.blocks.append(Block(kind="image", image=src if src.startswith("data:image") else "",
                                    alt=alt if st != "missing" else "", alt_status=st))
            continue
        m = re.match(r"^([-*+•]|\d+[.)])\s+(.*)$", s)
        if m:
            end_para()
            ordered = m.group(1)[0].isdigit()
            if lst is None:
                lst = Block(kind="list", ordered=ordered)
            indent = (len(line) - len(line.lstrip())) // 2
            lst.items.append(("– " * indent) + _clean(m.group(2)))
            continue
        if lst is not None and line.startswith("  "):
            lst.items[-1] = _clean(lst.items[-1] + " " + s)
            continue
        end_list()
        para.append(re.sub(r"(\*\*|__)(.+?)\1", r"\2", s))
    end_para(); end_list(); end_table()
    doc.sections = [s for s in doc.sections if s.blocks or s.title]
    for s in doc.sections:
        if not s.title:
            s.title = doc.title
    return doc


# ---------------------------------------------------------------------------------------------- transcripts

def read_transcript(text: str, name: str) -> Document:
    """WebVTT / SRT subtitles (e.g. from SignBridge or a lecture recording) -> readable paragraphs.
    Auto-captions repeat each line while it is being built, so consecutive repeats are dropped."""
    lines: list[str] = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        s = raw.strip()
        if (not s or s.upper().startswith(("WEBVTT", "NOTE", "STYLE", "REGION", "KIND:", "LANGUAGE:"))
                or re.fullmatch(r"\d+", s) or "-->" in s):
            continue
        s = _clean(re.sub(r"<[^>]+>", "", s))
        if not s:
            continue
        if lines and (s == lines[-1] or lines[-1].endswith(s)):
            continue
        if lines and s.startswith(lines[-1]):
            lines[-1] = s
            continue
        lines.append(s)
    from .greek import split_sentences
    sents = split_sentences(" ".join(lines))
    doc = Document(title=Path(name).stem, source_name=name, source_type="transcript", reader="transcript")
    sec = Section(title="Απομαγνητοφώνηση")
    for i in range(0, len(sents), 5):
        sec.blocks.append(Block(kind="paragraph", text=" ".join(sents[i:i + 5])))
    doc.sections.append(sec)
    return doc


# ---------------------------------------------------------------------------------------------- dispatch

def read_any(data: bytes, name: str, *, use_docling: str = "auto", docling_ocr: bool = False) -> Document:
    ext = Path(name).suffix.lower()
    if ext not in SUPPORTED:
        raise UnsupportedFile(f"Δεν υποστηρίζεται ο τύπος {ext or '(χωρίς κατάληξη)'}. "
                              f"Δεκτά: {', '.join(sorted(SUPPORTED))}")
    if ext == ".pptx":
        doc = read_pptx(data, name)
    elif ext == ".docx":
        doc = read_docx(data, name)
    elif ext == ".pdf":
        doc = read_pdf(data, name, use_docling=use_docling, docling_ocr=docling_ocr)
    else:
        text = _decode(data)
        if ext in (".vtt", ".srt"):
            doc = read_transcript(text, name)
        else:
            doc = read_markdown(text, name, source_type="markdown" if ext == ".md" else "text")
    if not any(True for _ in doc.blocks()):
        doc.warnings.append("Δεν βρέθηκε κείμενο σε αυτό το αρχείο.")
    return doc


def _decode(data: bytes) -> str:
    for enc in ("utf-8-sig", "utf-16", "cp1253", "iso-8859-7"):   # cp1253 = old Windows Greek
        try:
            text = data.decode(enc)
            if enc == "utf-16" and not data[:2] in (b"\xff\xfe", b"\xfe\xff"):
                continue
            return text
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")
