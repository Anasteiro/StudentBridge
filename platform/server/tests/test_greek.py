from unibridge import greek


def test_greek_question_mark_ends_sentence_not_clause():
    s = greek.split_sentences("Τι είναι γράφος; Είναι ένα σύνολο κορυφών.")
    assert s == ["Τι είναι γράφος;", "Είναι ένα σύνολο κορυφών."]


def test_abbreviations_and_decimals_do_not_split():
    s = greek.split_sentences("Π.χ. ένα δέντρο, δηλ. γράφος χωρίς κύκλους, έχει 2.5 φύλλα κ.λπ. κατά μέσο όρο. Τέλος.")
    assert len(s) == 2
    assert "2.5" in s[0]


def test_greek_question_mark_codepoint():
    assert greek.split_sentences("Πού; Εδώ.") == greek.split_sentences("Πού; Εδώ.")


def test_syllables():
    assert greek.syllables("αλγόριθμος") == 4
    assert greek.syllables("ουρανός") == 3     # ου is one sound
    assert greek.syllables("κορυφή") == 3
    assert greek.syllables("graph") == 1


def test_norm_ignores_accents_case_and_final_sigma():
    assert greek.norm("Αλγόριθμος") == greek.norm("ΑΛΓΟΡΙΘΜΟΣ") == "αλγοριθμοσ"


def test_rule_simplify_cuts_only_at_safe_points_and_keeps_every_word():
    t = ("Ο αλγόριθμος του Dijkstra βρίσκει τη συντομότερη διαδρομή σε γράφο με μη αρνητικά βάρη, όμως ο "
         "Bellman-Ford δουλεύει και με αρνητικά βάρη χωρίς πρόβλημα στις περισσότερες περιπτώσεις.")
    out = greek.rule_simplify(t)
    assert len(out) == 2 and out[1].startswith("Όμως")
    assert greek.norm(" ".join(out)).replace(".", "").replace(",", "") == \
        greek.norm(t).replace(".", "").replace(",", "")


def test_rule_simplify_does_not_make_fragments_with_enw():
    t = ("Οι κατευθυνόμενοι γράφοι έχουν ακμές με φορά από μια κορυφή προς μια άλλη κορυφή, ενώ οι μη "
         "κατευθυνόμενοι γράφοι έχουν ακμές χωρίς φορά και συμμετρικές σχέσεις.")
    assert len(greek.rule_simplify(t)) == 1


def test_readability_drops_when_sentences_are_shorter():
    long = "Ένας γράφος έχει κορυφές και ακμές και κάθε ακμή συνδέει δύο κορυφές και ο βαθμός μετρά ακμές."
    short = "Ένας γράφος έχει κορυφές και ακμές.\nΚάθε ακμή συνδέει δύο κορυφές.\nΟ βαθμός μετρά ακμές."
    assert greek.readability(short)["words_per_sentence"] < greek.readability(long)["words_per_sentence"]


def test_greek_ratio():
    assert greek.greek_ratio("Γεια σου κόσμε") == 1.0
    assert greek.greek_ratio("Hello world") == 0.0


def test_easy_read_features_passive_nominal_clauses():
    passive = greek.readability("Η άσκηση λύθηκε από τους φοιτητές. Τα αποτελέσματα παρουσιάζονται στον πίνακα.")
    active = greek.readability("Οι φοιτητές έλυσαν την άσκηση. Ο πίνακας δείχνει τα αποτελέσματα.")
    assert passive["passive_pct"] > active["passive_pct"] == 0
    nominal = greek.readability("Η εφαρμογή της μεθόδου απαιτεί την κατανόηση της διαδικασίας ανάλυσης.")
    verbal = greek.readability("Για να εφαρμόσεις τη μέθοδο, πρέπει να καταλάβεις πώς αναλύουμε.")
    assert nominal["nominal_pct"] > verbal["nominal_pct"]
    nested = greek.readability("Ο αλγόριθμος που είδαμε, ο οποίος τερματίζει όταν η λίστα αδειάσει, είναι γρήγορος.")
    flat = greek.readability("Είδαμε τον αλγόριθμο. Τερματίζει με άδεια λίστα. Είναι γρήγορος.")
    assert nested["clauses_per_sentence"] >= 4 and flat["clauses_per_sentence"] == 1


def test_easy_read_features_not_fooled_by_short_or_active_words():
    r = greek.readability("Το παιδί βοηθεί τη μητέρα του και τρώει.")
    assert r["passive_pct"] == 0 and r["nominal_pct"] == 0
