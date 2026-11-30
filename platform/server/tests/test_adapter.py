import json

from unibridge import readers
from unibridge.adapter import Adapter, Cancelled
from unibridge.profiles import PROFILES

PARA = ("Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν περιέχει κύκλους, ενώ η προσθήκη "
        "οποιασδήποτε νέας ακμής δημιουργεί ακριβώς έναν κύκλο, όπως δείξαμε το 1998.")
GOOD = ("Ένα δέντρο έχει n κορυφές.\nΈχει ακριβώς n - 1 ακμές.\nΔεν περιέχει κύκλους.\n"
        "Αν βάλεις μια νέα ακμή, φτιάχνεις ακριβώς έναν κύκλο.\nΤο δείξαμε το 1998.")


def doc():
    return readers.read_markdown(f"# Δέντρα\n\n{PARA}\n")


def test_good_rewrite_is_used(fake_llm):
    d = doc()
    rep = Adapter(fake_llm(rewrite=lambda s, u, a: GOOD)).adapt(d, PROFILES["dyslexia"])
    b = d.sections[0].blocks[0]
    assert b.adapt_status == "ai" and b.adapted_text == GOOD and rep.rewritten_ai == 1


def test_retry_with_feedback_then_success(fake_llm):
    seen = []

    def rw(system, user, attempt):
        seen.append(user)
        return GOOD.replace("1998", "παλιά") if attempt == 0 else GOOD
    d = doc()
    Adapter(fake_llm(rewrite=rw)).adapt(d, PROFILES["dyslexia"])
    assert d.sections[0].blocks[0].adapt_status == "ai"
    assert "1998" in seen[1] and "ΠΡΕΠΕΙ" in seen[1]          # the retry says exactly what was lost


def test_keeps_original_when_model_keeps_failing(fake_llm):
    d = doc()
    rep = Adapter(fake_llm(rewrite=lambda s, u, a: "Τα δέντρα έχουν κύκλους.")).adapt(d, PROFILES["easy"])
    b = d.sections[0].blocks[0]
    assert b.adapt_status == "kept" and not b.adapted_text and "πρωτότυπο" in b.adapt_note
    assert rep.kept_original == 1


def test_bullets_profile_makes_points(fake_llm):
    d = doc()
    Adapter(fake_llm(rewrite=lambda s, u, a: GOOD)).adapt(d, PROFILES["adhd"])
    assert len(d.sections[0].blocks[0].adapted_items) == 5


def test_summary_drops_points_with_invented_numbers(fake_llm):
    d = readers.read_markdown(f"# Δέντρα\n\n{PARA}\n\n{PARA}\n")
    summ = json.dumps({"points": ["Ένα δέντρο με n κορυφές έχει n - 1 ακμές.", "Υπάρχουν 42 είδη δέντρων."]})
    Adapter(fake_llm(rewrite=lambda s, u, a: GOOD, summary=summ)).adapt(d, PROFILES["adhd"])
    assert d.sections[0].summary == ["Ένα δέντρο με n κορυφές έχει n - 1 ακμές."]


HARD = ("Ένας συνεκτικός γράφος έχει κύκλο Euler όταν όλες οι κορυφές έχουν άρτιο βαθμό, και οι ακμές που "
        "προσπίπτουν σε κάθε κορυφή μετρούν τον βαθμό της.")


def test_glossary_only_keeps_rare_words_from_the_text(fake_llm):
    d = readers.read_markdown(f"# Γράφοι\n\n{HARD}\n")
    glo = json.dumps({"terms": [{"term": "συνεκτικός", "explanation": "Που όλα του τα σημεία ενώνονται."},
                                {"term": "κορυφές", "explanation": "Σημεία."},          # common word: not a candidate
                                {"term": "ισομορφισμός", "explanation": "Ίδια δομή."}]})  # not in the text
    llm = fake_llm(rewrite=lambda s, u, a: HARD, glossary=glo)
    Adapter(llm).adapt(d, PROFILES["dyslexia"])
    assert [t for t, _ in d.sections[0].glossary] == ["συνεκτικός"]


def test_no_glossary_call_when_nothing_is_rare(fake_llm):
    llm = fake_llm(rewrite=lambda s, u, a: GOOD, glossary="{}")
    Adapter(llm).adapt(doc(), PROFILES["dyslexia"])
    assert not any("glossary" in c for c in llm.calls)


def test_parallel_gives_same_result(fake_llm):
    d1 = readers.read_markdown(f"# Α\n\n{PARA}\n\n{PARA} Ξανά.\n\n{PARA} Τρίτη.\n")
    d2 = readers.read_markdown(f"# Α\n\n{PARA}\n\n{PARA} Ξανά.\n\n{PARA} Τρίτη.\n")
    Adapter(fake_llm(rewrite=lambda s, u, a: GOOD)).adapt(d1, PROFILES["dyslexia"])
    Adapter(fake_llm(rewrite=lambda s, u, a: GOOD), parallel=3).adapt(d2, PROFILES["dyslexia"])
    assert [b.adapt_status for b in d1.blocks()] == [b.adapt_status for b in d2.blocks()]


def test_formulas_and_code_are_never_rewritten(fake_llm):
    llm = fake_llm(rewrite=lambda s, u, a: "ΑΛΛΑΓΜΕΝΟ")
    d = readers.read_markdown("# Α\n\nΣ deg(v) = 2|E|\n\n```\nfor v in G.nodes():\n    print(v)\n```\n")
    Adapter(llm).adapt(d, PROFILES["easy"])
    assert all(b.literal for b in d.blocks()) and llm.calls == []


def test_explain(fake_llm):
    ad = Adapter(fake_llm(rewrite=lambda s, u, a: "Λέει ότι ο γράφος έχει κύκλο Euler όταν οι βαθμοί είναι άρτιοι."))
    ad.llm.chat = lambda *a, **k: "Λέει ότι ο γράφος έχει κύκλο Euler όταν οι βαθμοί είναι άρτιοι."
    assert ad.explain(HARD, "Γράφοι").startswith("Λέει")
    ad.llm.chat = lambda *a, **k: "Έχει 12 κορυφές."          # invented number -> refused
    assert ad.explain(HARD, "Γράφοι") is None


def test_broken_json_does_not_crash(fake_llm):
    d = doc()
    Adapter(fake_llm(rewrite=lambda s, u, a: GOOD, summary="not json", glossary="[1,2]")).adapt(d, PROFILES["easy"])
    assert d.sections[0].summary == [] and d.sections[0].glossary == []


def test_exception_in_one_block_keeps_document_going(fake_llm):
    def boom(s, u, a):
        raise RuntimeError("model crashed")
    d = readers.read_markdown(f"# Α\n\n{PARA}\n\n{PARA}\n")
    Adapter(fake_llm(rewrite=boom)).adapt(d, PROFILES["dyslexia"])
    assert all(b.adapt_status == "kept" for b in d.blocks())


def test_rules_mode_without_model():
    d = readers.read_markdown("# Α\n\nΟ γράφος έχει πολλές κορυφές και ακμές που τις συνδέουν μεταξύ τους με "
                              "διάφορους τρόπους· όμως το δέντρο δεν έχει καθόλου κύκλους μέσα του.\n")
    rep = Adapter(None).adapt(d, PROFILES["dyslexia"])
    b = d.sections[0].blocks[0]
    assert rep.mode == "rules" and b.adapt_status == "rules" and len(b.adapted_text.split("\n")) == 2


def test_clean_profile_changes_no_words(fake_llm):
    llm = fake_llm(rewrite=lambda s, u, a: GOOD)
    d = doc()
    Adapter(llm).adapt(d, PROFILES["clean"])
    assert llm.calls == [] and d.sections[0].blocks[0].adapt_status == ""


def test_image_descriptions_are_drafts(fake_llm):
    d = readers.read_markdown("# Α\n\n![](data:image/png;base64,iVBORw0KGgo=)\n")
    Adapter(fake_llm(alt="Γράφος με πέντε κορυφές που ενώνονται με επτά ακμές."), vision_model="v").adapt(
        d, PROFILES["lowvision"])
    img = d.sections[0].blocks[0]
    assert img.alt_status == "draft" and img.alt.startswith("Γράφος")


def test_cancel(fake_llm):
    import pytest
    d = doc()
    with pytest.raises(Cancelled):
        Adapter(fake_llm(rewrite=lambda s, u, a: GOOD), should_stop=lambda: True).adapt(d, PROFILES["dyslexia"])


def test_unchanged_answer_is_not_labelled_as_ai(fake_llm):
    d = doc()
    Adapter(fake_llm(rewrite=lambda s, u, a: PARA)).adapt(d, PROFILES["dyslexia"])
    assert d.sections[0].blocks[0].adapt_status == "skipped"
