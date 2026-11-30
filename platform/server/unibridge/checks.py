"""Accessibility checks.

1. check_output(html): our own page must pass basic WCAG structure checks before we hand it to anyone
   (language set, one h1, no skipped heading levels, every image has alt, tables have headers, controls have
   names). The web page also runs axe-core on the result for a second, independent opinion.
2. author_report(doc): what is wrong in the ORIGINAL material, so the lecturer can fix it at the source
   (pictures without descriptions, slides without titles, tables without headers, very long sentences).
"""
from __future__ import annotations

from html.parser import HTMLParser

from . import greek
from .model import Document


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = None
        self.title = ""
        self._in_title = False
        self.headings: list[int] = []
        self.imgs_no_alt = 0
        self.tables = 0
        self.tables_with_th = 0
        self._table_has_th = False
        self.unnamed_controls = 0
        self._labels_open = 0
        self._button_open = False
        self._button_text = ""
        self._button_aria = False
        self.has_main = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.headings.append(int(tag[1]))
        elif tag == "img" and "alt" not in a:
            self.imgs_no_alt += 1
        elif tag == "table":
            self.tables += 1
            self._table_has_th = False
        elif tag == "th":
            self._table_has_th = True
        elif tag == "main":
            self.has_main = True
        elif tag == "label":
            self._labels_open += 1
        elif tag in ("input", "select", "textarea") and a.get("type") != "hidden":
            if not (self._labels_open or a.get("aria-label") or a.get("aria-labelledby") or a.get("id")):
                self.unnamed_controls += 1
        elif tag == "button":
            self._button_open, self._button_text, self._button_aria = True, "", bool(a.get("aria-label"))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "table" and self._table_has_th:
            self.tables_with_th += 1
        elif tag == "label":
            self._labels_open = max(0, self._labels_open - 1)
        elif tag == "button" and self._button_open:
            if not (self._button_aria or self._button_text.strip()):
                self.unnamed_controls += 1
            self._button_open = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._button_open:
            self._button_text += data


def check_output(html: str) -> list[str]:
    sc = _Scan()
    sc.feed(html)
    issues = []
    if not sc.lang:
        issues.append("Η σελίδα δεν δηλώνει γλώσσα (lang).")
    if not sc.title.strip():
        issues.append("Η σελίδα δεν έχει τίτλο.")
    if sc.headings.count(1) != 1:
        issues.append(f"Η σελίδα πρέπει να έχει ακριβώς μία κύρια επικεφαλίδα (έχει {sc.headings.count(1)}).")
    for prev, cur in zip(sc.headings, sc.headings[1:]):
        if cur > prev + 1:
            issues.append(f"Παράλειψη επιπέδου επικεφαλίδας (h{prev} → h{cur}).")
            break
    if sc.imgs_no_alt:
        issues.append(f"{sc.imgs_no_alt} εικόνες χωρίς alt.")
    if sc.tables != sc.tables_with_th:
        issues.append(f"{sc.tables - sc.tables_with_th} πίνακες χωρίς κεφαλίδες.")
    if sc.unnamed_controls:
        issues.append(f"{sc.unnamed_controls} κουμπιά/πεδία χωρίς όνομα.")
    if not sc.has_main:
        issues.append("Λείπει το κύριο περιεχόμενο (main).")
    return issues


def author_report(doc: Document) -> list[dict]:
    """Findings about the original file, written for the lecturer. Each: {severity, where, text}."""
    out: list[dict] = []
    for s in doc.sections:
        where = s.title
        for b in s.blocks:
            if b.kind == "image" and b.alt_status == "missing":
                out.append({"severity": "high", "where": where,
                            "text": "Εικόνα χωρίς περιγραφή (alt text). Οι τυφλοί φοιτητές δεν μαθαίνουν τι δείχνει."})
            elif b.kind == "image" and not b.image:
                out.append({"severity": "medium", "where": where,
                            "text": "Γράφημα/σχέδιο σε μορφή που δεν διαβάζεται (π.χ. EMF ή γράφημα Office). "
                                    "Προσθέστε περιγραφή ή εικόνα."})
            elif b.kind == "table" and len(b.rows) > 1 and not any(b.rows[0]):
                out.append({"severity": "medium", "where": where, "text": "Πίνακας χωρίς γραμμή κεφαλίδων."})
            elif b.kind in ("paragraph", "notes"):
                long = [x for x in greek.split_sentences(b.text) if len(greek.words(x)) > 35]
                if long:
                    out.append({"severity": "low", "where": where,
                                "text": f"{len(long)} πολύ μεγάλες προτάσεις (πάνω από 35 λέξεις)."})
        if doc.source_type == "pptx" and (s.title.split(". ", 1)[-1].startswith("Διαφάνεια ")):
            out.append({"severity": "medium", "where": where,
                        "text": "Διαφάνεια χωρίς τίτλο: δυσκολεύει την πλοήγηση με αναγνώστη οθόνης."})
    order = {"high": 0, "medium": 1, "low": 2}
    return sorted(out, key=lambda f: order[f["severity"]])
