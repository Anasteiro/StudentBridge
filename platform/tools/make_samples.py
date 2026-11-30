"""Builds small Greek sample files (PowerPoint, Word, PDF-like text, subtitles) in samples/ for demos and tests.

    python tools/make_samples.py
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "--force" else Path(__file__).resolve().parent.parent / "samples"

PARA_GRAPH = ("Ένας γράφος G = (V, E) αποτελείται από ένα σύνολο κορυφών V και ένα σύνολο ακμών E, όπου κάθε ακμή "
              "συνδέει δύο κορυφές, ενώ στους κατευθυνόμενους γράφους κάθε ακμή έχει φορά από μια κορυφή προς μια "
              "άλλη· ο βαθμός μιας κορυφής είναι ο αριθμός των ακμών που προσπίπτουν σε αυτήν και σε κάθε γράφο το "
              "άθροισμα των βαθμών ισούται με 2|E|.")
PARA_EULER = ("Ένας συνεκτικός γράφος έχει κύκλο Euler αν και μόνο αν κάθε κορυφή του έχει άρτιο βαθμό, κάτι που "
              "απέδειξε ο Leonhard Euler το 1736 με αφορμή το πρόβλημα των γεφυρών του Königsberg, όμως δεν υπάρχει "
              "αντίστοιχο απλό κριτήριο για τους κύκλους Hamilton, για τους οποίους το πρόβλημα είναι NP-πλήρες.")
PARA_TREE = ("Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν περιέχει κύκλους, ενώ η προσθήκη "
             "οποιασδήποτε νέας ακμής δημιουργεί ακριβώς έναν κύκλο.")


def _png(color=(31, 95, 191)) -> bytes:
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (480, 300), "white")
    d = ImageDraw.Draw(im)
    pts = [(80, 80), (240, 50), (400, 90), (150, 230), (330, 240)]
    for a, b in [(0, 1), (1, 2), (0, 3), (3, 4), (4, 2), (1, 3), (1, 4)]:
        d.line([pts[a], pts[b]], fill=(90, 90, 90), width=4)
    for x, y in pts:
        d.ellipse([x - 18, y - 18, x + 18, y + 18], fill=color)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return buf.getvalue()


def make_pptx(path: Path) -> None:
    from pptx import Presentation
    from pptx.util import Inches

    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = "Διακριτά Μαθηματικά: Γράφοι"
    s.placeholders[1].text = "Διάλεξη 7 · Τμήμα Πληροφορικής και Τηλεπικοινωνιών"

    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Βασικοί ορισμοί"
    tf = s.placeholders[1].text_frame
    tf.text = PARA_GRAPH
    p = tf.add_paragraph(); p.text = "Μια ακμή που ξεκινά και τελειώνει στην ίδια κορυφή λέγεται βρόχος."
    p = tf.add_paragraph(); p.text = "Δύο κορυφές είναι γειτονικές αν τις συνδέει ακμή."; p.level = 1
    s.notes_slide.notes_text_frame.text = ("Τονίστε ότι το λήμμα της χειραψίας ισχύει για κάθε μη κατευθυνόμενο γράφο, "
                                           "και δείξτε το παράδειγμα με 5 κορυφές.")

    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Παράδειγμα γράφου"
    pic = s.shapes.add_picture(io.BytesIO(_png()), Inches(2), Inches(2), width=Inches(5))
    pic._element.xpath(".//p:cNvPr")[0].set("descr", "")       # no description: a common real-world problem
    tb = s.shapes.add_textbox(Inches(1), Inches(5.6), Inches(8), Inches(1)).text_frame
    tb.text = "Ο γράφος έχει 5 κορυφές και 7 ακμές."

    s = prs.slides.add_slide(prs.slide_layouts[1])
    s.shapes.title.text = "Κύκλοι Euler και Hamilton"
    s.placeholders[1].text_frame.text = PARA_EULER

    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Σύγκριση"
    rows, cols = 3, 3
    t = s.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(8), Inches(1.5)).table
    data = [["Έννοια", "Κριτήριο", "Δυσκολία"], ["Κύκλος Euler", "Όλοι οι βαθμοί άρτιοι", "Πολυωνυμική"],
            ["Κύκλος Hamilton", "Δεν υπάρχει απλό", "NP-πλήρες"]]
    for r in range(rows):
        for c in range(cols):
            t.cell(r, c).text = data[r][c]

    s = prs.slides.add_slide(prs.slide_layouts[6])   # blank: a slide with no title
    tb = s.shapes.add_textbox(Inches(1), Inches(1), Inches(8), Inches(2)).text_frame
    tb.text = PARA_TREE
    prs.save(path)


def make_docx(path: Path) -> None:
    import docx
    from docx.shared import Inches

    d = docx.Document()
    d.core_properties.title = "Σημειώσεις: Θεωρία Γράφων"
    d.add_heading("Σημειώσεις: Θεωρία Γράφων", level=1)
    d.add_paragraph(PARA_GRAPH)
    d.add_heading("Δέντρα", level=2)
    d.add_paragraph(PARA_TREE)
    d.add_heading("Ιδιότητες", level=3)
    d.add_paragraph("Κάθε δέντρο με τουλάχιστον 2 κορυφές έχει τουλάχιστον 2 φύλλα.", style="List Bullet")
    d.add_paragraph("Ένα δάσος είναι γράφος χωρίς κύκλους.", style="List Bullet")
    d.add_picture(io.BytesIO(_png((29, 122, 68))), width=Inches(4))
    d.add_heading("Κύκλοι", level=2)
    d.add_paragraph(PARA_EULER)
    t = d.add_table(rows=2, cols=2)
    t.rows[0].cells[0].text, t.rows[0].cells[1].text = "Κορυφές", "Ακμές δέντρου"
    t.rows[1].cells[0].text, t.rows[1].cells[1].text = "n", "n - 1"
    d.save(path)


VTT = """WEBVTT

00:00:01.000 --> 00:00:04.000
Καλησπέρα σας, σήμερα θα μιλήσουμε για γράφους.

00:00:04.000 --> 00:00:09.000
Καλησπέρα σας, σήμερα θα μιλήσουμε για γράφους.
Ένας γράφος έχει κορυφές και ακμές.

00:00:09.000 --> 00:00:15.000
Αν όλες οι κορυφές έχουν άρτιο βαθμό, τότε ο συνεκτικός γράφος έχει κύκλο Euler.
"""

# A whole (short) lecture for the lesson workspace demo: spoken style, one filler, an English term, a name.
LECTURE = [
    "Καλησπέρα σας. Σήμερα, στη διάλεξη επτά, ξεκινάμε τη θεωρία γράφων.",
    "Είναι από τα πιο χρήσιμα κεφάλαια των διακριτών μαθηματικών για την πληροφορική.",
    "Ας δούμε πρώτα τους βασικούς ορισμούς.",
    "Ένας γράφος G αποτελείται από ένα σύνολο κορυφών V και ένα σύνολο ακμών E.",
    "Κάθε ακμή συνδέει δύο κορυφές.",
    "Στους κατευθυνόμενους γράφους, εε, κάθε ακμή έχει και φορά, από μια κορυφή προς μια άλλη.",
    "Ο βαθμός μιας κορυφής είναι ο αριθμός των ακμών που προσπίπτουν σε αυτήν.",
    "Και κάτι σημαντικό: σε κάθε γράφο το άθροισμα των βαθμών ισούται με το διπλάσιο του πλήθους των ακμών.",
    "Αυτό λέγεται λήμμα της χειραψίας και ισχύει για κάθε μη κατευθυνόμενο γράφο.",
    "Μια ακμή που ξεκινά και τελειώνει στην ίδια κορυφή τη λέμε βρόχο.",
    "Και δύο κορυφές είναι γειτονικές αν τις συνδέει μια ακμή.",
    "Πάμε τώρα σε ένα παράδειγμα.",
    "Στη διαφάνεια βλέπετε έναν γράφο με πέντε κορυφές και επτά ακμές.",
    "Μετρήστε τους βαθμούς: το άθροισμά τους βγαίνει δεκατέσσερα, δηλαδή δύο επί επτά.",
    "Ωραία. Περνάμε στους κύκλους Euler και Hamilton.",
    "Ένας κύκλος Euler περνά από κάθε ακμή ακριβώς μία φορά.",
    "Ο Euler το απέδειξε το 1736, με αφορμή το πρόβλημα με τις γέφυρες του Königsberg.",
    "Το κριτήριο είναι απλό: ένας συνεκτικός γράφος έχει κύκλο Euler αν και μόνο αν κάθε κορυφή έχει άρτιο βαθμό.",
    "Αντίθετα, ένας κύκλος Hamilton περνά από κάθε κορυφή ακριβώς μία φορά.",
    "Για τους κύκλους Hamilton δεν υπάρχει αντίστοιχο απλό κριτήριο.",
    "Το πρόβλημα είναι NP-complete, δηλαδή NP-πλήρες.",
    "Στον πίνακα σύγκρισης τα βλέπετε μαζί: για τον Euler η δυσκολία είναι πολυωνυμική.",
    "Κλείνουμε με τα δέντρα.",
    "Ένα δέντρο είναι συνεκτικός γράφος χωρίς κύκλους.",
    "Ένα δέντρο με n κορυφές έχει ακριβώς n μείον μία ακμές.",
    "Και αν προσθέσετε οποιαδήποτε νέα ακμή, δημιουργείται ακριβώς ένας κύκλος.",
    "Κάθε δέντρο με τουλάχιστον δύο κορυφές έχει τουλάχιστον δύο φύλλα.",
    "Ένας γράφος χωρίς κύκλους, που δεν είναι απαραίτητα συνεκτικός, λέγεται δάσος.",
    "Για την επόμενη φορά, λύστε τις ασκήσεις ένα έως πέντε από το κεφάλαιο.",
    "Ευχαριστώ πολύ, καλό σας βράδυ.",
]


def lecture_vtt() -> str:
    def ts(t):
        return f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{t % 60:06.3f}"
    out, t = ["WEBVTT", ""], 2.0
    for line in LECTURE:
        d = max(2.5, len(line) / 14)          # about 14 characters a second, a calm lecturing pace
        out += [f"{ts(t)} --> {ts(t + d)}", line, ""]
        t += d + 0.4
    return "\n".join(out)


MD = f"""# Εισαγωγή στους γράφους

{PARA_GRAPH}

## Κύκλοι

{PARA_EULER}

- Ο κύκλος Euler περνά από κάθε ακμή ακριβώς μία φορά.
- Ο κύκλος Hamilton περνά από κάθε κορυφή ακριβώς μία φορά.
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    force = "--force" in sys.argv
    # The repo's samples/ are committed: never rewrite them (Office files differ byte-wise on every build),
    # only create what is missing, unless --force.
    jobs = [("διάλεξη_γράφοι.pptx", make_pptx), ("σημειώσεις_γράφοι.docx", make_docx),
            ("διάλεξη.vtt", lambda p: p.write_text(VTT, encoding="utf-8")),
            ("διάλεξη_7_γράφοι.vtt", lambda p: p.write_text(lecture_vtt(), encoding="utf-8")),
            ("κείμενο.md", lambda p: p.write_text(MD, encoding="utf-8"))]
    for name, make in jobs:
        if force or not (OUT / name).exists():
            make(OUT / name)
    print("Samples written to", OUT)


if __name__ == "__main__":
    main()
