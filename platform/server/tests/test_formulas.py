"""Formulas are cut out before a rewrite and put back byte-identical (review R1-2)."""
from unibridge.adapter import Adapter
from unibridge.formulas import mask_formulas, unmask_formulas
from unibridge.model import Block, Document, Section
from unibridge.profiles import PROFILES

K03 = ("Είπαμε ότι για A∈ Rm×n,x∈ Rn το γινομένο Ax∈ Rm είναι ένα διάνυσμα μήκους m του οποίου η i-οστή εγγραφή "
       "είναι το εσωτερικό γινόμενο ⟨r⃗i,x⃗⟩ όπου ri η i-οστή γραμμή του A.")


def test_formulas_masked_greek_untouched_and_round_trip_exact():
    masked, spans = mask_formulas(K03)
    assert "A∈ Rm×n,x∈ Rn" in spans and "⟨r⃗i,x⃗⟩" in spans and "Ax∈ Rm" in spans
    assert "διάνυσμα μήκους" in masked and "∈" not in masked and "⟨" not in masked
    restored, problem = unmask_formulas(masked, spans)
    assert problem == "" and restored == K03


def test_plain_greek_has_no_spans():
    assert mask_formulas("Ένα δέντρο είναι συνεκτικός γράφος χωρίς κύκλους.") == (
        "Ένα δέντρο είναι συνεκτικός γράφος χωρίς κύκλους.", [])


def test_dropped_or_doubled_placeholders_are_refused():
    masked, spans = mask_formulas(K03)
    assert unmask_formulas(masked.replace("@2@", ""), spans)[1]          # one formula missing
    assert unmask_formulas(masked + " @1@", spans)[1]                     # one formula twice
    assert unmask_formulas(masked + " @99@", spans)[1]                    # an invented one


class FakeLLM:
    """Rewrites only the Greek: splits the masked sentence in two, keeps the placeholders as told."""
    def __init__(self):
        self.seen = []

    def chat(self, system, user, **kw):
        self.seen.append(user)
        if kw.get("as_json"):
            return "{}"
        text = user.split("Κείμενο:\n", 1)[1]
        return text.replace(" του οποίου", ". Σε αυτό")


def test_adapter_rewrites_prose_and_keeps_every_formula_exact():
    llm = FakeLLM()
    a = Adapter(llm)
    out, note = a._rewrite(K03, "Πίνακες", PROFILES["dyslexia"])
    assert out is not None, note
    for f in mask_formulas(K03)[1]:
        assert f in out                                                    # byte-identical
    assert "Σε αυτό" in out and "∈" not in llm.seen[0].split("Κείμενο:\n", 1)[1]   # the model never saw a symbol
