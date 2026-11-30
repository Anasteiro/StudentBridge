from unibridge import guards

ORIG = ("Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές και δεν περιέχει κύκλους, σύμφωνα με το "
        "θεώρημα που διδάσκεται στο ΕΚΠΑ από το 1998 στο μάθημα Discrete Math.")


def test_good_rewrite_passes():
    out = ("Ένα δέντρο έχει n κορυφές.\nΈχει ακριβώς n - 1 ακμές.\nΔεν περιέχει κύκλους.\n"
           "Αυτό είναι θεώρημα του μαθήματος Discrete Math στο ΕΚΠΑ από το 1998.")
    assert guards.check_rewrite(ORIG, out).ok


def test_dropped_number_and_term_are_caught():
    v = guards.check_rewrite(ORIG, "Ένα δέντρο έχει n κορυφές και n - 1 ακμές.\nΔεν έχει κύκλους.\nΕίναι θεώρημα.")
    assert not v.ok
    assert "1998" in v.missing and "ΕΚΠΑ" in v.missing and "Discrete" in " ".join(v.missing)


def test_lost_negation_is_caught():
    out = ("Ένα δέντρο έχει n κορυφές και ακριβώς n - 1 ακμές.\nΠεριέχει κύκλους.\n"
           "Θεώρημα του Discrete Math, ΕΚΠΑ, 1998.")
    v = guards.check_rewrite(ORIG, out)
    assert not v.ok and any("άρνηση" in p for p in v.problems)


def test_invented_number_is_caught():
    out = ("Ένα δέντρο με n κορυφές έχει ακριβώς n - 1 ακμές.\nΔεν περιέχει κύκλους.\n"
           "Θεώρημα του Discrete Math στο ΕΚΠΑ από το 1998, με 3 αποδείξεις.")
    v = guards.check_rewrite(ORIG, out)
    assert not v.ok and any("3" in p for p in v.problems)


def test_english_answer_is_caught():
    v = guards.check_rewrite(ORIG, "A tree with n vertices has n - 1 edges and no cycles, ΕΚΠΑ 1998 Discrete Math. Δεν.")
    assert not v.ok


def test_greek_letters_are_not_treated_as_maths():
    # «που», «Σήμερα» contain π / Σ, which must not become 'protected formulas'
    items = guards.protected_items("Σήμερα δείχνουμε που βρίσκεται η λύση.")
    assert items == []


def test_formula_tokens_protected():
    items = guards.protected_items("Ισχύει ότι Σ deg(v) = 2|E| για κάθε γράφο G.")
    assert "2|E|" in items or "=" in items
    assert "deg(v)" in items


def test_grounded_rejects_numbers_not_in_source():
    src = "Ο γράφος έχει 5 κορυφές και 7 ακμές."
    assert guards.grounded("Ο γράφος έχει 5 κορυφές.", src)
    assert not guards.grounded("Ο γράφος έχει 9 κορυφές.", src)


def test_clean_model_text_removes_wrapping():
    raw = 'Ορίστε το απλοποιημένο κείμενο:\n\n- **Πρώτο** σημείο.\n2. Δεύτερο σημείο.'
    assert guards.clean_model_text(raw) == "Πρώτο σημείο.\nΔεύτερο σημείο."


def test_formula_operator_and_antonym_flips_are_caught():
    """Added after tools/guard_bench.py found 0 % for these two kinds of planted error."""
    o = "Αν det(A) ≠ 0, τότε το σύστημα Ax = b έχει μοναδική λύση."
    assert not guards.check_rewrite(o, "Αν det(A) = 0, τότε το σύστημα Ax = b έχει μοναδική λύση.", check_words=False).ok
    o2 = "Αν ο ρυθμός μάθησης αυξηθεί πολύ, η εκπαίδευση μπορεί να μη συγκλίνει."
    v = guards.check_rewrite(o2, "Αν ο ρυθμός μάθησης μειωθεί πολύ, η εκπαίδευση μπορεί να μη συγκλίνει.", check_words=False)
    assert not v.ok and "αντίθετ" in v.note()
    # meaning kept: split into two sentences, same symbols, same words
    ok = guards.check_rewrite(o, "Αν det(A) ≠ 0. Τότε το σύστημα Ax = b έχει μοναδική λύση.", check_words=False)
    assert ok.ok
    assert guards.operator_changes("μη-μηδενικές στήλες", "οι μη-μηδενικές στήλες") == []   # hyphens are not minus
