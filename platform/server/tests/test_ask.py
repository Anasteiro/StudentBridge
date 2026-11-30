"""Ρώτα τη διάλεξη: answers only from the lecture, every sentence with its source, checked by code."""
from fastapi import FastAPI
from fastapi.testclient import TestClient

from unibridge import ask, readers
from unibridge.lessons import LessonStore
from unibridge.library import Library
from unibridge.profile_store import ProfileStore
from unibridge.workspace_api import build_router

VTT = """WEBVTT

00:00:01.000 --> 00:00:09.000
Σήμερα μιλάμε για γράφους. Ένας γράφος έχει κορυφές και ακμές.

00:00:30.000 --> 00:00:40.000
Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν έχει κύκλους.

00:01:10.000 --> 00:01:20.000
Ο αλγόριθμος Dijkstra βρίσκει συντομότερα μονοπάτια όταν τα βάρη δεν είναι αρνητικά.
"""
NOTES = ("# Δέντρα\n\nΘεώρημα: κάθε δέντρο με 10 κορυφές έχει 9 ακμές.\n\n"
         "# Συντομότερα μονοπάτια\n\nΗ πολυπλοκότητα του Dijkstra με σωρό είναι O(m log n).\n")


class FakeLLM:
    def __init__(self, *replies):
        self.replies, self.calls = list(replies), []

    def chat(self, system, user, **kw):
        self.calls.append(user)
        r = self.replies.pop(0) if self.replies else ""
        if isinstance(r, Exception):
            raise r
        return r


def index():
    from unibridge.lessons import doc_blocks, parse_cues
    blocks = [b | {"block_id": f"m0-{b['block_id']}", "material": "r1"}
              for b in doc_blocks(readers.read_any(NOTES.encode(), "notes.md"))]
    return ask.Index(ask.passages(parse_cues(VTT), blocks, {"r1": "Σημειώσεις"}))


def test_retrieval_finds_the_right_moment():
    ps = index().search("Πόσες ακμές έχει ένα δέντρο;")
    assert ps and any("n - 1" in p.text or "9 ακμές" in p.text for p in ps[:2])
    cue = next(p for p in ps if p.kind == "cue")
    assert cue.start == 30.0                         # the timestamp the student can jump to
    assert index().search("Τι είναι η κβαντική φυσική;") == []     # nothing relevant: nothing returned


def test_checked_answer_with_sources():
    idx = index()
    ps = idx.search("Πόσες ακμές έχει ένα δέντρο;")
    n = next(p.n for p in ps if "n - 1" in p.text)
    llm = FakeLLM(f"Ένα δέντρο με n κορυφές έχει n - 1 ακμές [{n}]. Δεν έχει κύκλους [{n}].")
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, llm)
    assert a.mode == "answer" and "n - 1" in a.answer
    assert [c["n"] for c in a.citations] == [n] and a.citations[0]["start"] == 30.0


def test_invented_number_is_caught_then_passages_shown():
    idx = index()
    ps = idx.search("Πόσες ακμές έχει ένα δέντρο;")
    n = ps[0].n
    llm = FakeLLM(f"Ένα δέντρο έχει πάντα 12 ακμές [{n}].", f"Ένα δέντρο έχει 12 ακμές [{n}].")
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, llm)
    assert a.mode == "passages" and a.answer == "" and "12" in a.note and a.citations
    assert len(llm.calls) == 2 and "απορρίφθηκε" in llm.calls[1]        # one retry, told what was wrong


def test_retry_can_fix_it():
    idx = index()
    ps = idx.search("Τι κάνει ο Dijkstra;")
    n = next(p.n for p in ps if "μονοπάτια" in p.text)
    llm = FakeLLM("Ο Dijkstra βρίσκει συντομότερα μονοπάτια.",                       # no citation
                  f"Ο Dijkstra βρίσκει συντομότερα μονοπάτια όταν τα βάρη δεν είναι αρνητικά [{n}].")
    a = ask.answer("Τι κάνει ο Dijkstra;", idx, llm)
    assert a.mode == "answer" and len(llm.calls) == 2


def test_foreign_terms_and_fake_sources_are_refused():
    idx = index()
    ps = idx.search("Τι κάνει ο Dijkstra;")
    n = ps[0].n
    ok, problem, *_ = ask.check_answer(f"Ο Dijkstra είναι σαν τον Bellman-Ford [{n}].", ps)
    assert not ok and "Bellman-Ford" in problem
    ok, problem, *_ = ask.check_answer("Ο Dijkstra βρίσκει μονοπάτια [99].", ps)
    assert not ok and "[99]" in problem


def test_honest_not_found_and_no_model():
    idx = index()
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, FakeLLM(ask.NOT_FOUND))
    assert a.mode == "none" and a.answer == ask.NOT_FOUND
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, None)                  # Ollama off
    assert a.mode == "passages" and a.citations and "μοντέλο" in a.note
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, FakeLLM(OSError("down")))  # Ollama broke mid-way
    assert a.mode == "passages" and a.citations
    # Owner: nothing in the lecture -> a GENERAL answer from the local model, always labelled as such
    a = ask.answer("Τι είναι η κβαντική φυσική;", idx, FakeLLM("κάτι"))
    assert a.mode == "general" and a.answer == "κάτι" and a.note == ask.GENERAL_NOTE and not a.citations
    a = ask.answer("Τι είναι η κβαντική φυσική;", idx, FakeLLM(OSError("down")))   # model broke: honest not-found
    assert a.mode == "none" and a.answer == ask.NOT_FOUND
    a = ask.answer("Τι είναι η κβαντική φυσική;", idx, None)                       # no model: honest not-found
    assert a.mode == "none"


def test_api(tmp_path):
    lib = Library(tmp_path)
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "K9", "Γράφοι", "https://eclass.uoa.gr/courses/K9/")
    lib.import_file(cid, "eclass_browser", "lecture.vtt", VTT.encode(), source_url="https://eclass.uoa.gr/d/v")
    lib.import_file(cid, "eclass_browser", "notes.md", NOTES.encode(), source_url="https://eclass.uoa.gr/d/n")
    lessons = LessonStore(tmp_path / "lessons.json")
    llm = FakeLLM()
    app = FastAPI()
    app.include_router(build_router(lib, lessons, ProfileStore(tmp_path / "p.json"),
                                    lambda d, n: readers.read_any(d, n), ask_llm=lambda: llm))
    c = TestClient(app)
    lid = c.post(f"/api/lessons/from-course/{cid}").json()["id"]
    llm.replies.append("Ένα δέντρο με n κορυφές έχει n - 1 ακμές [1].")
    r = c.post(f"/api/lessons/{lid}/ask", json={"question": "Πόσες ακμές έχει ένα δέντρο;"})
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"answer", "mode", "citations", "note", "ms"}
    assert body["mode"] in ("answer", "passages") and body["citations"]
    assert c.post(f"/api/lessons/{lid}/ask", json={"question": "  "}).status_code == 400
    assert c.post("/api/lessons/nope/ask", json={"question": "x"}).status_code == 404
    assert c.post(f"/api/lessons/{lid}/ask", json={"question": "x"},
                  headers={"Origin": "chrome-extension://abc"}).status_code == 403


def test_unsupported_paraphrase_is_left_out_and_said():
    """Seen with real Krikri: a fluent sentence citing a passage that says something else."""
    idx = index()
    ps = idx.search("Πόσες ακμές έχει ένα δέντρο;")
    n = next(p.n for p in ps if "n - 1" in p.text)
    llm = FakeLLM(f"Ένα δέντρο με n κορυφές έχει n - 1 ακμές [{n}]. "
                  f"Γεωμετρικά αντιστοιχεί στην τομή επιπέδων που είναι πιο χαλαρή [{n}].")
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, llm)
    assert a.mode == "answer" and "n - 1" in a.answer and "Γεωμετρικά" not in a.answer
    assert "Παραλείφθηκε μία πρόταση" in a.note


def test_partial_not_found_keeps_the_supported_part():
    """Seen with real Krikri: a good cited answer followed by 'not found' for the rest."""
    idx = index()
    ps = idx.search("Πόσες ακμές έχει ένα δέντρο;")
    n = next(p.n for p in ps if "n - 1" in p.text)
    llm = FakeLLM(f"Ένα δέντρο με n κορυφές έχει n - 1 ακμές [{n}]. {ask.NOT_FOUND}")
    a = ask.answer("Πόσες ακμές έχει ένα δέντρο;", idx, llm)
    assert a.mode == "answer" and ask.NOT_FOUND not in a.answer and "n - 1" in a.answer


def test_question_words_are_not_evidence():
    assert ask.terms("Ποιος κέρδισε; Πώς είναι; Τι έχει;") == [ask.terms("κέρδισε")[0]]
    assert index().search("Ποιος κέρδισε το Μουντιάλ;") == []


def test_formulas_may_differ_in_spaces_not_in_symbols():
    p = [ask.Passage(1, "block", "b1", "Έστω το σύστημα Ax = b με det(A) = a11a22 − a12a21.")]
    assert ask.check_answer("Λύνουμε το σύστημα Ax=b [1].", p)[0]
    assert not ask.check_answer("Η ορίζουσα είναι a11*a22 - a12*a21 [1].", p)[0]
    assert not ask.check_answer("Έστω τα διανύσματα v1, v2 [1].", p)[0]


def test_lecture_moments_are_offered_even_when_slides_score_higher():
    from unibridge.lessons import parse_cues
    blocks = [{"block_id": f"b{i}", "material": "r1",
               "text": f"Δέντρο: συνεκτικός γράφος χωρίς κύκλους, δέντρο με κορυφές και ακμές, ορισμός δέντρου {i}."}
              for i in range(8)]
    idx = ask.Index(ask.passages(parse_cues(VTT), blocks))
    ps = idx.search("Τι είναι ένα δέντρο;")
    assert len(ps) == ask.TOP_K and any(p.kind == "cue" and p.start == 30.0 for p in ps)
    assert [p.n for p in ps] == list(range(1, len(ps) + 1))


def test_this_lectures_deck_counts_more_and_question_frames_do_not():
    blocks = [{"block_id": "a", "material": "w3", "text": "Η διάσταση ενός χώρου είναι το πλήθος των διανυσμάτων μιας βάσης."},
              {"block_id": "b", "material": "w1", "text": "Πώς βρίσκουμε τον αντίστροφο πίνακα με απαλοιφή."}]
    idx = ask.Index(ask.passages([], blocks, primary={"w3"}))
    assert idx.search("Πώς βρίσκουμε τη διάσταση;")[0].ref == "a"
    assert ask.terms("Πώς βρίσκουμε τη διάσταση;") == ask.terms("διάσταση")


def test_lesson_ask_never_cites_the_lecturers_speech():
    """Owner: answers only from slides/files; captions are misrecognised for scientific terms."""
    from fastapi import FastAPI
    import app as server_app
    lib = server_app.library
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "ASK1", "Γράφοι", "https://eclass.uoa.gr/courses/ASK1/")
    lib.import_file(cid, "eclass_browser", "notes.md", NOTES.encode(), source_url="https://e/n")
    lib.import_file(cid, "eclass_browser", "lecture.vtt", VTT.encode(), source_url="https://e/v")
    c = TestClient(server_app.app)
    lid = c.post(f"/api/lessons/from-course/{cid}").json()
    lid = lid.get("id") or lid["lesson"]["id"]
    a = c.post(f"/api/lessons/{lid}/ask", json={"question": "Πόσες ακμές έχει ένα δέντρο;"}).json()
    assert a["citations"] and all(x.get("start") is None for x in a["citations"])     # no caption timestamps
    assert not any("n - 1 ακμές και δεν έχει κύκλους" in x.get("text", "") for x in a["citations"])


def test_auto_captions_are_not_listed_in_the_course():
    import app as server_app
    lib = server_app.library
    cid = lib.map_course("eclass_browser", "eclass.uoa.gr", "AC1", "Άλγεβρα", "https://eclass.uoa.gr/courses/AC1/")
    lib.import_file(cid, "eclass_browser", "slides.md", NOTES.encode(), source_url="https://e/s")
    lib.import_file(cid, "eclass_browser", "auto.vtt", VTT.encode(), title="Αυτόματοι υπότιτλοι",
                    section="Διαλέξεις (Uniflix)", source_url="https://uniflix.uoa.gr/vod/player?id=x#auto-captions")
    items = TestClient(server_app.app).get(f"/api/library/courses/{cid}", headers={"Origin": "http://testserver"}).json()["items"]
    assert [i["filename"] for i in items] == ["slides.md"]


def test_definition_questions_need_the_asked_term_and_no_dangling_pronoun():
    """Real Krikri: «Τι είναι η βάση…;» was answered with the definition of dimension, and «Πώς ελέγχω…»
    began «Αν αυτός…». Both are now refused by code (the model gets one retry, then the passages are shown)."""
    assert ask.focus_term("Τι είναι η βάση ενός διανυσματικού χώρου;") == ask.stem(ask._fold("βάση"))
    assert ask.focus_term("Τι σημαίνει ότι κάποια διανύσματα παράγουν έναν χώρο;") is None
    assert ask.relevance_problem("Τι είναι η βάση;", "Η διάσταση είναι το πλήθος των στοιχείων [2].")
    assert ask.relevance_problem("Πώς ελέγχω;", "Αν αυτός είναι μηδέν, τότε είναι ανεξάρτητα [5].")
    assert ask.relevance_problem("Τι είναι η βάση;", "Βάση λέγεται ένα σύνολο ανεξάρτητων διανυσμάτων [1].") == ""


def test_off_question_answer_gets_one_retry_then_passages():
    idx = index()
    q = "Τι είναι ένα δέντρο;"
    ps = idx.search(q)
    n = ps[0].n
    bad = f"Ο αλγόριθμος Dijkstra βρίσκει συντομότερα μονοπάτια [{n}]."
    good = f"Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν έχει κύκλους [{n}]."
    a = ask.answer(q, idx, FakeLLM(bad, good))
    assert a.mode in ("answer", "passages")
    if a.mode == "answer":
        assert "δέντρο" in a.answer


def test_a_bracket_stuck_to_a_variable_is_not_a_new_term():
    """A correct definition was refused because «V)» (from «…χώρου V) …») looked like an unknown term."""
    p = ask.Passage(1, "block", "b1", "Ορισμός: Έστω V ένας διανυσματικός χώρος. Βάση λέγεται ένα σύνολο διανυσμάτων.",
                    None, None, "m1", 1.0)
    ok, problem, *_ = ask.check_answer("Βάση του χώρου V) λέγεται ένα σύνολο διανυσμάτων [1].", [p])
    assert ok, problem
    ok2, problem2, *_ = ask.check_answer("Βάση του χώρου Rm λέγεται ένα σύνολο διανυσμάτων [1].", [p])
    assert not ok2                               # a term that is NOT in the passage (Rm) is still refused
