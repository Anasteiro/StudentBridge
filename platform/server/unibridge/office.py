"""Word output and «διορθωμένο αρχείο» for the lecturer.

export_docx(doc, profile): the adapted material as a Word file (headings, lists, tables with header rows, pictures
with their descriptions, document language set to Greek) - what accessibility offices and lecturers work in.

fix_original(data, name, doc): a corrected COPY of the lecturer's own .pptx / .docx. Only safe, mechanical fixes:
  * document title and language,
  * picture descriptions where we have a draft (marked "δημιουργήθηκε αυτόματα", so Office shows it as a draft),
  * PowerPoint reading order = visual order (top-to-bottom, left-to-right), only on slides where no shapes
    overlap, so nothing changes visually.
Everything else (slides without titles, long sentences) stays in the report for a person to decide.
"""
from __future__ import annotations

import base64
import io
import re
from pathlib import Path

from .model import Block, Document
from .profiles import Profile

DRAFT_SUFFIX = " (δημιουργήθηκε αυτόματα)"
WORD_FONT = {"didact": "Verdana", "verdana": "Verdana", "fira": "Arial", "noto": "Arial", "commissioner": "Arial",
             "serif": "Georgia", "mono": "Consolas"}


def _image_bytes(uri: str) -> bytes | None:
    m = re.match(r"data:image/(png|jpeg|jpg|gif|bmp);base64,(.*)", uri or "", re.S)
    return base64.b64decode(m.group(2)) if m else None


def _set_greek(document) -> None:
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    styles = document.styles.element
    rpr_default = styles.find(qn("w:docDefaults"))
    if rpr_default is None:
        return
    rpr = rpr_default.find(qn("w:rPrDefault") + "/" + qn("w:rPr"))
    if rpr is None:
        return
    lang = rpr.find(qn("w:lang"))
    if lang is None:          # (lxml elements without children are falsy, so no `or` here)
        lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "el-GR")
    lang.set(qn("w:eastAsia"), "el-GR")
    lang.set(qn("w:bidi"), "ar-SA")
    if lang.getparent() is None:
        rpr.append(lang)


def _set_alt(inline_shape, alt: str) -> None:
    from docx.oxml.ns import qn
    props = inline_shape._inline.find(qn("wp:docPr"))
    if props is not None:
        props.set("descr", alt)


def export_docx(doc: Document, profile: Profile) -> bytes:
    import docx
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt

    d = docx.Document()
    d.core_properties.title = doc.title
    d.core_properties.language = "el-GR"
    d.core_properties.comments = f"UniBridge · {profile.name} · πηγή: {doc.source_name}"
    _set_greek(d)
    normal = d.styles["Normal"]
    normal.font.name = WORD_FONT.get(profile.style.get("font", "noto"), "Arial")
    normal.font.size = Pt(max(11, min(20, round(profile.style.get("size", 18) * 0.7))))
    normal.paragraph_format.line_spacing = profile.style.get("line", 1.5)
    normal.paragraph_format.space_after = Pt(6)

    d.add_heading(doc.title, level=0)
    note = d.add_paragraph()
    note.add_run(f"Προσαρμογή: {profile.name}. Πηγή: {doc.source_name}. "
                 "Αν κάτι δεν είναι σωστό, ισχύει το πρωτότυπο υλικό του μαθήματος.").italic = True

    def bullets(items: list[str], ordered: bool = False):
        for it in items:
            depth = 0
            while it.startswith("– "):
                depth += 1
                it = it[2:]
            style = "List Number" if ordered else ("List Bullet 2" if depth else "List Bullet")
            d.add_paragraph(it, style=style)

    for sec in doc.sections:
        d.add_heading(sec.title, level=1)
        if sec.summary:
            p = d.add_paragraph()
            p.add_run("Με μια ματιά").bold = True
            bullets(sec.summary)
        for b in sec.blocks:
            _docx_block(d, b, bullets, Inches, Pt, OxmlElement, qn)
        if sec.glossary:
            p = d.add_paragraph()
            p.add_run("Λέξεις που εξηγούνται").bold = True
            for t, expl in sec.glossary:
                q = d.add_paragraph(style="List Bullet")
                q.add_run(t).bold = True
                q.add_run(f": {expl}")
    out = io.BytesIO()
    d.save(out)
    return out.getvalue()


def _docx_block(d, b: Block, bullets, Inches, Pt, OxmlElement, qn) -> None:
    if b.kind == "heading":
        d.add_heading(b.text, level=min(4, max(2, b.level)))
    elif b.literal:
        p = d.add_paragraph()
        r = p.add_run(b.text)
        r.font.name = "Consolas"
    elif b.kind == "table" and b.rows:
        cols = max(len(r) for r in b.rows)
        t = d.add_table(rows=len(b.rows), cols=cols)
        t.style = "Table Grid"
        for i, row in enumerate(b.rows):
            for j in range(cols):
                cell = t.cell(i, j)
                cell.text = row[j] if j < len(row) else ""
                if i == 0:
                    for run in cell.paragraphs[0].runs:
                        run.bold = True
        tr_pr = t.rows[0]._tr.get_or_add_trPr()           # header row repeats on each page / is announced
        hdr = OxmlElement("w:tblHeader")
        hdr.set(qn("w:val"), "true")
        tr_pr.append(hdr)
    elif b.kind == "image":
        data = _image_bytes(b.image)
        if data:
            try:
                d.add_picture(io.BytesIO(data), width=Inches(5))
                shape = d.inline_shapes[-1]
                alt = "" if b.alt_status == "decorative" else (
                    b.alt + (DRAFT_SUFFIX if b.alt_status == "draft" else "") if b.alt else "")
                _set_alt(shape, alt)
            except Exception:
                pass
        if b.alt and b.alt_status in ("author", "draft"):
            cap = d.add_paragraph()
            cap.add_run(("Πρόχειρη περιγραφή από AI: " if b.alt_status == "draft" else "") + b.alt).italic = True
        elif b.alt_status == "missing":
            d.add_paragraph().add_run("[Εικόνα χωρίς περιγραφή]").italic = True
    elif b.kind == "notes":
        p = d.add_paragraph()
        p.add_run("Σημειώσεις διδάσκοντα: ").bold = True
        p.add_run(b.adapted_text.replace("\n", " ") if b.adapted_text else b.text)
    elif b.adapted_items:
        bullets(b.adapted_items, ordered=b.ordered and b.kind == "list")
    elif b.adapted_text:
        for line in b.adapted_text.split("\n"):
            if line.strip():
                d.add_paragraph(line)
    elif b.kind == "list":
        bullets(b.items, ordered=b.ordered)
    elif b.text:
        d.add_paragraph(b.text)


# ---------------------------------------------------------------------------------------------- fixing originals

def fix_original(data: bytes, name: str, doc: Document) -> tuple[bytes, list[str]]:
    ext = Path(name).suffix.lower()
    if ext == ".pptx":
        return _fix_pptx(data, doc)
    if ext == ".docx":
        return _fix_docx(data, doc)
    raise ValueError("Διόρθωση γίνεται μόνο σε .pptx και .docx")


def _drafts(doc: Document) -> list[list[Block]]:
    """Picture blocks per section, in reading order."""
    return [[b for b in s.blocks if b.kind == "image" and b.image] for s in doc.sections]


def _fix_pptx(data: bytes, doc: Document) -> tuple[bytes, list[str]]:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    prs = Presentation(io.BytesIO(data))
    changes: list[str] = []
    if not prs.core_properties.title:
        prs.core_properties.title = doc.title
        changes.append(f"Ορίστηκε τίτλος παρουσίασης: «{doc.title}».")
    pics_per_section = _drafts(doc)
    reordered = alt_added = 0
    for n, slide in enumerate(prs.slides):
        shapes = list(slide.shapes)
        # 1. reading order, only when nothing overlaps (so the slide looks exactly the same)
        boxes = [(s, s.left or 0, s.top or 0, (s.left or 0) + (s.width or 0), (s.top or 0) + (s.height or 0))
                 for s in shapes]
        overlap = any(a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]
                      for i, a in enumerate(boxes) for b in boxes[i + 1:])
        title = slide.shapes.title

        def key(s):
            is_title = title is not None and s.shape_id == title.shape_id
            return (0 if is_title else 1, round((s.top or 0) / 180000), s.left or 0)
        wanted = sorted(shapes, key=key)
        if not overlap and [s.shape_id for s in wanted] != [s.shape_id for s in shapes]:
            tree = slide.shapes._spTree
            ext = tree.find("{http://schemas.openxmlformats.org/presentationml/2006/main}extLst")
            for s in wanted:
                el = s._element
                tree.remove(el)
                if ext is not None:
                    ext.addprevious(el)       # shapes must stay before the extension list
                else:
                    tree.append(el)
            reordered += 1
        # 2. picture descriptions from our drafts (same visual order as the reader used)
        if n < len(pics_per_section):
            pics = [s for s in sorted(slide.shapes, key=lambda s: (round((s.top or 0) / 180000), s.left or 0))
                    if s.shape_type == MSO_SHAPE_TYPE.PICTURE]
            for shape, block in zip(pics, pics_per_section[n]):
                c = shape._element.xpath(".//p:cNvPr")
                if not c or c[0].get("descr", "").strip():
                    continue
                if block.alt_status == "draft" and block.alt:
                    c[0].set("descr", block.alt + DRAFT_SUFFIX)
                    alt_added += 1
    if reordered:
        changes.append(f"Διορθώθηκε η σειρά ανάγνωσης σε {reordered} διαφάνειες (ίδια εμφάνιση).")
    if alt_added:
        changes.append(f"Προστέθηκαν {alt_added} πρόχειρες περιγραφές εικόνων (σημειωμένες ως «δημιουργήθηκε "
                       f"αυτόματα»: ελέγξτε τες στο PowerPoint).")
    out = io.BytesIO()
    prs.save(out)
    return out.getvalue(), changes or ["Δεν χρειάστηκαν αυτόματες διορθώσεις."]


def _fix_docx(data: bytes, doc: Document) -> tuple[bytes, list[str]]:
    import docx
    from docx.oxml.ns import qn

    d = docx.Document(io.BytesIO(data))
    changes: list[str] = []
    if not d.core_properties.title:
        d.core_properties.title = doc.title
        changes.append(f"Ορίστηκε τίτλος εγγράφου: «{doc.title}».")
    if d.core_properties.language != "el-GR":
        d.core_properties.language = "el-GR"
        _set_greek(d)
        changes.append("Ορίστηκε γλώσσα εγγράφου: Ελληνικά.")
    drafts = [b for s in _drafts(doc) for b in s]
    added = 0
    for props, block in zip(d.element.body.iter(qn("wp:docPr")), drafts):
        if not props.get("descr", "").strip() and block.alt_status == "draft" and block.alt:
            props.set("descr", block.alt + DRAFT_SUFFIX)
            added += 1
    if added:
        changes.append(f"Προστέθηκαν {added} πρόχειρες περιγραφές εικόνων (ελέγξτε τες στο Word).")
    out = io.BytesIO()
    d.save(out)
    return out.getvalue(), changes or ["Δεν χρειάστηκαν αυτόματες διορθώσεις."]
