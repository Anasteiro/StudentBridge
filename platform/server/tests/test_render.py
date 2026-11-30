from unibridge import checks, readers
from unibridge.adapter import Adapter
from unibridge.profiles import PROFILES
from unibridge.render import render


def test_every_profile_passes_output_checks(samples):
    for f in samples.iterdir():
        for p in PROFILES.values():
            d = readers.read_any(f.read_bytes(), f.name)
            rep = Adapter(None).adapt(d, p)
            html = render(d, p, rep)
            assert checks.check_output(html) == [], (f.name, p.id, checks.check_output(html))
            assert '<html lang="el">' in html


def test_text_is_escaped():
    d = readers.read_markdown('# <script>alert(1)</script>\n\nΚείμενο <img src=x onerror="alert(1)">\n')
    html = render(d, PROFILES["clean"])
    assert "<script>alert(1)" not in html and "onerror=\"alert" not in html


def test_original_always_available_for_adapted_blocks():
    d = readers.read_markdown("# Α\n\nΟ γράφος έχει πολλές κορυφές και ακμές που τις συνδέουν μεταξύ τους με "
                              "διάφορους τρόπους· όμως το δέντρο δεν έχει καθόλου κύκλους μέσα του.\n")
    rep = Adapter(None).adapt(d, PROFILES["dyslexia"])
    html = render(d, PROFILES["dyslexia"], rep)
    assert 'class="orig"' in html and "Πρωτότυπο" in html


def test_author_report_finds_problems(samples):
    d = readers.read_any((samples / "διάλεξη_γράφοι.pptx").read_bytes(), "διάλεξη_γράφοι.pptx")
    found = " ".join(f["text"] for f in checks.author_report(d))
    assert "χωρίς περιγραφή" in found and "χωρίς τίτλο" in found
    assert checks.author_report(d)[0]["severity"] == "high"
