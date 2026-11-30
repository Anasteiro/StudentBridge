"""Beamer/PowerPoint build steps: a slide revealed bullet by bullet becomes one page per step in the PDF. In the
study space the student must see it once (the fullest step), labelled with the page range; ids stay stable."""
from unibridge.lessons import doc_blocks
from unibridge.model import Block, Document, Section

FOOT = "Γραμμική Άλγεβρα · ΕΚΠΑ"


def deck(*pages):
    return Document(title="d", source_name="d.pdf", source_type="pdf",
                    sections=[Section(title=f"Σελίδα {i + 1}", blocks=[Block(kind="paragraph", text=t) for t in p])
                              for i, p in enumerate(pages)])


def test_build_steps_collapse_to_the_fullest_page_with_a_range():
    d = deck(["Βάση", "Ορισμός: ένα σύνολο διανυσμάτων.", FOOT],
             ["Βάση", "Ορισμός: ένα σύνολο διανυσμάτων.", "Παράδειγμα: τα e1, e2.", FOOT],
             ["Βάση", "Ορισμός: ένα σύνολο διανυσμάτων.", "Παράδειγμα: τα e1, e2.", "Άσκηση: δείξτε το.", FOOT],
             ["Διάσταση", "Το πλήθος των διανυσμάτων μιας βάσης.", FOOT])
    out = doc_blocks(d)
    texts = [b["text"] for b in out]
    assert texts.count("Ορισμός: ένα σύνολο διανυσμάτων.") == 1           # once, not three times
    assert "Άσκηση: δείξτε το." in texts and "Το πλήθος των διανυσμάτων μιας βάσης." in texts
    kept = [b for b in out if b["text"] == "Βάση"][0]
    assert kept["block_id"] == "s2-b0"                                    # the original id of the fullest step
    assert kept["section"] == "Σελίδες 1–3"
    assert [b for b in out if b["text"] == "Διάσταση"][0]["section"] == "Σελίδα 4"


def test_ordinary_slides_with_a_shared_footer_are_untouched():
    d = deck(["Πίνακες", "Ένας πίνακας m×n.", FOOT], ["Ορίζουσα", "Η ορίζουσα ενός τετραγωνικού πίνακα.", FOOT],
             [FOOT])
    out = doc_blocks(d)
    assert [b["section"] for b in out if b["text"] != FOOT] == ["Σελίδα 1", "Σελίδα 1", "Σελίδα 2", "Σελίδα 2"]
    # a page holding only the footer is a page of its own content, not a build step of the next one (there is none)
    assert len([b for b in out if b["text"] == FOOT]) == 3


def test_text_that_grows_inside_a_block_is_a_build_step_too():
    d = deck(["Θεώρημα 1", "Κάθε δέντρο"], ["Θεώρημα 1", "Κάθε δέντρο με n κορυφές έχει n − 1 ακμές."])
    out = doc_blocks(d)
    assert [b["text"] for b in out] == ["Θεώρημα 1", "Κάθε δέντρο με n κορυφές έχει n − 1 ακμές."]
    assert out[0]["section"] == "Σελίδες 1–2"


def test_documents_that_are_not_slides_keep_every_section():
    doc = Document(title="n", source_name="n.md", source_type="markdown",
                   sections=[Section(title="Α", blocks=[Block(kind="paragraph", text="Επανάληψη.")]),
                             Section(title="Β", blocks=[Block(kind="paragraph", text="Επανάληψη."),
                                                        Block(kind="paragraph", text="Νέο.")])])
    assert len(doc_blocks(doc)) == 3
