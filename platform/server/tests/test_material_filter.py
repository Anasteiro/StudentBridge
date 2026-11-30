"""Lists about other students (grades, attendance, exam rooms) never reach the study space."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from unibridge import readers
from unibridge.lessons import LessonStore
from unibridge.library import Library
from unibridge.material_filter import is_personal, personal_name, personal_text
from unibridge.profile_store import ProfileStore
from unibridge.workspace_api import build_router

GRADES = ("Τα 4,5 θα σταλούν στην γραμματεία ως 5.\n\n" + " ".join(
    f"{2500000 + i * 37} {(i % 9) + 1},5" for i in range(60)))
SLIDES = ("# Γραμμική ανεξαρτησία\n\nΤα διανύσματα a1, a2, ..., an ∈ R^m είναι γραμμικώς ανεξάρτητα όταν "
          "c1a1 + c2a2 + ... + cnan = 0 μόνο για c1 = ... = cn = 0. Παράδειγμα: για n = 3 και m = 1000000 "
          "η μνήμη είναι 8000000 bytes. Το έτος 2026 η εξέταση είναι στις 12/2.\n")


def test_names_that_are_lists_about_students():
    for n in ("grades_september.txt", "Βαθμολογίες Σεπτεμβρίου.pdf", "ΑΠΟΤΕΛΕΣΜΑΤΑ_εξεταση.xlsx", "attendance.docx",
              "Κατανομή φοιτητών σε αίθουσες.pdf", "Λίστα φοιτητών.docx", "results-2026.pdf"):
        assert personal_name(n), n
    for n in ("Διάλεξη 3 - Γραμμική ανεξαρτησία.pdf", "slides_graphs.pptx", "Ασκήσεις.docx", "notes.md"):
        assert not personal_name(n), n


def test_text_that_is_mostly_student_ids():
    assert personal_text(GRADES)
    assert not personal_text(SLIDES)              # big numbers in teaching text are fine
    assert not personal_text("")


def test_study_space_hides_them_but_keeps_the_rest(tmp_path):
    lib = Library(tmp_path)
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "K03", "Γραμμική Άλγεβρα", "https://eclass.uoa.gr/courses/K03/")
    lib.import_file(cid, "eclass_browser", "lecture3.md", SLIDES.encode(), source_url="https://eclass.uoa.gr/d/1")
    lib.import_file(cid, "eclass_browser", "grades_september.txt", GRADES.encode(), source_url="https://eclass.uoa.gr/d/2")
    lib.import_file(cid, "eclass_browser", "misc.txt", (GRADES + " ").encode(), source_url="https://eclass.uoa.gr/d/3")   # innocent name, list inside
    lessons = LessonStore(tmp_path / "lessons.json")
    app = FastAPI()
    app.include_router(build_router(lib, lessons, ProfileStore(tmp_path / "profile.json"),
                                    lambda data, name: readers.read_any(data, name)))
    c = TestClient(app)
    r = c.post(f"/api/lessons/from-course/{cid}")
    assert r.status_code == 200, (r.text, [(i["kind"], i["filename"]) for i in lib.course(cid)["items"]])
    lesson = r.json()
    names = {lib.resource(r)["filename"] for r in lesson["material_resource_ids"]}
    assert "grades_september.txt" not in names and "lecture3.md" in names          # filtered by name when built
    # an older lesson that still lists every file: filtered when shown
    old = lessons.create(title="old", course_id=cid,
                         material_resource_ids=[i["id"] for i in lib.course(cid)["items"] if i["kind"] == "file"])
    got = c.get(f"/api/lessons/{old['id']}/content").json()
    text = " ".join(b["text"] for b in got["blocks"])
    assert "2500037" not in text and "ανεξάρτητα" in text
    hidden = [m for m in got["materials"] if m.get("hidden") == "personal"]
    assert {m["filename"] for m in hidden} == {"grades_september.txt", "misc.txt"}
    # the files themselves stay in the library, untouched
    assert len([i for i in lib.course(cid)["items"] if i["kind"] == "file"]) == 3


def test_is_personal_combines_both():
    assert is_personal("x.txt", "", GRADES) and is_personal("grades.txt") and not is_personal("a.md", "", SLIDES)


def test_notes_are_parsed_once_per_file_content(tmp_path):
    lib = Library(tmp_path)
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "K9", "Μάθημα", "https://eclass.uoa.gr/courses/K9/")
    lib.import_file(cid, "eclass_browser", "a.md", SLIDES.encode(), source_url="https://eclass.uoa.gr/d/a")
    calls = []

    def reader(data, name):
        calls.append(name)
        return readers.read_any(data, name)
    lessons = LessonStore(tmp_path / "lessons.json")
    rid = lib.course(cid)["items"][0]["id"]
    x = lessons.create(title="t", course_id=cid, material_resource_ids=[rid])
    for _ in range(2):
        app = FastAPI()          # a new router = a restart: the disk cache still answers
        app.include_router(build_router(lib, lessons, ProfileStore(tmp_path / "p.json"), reader))
        c = TestClient(app)
        first = c.get(f"/api/lessons/{x['id']}/content").json()
        assert c.get(f"/api/lessons/{x['id']}/content").json()["blocks"] == first["blocks"]
    assert calls == ["a.md"]
    lib.import_file(cid, "eclass_browser", "a.md", (SLIDES + "\nΝέα παράγραφος.\n").encode(),
                    source_url="https://eclass.uoa.gr/d/a")          # changed file: parsed again
    assert "Νέα παράγραφος" in " ".join(b["text"] for b in c.get(f"/api/lessons/{x['id']}/content").json()["blocks"])
    assert calls == ["a.md", "a.md"]


def test_pdf_text_fixes():
    from unibridge.readers import _overlay_of_next, _repeated_lines, fix_pdf_text
    assert fix_pdf_text("Γραμμική ΄Αλγεβρα. ΄Ενας /hand-point-right χώρος") == "Γραμμική Άλγεβρα. Ένας χώρος"
    assert fix_pdf_text("a/b-c and /usr/bin stay") == "a/b-c and /usr/bin stay"
    # glued to the next word (seen in Διάλεξη 14 by demo_check): the icon goes, the Greek stays
    assert fix_pdf_text("/hand-point-rightΑν βρούμε τις γραμμές") == "Αν βρούμε τις γραμμές"
    assert fix_pdf_text("δες /hand-point-right.") == "δες ."
    assert fix_pdf_text("/usr/lib-x86 μένει") == "/usr/lib-x86 μένει"
    pages = [["Παράδειγμα %d" % i, "Νάκος (di.UoA.gr) Γραμμική Άλγεβρα %d / 8" % i] for i in range(6)]
    # the running footer goes; numbered slide titles ("Παράδειγμα 1", "Παράδειγμα 2", ...) stay
    assert _repeated_lines(pages) == {"Νάκος (di.UoA.gr) Γραμμική Άλγεβρα # / #"}
    assert _repeated_lines(pages[:3]) == set()                    # short handouts keep everything
    raws = ["Ορισμός: ένας γράφος έχει κορυφές", "Ορισμός: ένας γράφος έχει κορυφές και ακμές", "Άλλο θέμα εντελώς"]
    assert _overlay_of_next(raws, 0, set()) and not _overlay_of_next(raws, 1, set())
    assert not _overlay_of_next(raws, 2, set())


def test_lecture_is_aligned_with_its_own_slides_not_every_week_in_a_row(tmp_path):
    from unibridge.lessons import material_match
    decks = {"w1": "Γραμμικά συστήματα εξισώσεων και απαλοιφή Gauss με επαυξημένο πίνακα.",
             "w2": "Ορίζουσα πίνακα, αντιστρέψιμος πίνακας και κανόνας του Cramer για τετραγωνικούς πίνακες.",
             "w3": "Διανυσματικοί χώροι, βάση, διάσταση και γραμμική θήκη διανυσμάτων."}
    blocks = [{"block_id": f"{k}-{i}", "material": k, "text": t} for k, t in decks.items() for i in range(3)]
    cues = [{"start": i * 5.0, "end": i * 5.0 + 4, "text": t} for i, t in enumerate(
        ["Σήμερα μιλάμε για τη βάση ενός διανυσματικού χώρου.", "Η διάσταση είναι το πλήθος των διανυσμάτων της βάσης.",
         "Η γραμμική θήκη των διανυσμάτων είναι όλοι οι συνδυασμοί τους."])]
    s = material_match(blocks, cues)
    assert max(s, key=s.get) == "w3" and s["w3"] > 2 * max(s["w1"], s["w2"])
    assert material_match(blocks, []) == {"w1": 0.0, "w2": 0.0, "w3": 0.0}


def test_pdf_math_glyphs_become_readable():
    from unibridge.readers import fix_pdf_text
    assert fix_pdf_text("⃗a1 + ⃗v = ⃗0") == "a⃗1 + v⃗ = 0⃗"
    assert fix_pdf_text("det(A) ⁄= 0") == "det(A) ≠ 0"
    assert "" not in fix_pdf_text(" 3 0 12 ")


def test_auto_caption_artifacts_are_removed():
    from unibridge.lessons import clean_captions
    cues = [{"start": 8.0, "end": 9.0, "text": "Γραμμική Άλγεβρα >>:"},
            {"start": 640.0, "end": 644.0, "text": "Μπορεί να είναι το Δ Noです στην Κ."},
            {"start": 645.0, "end": 648.0, "text": "τα διανύσματα разных είναι"},
            {"start": 649.0, "end": 650.0, "text": "です"},
            {"start": 651.0, "end": 653.0, "text": "Η Γραμμική Άλγεβρα είναι ωραία."}]
    out = clean_captions(cues, "Διάλεξη πανεπιστημίου: Γραμμική Άλγεβρα (K03). Νάκος")
    assert [c["text"] for c in out] == ["Μπορεί να είναι το Δ No στην Κ.", "τα διανύσματα είναι",
                                        "Η Γραμμική Άλγεβρα είναι ωραία."]      # spoken title mid-lecture stays
