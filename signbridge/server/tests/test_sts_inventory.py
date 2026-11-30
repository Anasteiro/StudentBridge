"""Data-independent unit tests for STS-1 inventory & filename cleaning rules."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import sts_inventory as sts  # noqa: E402


def test_clean_name_copy_and_variant_suffixes():
    r1 = sts.clean_name("πίνακας (1)", "Επιστήμη")
    assert r1["cleaned"] == "πίνακας"
    assert r1["key"] == "πινακασ"
    assert r1["variant"] == 2
    assert any(n.startswith("copy_suffix") for n in r1["cleaning_notes"])

    r2 = sts.clean_name("μαμά_2", "Baby signs")
    assert r2["cleaned"] == "μαμά"
    assert r2["variant"] == 2
    assert "variant_suffix:_2" in r2["cleaning_notes"]


def test_clean_name_whitespace_and_punctuation():
    r = sts.clean_name("  Καλώς   ήρθατε!  ", "Γενικά")
    assert r["cleaned"] == "Καλώς ήρθατε"
    assert r["kind"] == "multi_word"
    assert "whitespace_trimmed" in r["cleaning_notes"]
    assert "trailing_punct" in r["cleaning_notes"]


def test_clean_name_latin_homoglyphs_only_inside_greek_tokens():
    # Greek word containing Latin 'A', 'E', 'O', 'p' homoglyphs -> fixed to Greek
    r = sts.clean_name("AEpOπλάνο", "Τεχνολογία")
    assert r["cleaned"] == "ΑΕρΟπλάνο"
    assert r["kind"] == "single_greek"
    assert "latin_homoglyph" in r["cleaning_notes"]

    # Pure Latin token next to Greek word stays intact ("διεύθυνση IP")
    r_mix = sts.clean_name("διεύθυνση IP", "tekhnologia-upologiston")
    assert r_mix["cleaned"] == "διεύθυνση IP"
    assert r_mix["kind"] == "mixed_script"
    assert "latin_homoglyph" not in r_mix["cleaning_notes"]

    # Pure English/brand name stays intact ("iPad")
    r_en = sts.clean_name("iPad", "Baby signs")
    assert r_en["cleaned"] == "iPad"
    assert r_en["kind"] == "english_or_latin"
    assert "latin_homoglyph" not in r_en["cleaning_notes"]


def test_clean_name_parentheticals_and_underscores():
    r_art = sts.clean_name("(η) ηθοποιός", "Τέχνη & Ψυχαγωγία")
    assert r_art["cleaned"] == "ηθοποιός"
    assert r_art["disambiguation"] == "η"
    assert r_art["kind"] == "single_greek"

    r_url = sts.clean_name("url (Ενιαίος Εντοπιστής Πόρων)", "tekhnologia-upologiston")
    assert r_url["cleaned"] == "url"
    assert r_url["kind"] == "english_or_latin"
    assert "Ενιαίος" in r_url["disambiguation"]

    r_pc = sts.clean_name("αρχείο Η_Υ", "tekhnologia-upologiston")
    assert r_pc["cleaned"] == "αρχείο Η/Υ"
    assert "slash_underscore:Η/Υ" in r_pc["cleaning_notes"]

    r_pair = sts.clean_name("ανύπαντρος_ανύπαντρη", "Τρόπος Ζωής")
    assert r_pair["cleaned"] == "ανύπαντρος"
    assert r_pair["alt_forms"] == ["ανύπαντρη"]

    r_num = sts.clean_name("10 000", "Γενικά")
    assert r_num["cleaned"] == "10000"
    assert r_num["kind"] == "number"

    r_deg = sts.clean_name("90°", "Επιστήμη")
    assert r_deg["cleaned"] == "90°"
    assert r_deg["kind"] == "other"


def test_category_specificity_and_duplicate_resolution():
    v_baby = {**sts.clean_name("υπολογιστής", "Baby signs"), "category": "Baby signs", "rel_path": "Baby signs/υπολογιστής.mp4"}
    v_cs = {**sts.clean_name("υπολογιστής", "tekhnologia-upologiston"), "category": "tekhnologia-upologiston", "rel_path": "tekhnologia-upologiston/υπολογιστής.mp4"}
    v_gen = {**sts.clean_name("υπολογιστής", "Γενικά"), "category": "Γενικά", "rel_path": "Γενικά/υπολογιστής.mp4"}

    winner, reason = sts.pick_best_video([v_baby, v_gen, v_cs])
    assert winner["category"] == "tekhnologia-upologiston"
    assert "tekhnologia-upologiston" in reason


def test_build_inventory_overlap_quarantine_and_sentences(tmp_path):
    # Synthetic STS directory
    sts_dir = tmp_path / "sts"
    for rel in [
        "Επιστήμη/πίνακας.mp4",
        "Baby signs/πίνακας.mp4",
        "Γενικά/βιβλίο.mp4",
        "Τεχνολογία/αλγόριθμος.mp4",
        "tekhnologia-upologiston/βάση δεδομένων.mp4",
        "Προτάσεις/Δεν επιτρέπονται φωτογραφίες.mp4",
        "Baby signs/iPad.mp4",
    ]:
        p = sts_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"")

    # Synthetic SignBridge signs directory
    signs_dir = tmp_path / "signs"
    (signs_dir / "poses").mkdir(parents=True)
    (signs_dir / "meta").mkdir(parents=True)
    (signs_dir / "library.json").write_text(json.dumps({
        "signs": [
            {"id": "book", "gloss": "ΒΙΒΛΙΟ", "words": ["βιβλίο"]},
            {"id": "board", "gloss": "ΠΙΝΑΚΑΣ", "words": ["πίνακας"]},
            {"id": "algo", "gloss": "ΑΛΓΟΡΙΘΜΟΣ", "words": ["αλγόριθμος"]},
        ]
    }, ensure_ascii=False), encoding="utf-8")
    # book = playable pose; board = quarantined pose; algo = unrecorded
    (signs_dir / "poses" / "book.json").write_text('{"fps":25,"frames":[{}]}', encoding="utf-8")
    (signs_dir / "poses" / "board.json").write_text('{"fps":25,"frames":[{}]}', encoding="utf-8")
    (signs_dir / "meta" / "quarantine.json").write_text(json.dumps({"broken": {"board": {"reasons": ["jump"]}}}), encoding="utf-8")

    inv = sts.build_inventory(sts_dir, signs_dir, repo_root=tmp_path)
    by_key = {e["key"]: e for e in inv["entries"]}

    assert by_key["βιβλιο"]["action"] == "keep_existing"
    assert by_key["πινακασ"]["action"] == "replace_quarantined"
    assert by_key["πινακασ"]["chosen"]["category"] == "Επιστήμη"
    assert by_key["αλγοριθμοσ"]["action"] == "fill_unrecorded"
    assert by_key["βαση δεδομενων"]["action"] == "import_multi_word"
    assert by_key["ipad"]["action"] == "import_english_or_latin"
    assert by_key["δεν επιτρεπονται φωτογραφιεσ"]["action"] == "exclude_sentence"
    assert len(inv["duplicates_cross_category"]) == 1
    assert len(inv["sentences"]) == 1

    md = sts.render_markdown(inv)
    assert "Δεν επιτρέπονται φωτογραφίες" in md
    assert "replace_quarantined" in md
