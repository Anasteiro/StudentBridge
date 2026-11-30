"""The connector reads lecturer names and Uniflix links from eClass course pages, and never the student's own name.
Runs the real extension code in Chrome (skipped where Chrome/Playwright are missing)."""
import shutil
from pathlib import Path

import pytest

pw = pytest.importorskip("playwright.sync_api")
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chrome")
pytestmark = pytest.mark.skipif(not CHROME, reason="no Chrome")
SRC = (Path(__file__).parents[2] / "extension" / "src" / "eclass_parser.js").read_text(encoding="utf-8")

CASES = {
    '<h1>K04 Εισαγωγή στον Προγραμματισμό (2026)</h1><div><i class="fa-solid fa-user"></i> <span>Θανάσης Αυγερινός, '
    'Παναγιώτης Σταματόπουλος</span></div><a href="https://uniflix.uoa.gr/vod/search?c=6973d135dac3b95f9358c612">x</a>'
    '<a href="https://uniflix.uoa.gr.evil.com/vod/search?c=1">y</a><a href="http://uniflix.uoa.gr/vod/player?id=1">z</a>':
        (["Θανάσης Αυγερινός", "Παναγιώτης Σταματόπουλος"], ["https://uniflix.uoa.gr/vod/search?c=6973d135dac3b95f9358c612"]),
    '<div><span class="fa fa-user"></span> Νάκος Βασίλειος</div><div><i class="fa-solid fa-users"></i> 120 φοιτητές</div>':
        (["Νάκος Βασίλειος"], []),
    '<div><i class="fa fa-user"></i> Ο λογαριασμός μου και ρυθμίσεις του προφίλ</div>': ([], []),
    '<nav class="navbar"><a href="#"><i class="fa-solid fa-user"></i> Αντώνης Αναστασίου</a></nav>'
    '<header><div><i class="fa fa-user"></i> Μαρία Παπά</div></header>': ([], []),
    '<nav><a><i class="fa fa-user"></i> Αντώνης Αναστασίου</a></nav><main><div><i class="fa fa-user"></i> '
    'Δρ. Γιώργος Παπαδόπουλος και Ελένη Κ. Νικολάου</div></main>': (["Δρ. Γιώργος Παπαδόπουλος", "Ελένη Κ. Νικολάου"], []),
}


def test_course_facts():
    with pw.sync_playwright() as p:
        br = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        pg = br.new_page()
        try:
            for html, (names, links) in CASES.items():
                pg.set_content("<html><body>" + html + "</body></html>")
                pg.add_script_tag(content=SRC)
                got = pg.evaluate("[SBParser.parseInstructors(document), SBParser.parseVideoLinks(document, 'https://eclass.uoa.gr/')]")
                assert got == [names, links], html
        finally:
            br.close()
