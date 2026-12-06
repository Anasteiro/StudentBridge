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


def test_spoken_numbers():
    from unibridge.guards import spoken_numbers
    assert spoken_numbers("έναν γράφο με πέντε κορυφές και επτά ακμές") == {"5", "7"}
    assert spoken_numbers("είκοσι πέντε φοιτητές, δύο χιλιάδες λέξεις, εκατόν δέκα") == {"25", "2000", "110"}
    assert spoken_numbers("μία ακμή και ένας κόμβος") == set()            # articles are not numbers


def test_digits_for_number_words_and_prose_operators_pass():
    orig = ("Στη διαφάνεια βλέπετε έναν γράφο με πέντε κορυφές και επτά ακμές. Το άθροισμα των βαθμών "
            "βγαίνει δεκατέσσερα, δηλαδή δύο επί επτά.")
    good = "Ο γράφος έχει 5 κορυφές και 7 ακμές.\nΆθροισμα βαθμών = 14 = 2 × 7."
    assert guards.check_rewrite(orig, good).ok, guards.check_rewrite(orig, good).note()
    bad = "Ο γράφος έχει 5 κορυφές και 8 ακμές.\nΆθροισμα βαθμών = 14 = 2 × 7."
    assert not guards.check_rewrite(orig, bad).ok                              # 8 is still invented


def test_operators_still_guarded_when_the_original_has_a_formula():
    assert not guards.check_rewrite("Ισχύει ότι a + b = c για κάθε θετικό a και b.",
                             "Ισχύει ότι a + b ≠ c για κάθε θετικό a και b.").ok
    assert not guards.check_rewrite("Για κάθε κορυφή ο βαθμός είναι άρτιος σε αυτόν τον γράφο.",
                             "Για κάθε κορυφή ο βαθμός ≥ άρτιος σε αυτόν τον γράφο.").ok


def test_count_moved_to_another_noun_is_caught():
    orig = ("Στη διαφάνεια βλέπετε έναν γράφο με πέντε κορυφές και επτά ακμές. Το άθροισμα των βαθμών "
            "βγαίνει δεκατέσσερα, δηλαδή δύο επί επτά.")
    invented = "Ο γράφος έχει 5 κορυφές και 7 ακμές.\nΆθροισμα βαθμών = 14 = 2 × 7 (ο γράφος έχει 2 κορυφές με βαθμό 7)."
    v = guards.check_rewrite(orig, invented)
    assert not v.ok and "2 κορυφ" in v.note()


def test_unbalanced_bracket_is_not_part_of_a_term():
    items = guards.protected_items("Ένας γράφος G = (V, E) και η συνάρτηση f(x) με όριο lim(f).")
    assert "E)" not in items and "f(x)" in items
