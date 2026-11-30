# STS-1 Inventory: Spread the Sign Greek Videos

- **Source (read-only):** `C:\Users\aanas\PycharmProjects\WelcomeScreen\spreadthesign_greek_all`
- **Licence:** Spread the Sign (team-internal only; never in git) — no video, pose, or sign data is committed to git.
- **Library compared against:** 1148 entries (1165 poses, 26 quarantined).

## 1. Summary

| Metric | Count |
|---|---:|
| Total `.mp4` videos scanned | **9761** |
| Categories | 17 |
| Distinct normalized keys (accents/case/final-sigma folded, cleaned) | **8045** |
| Cross-category duplicate keys (same word in 2+ folders) | 1280 |
| Same-category variant duplicates (`_2`, `_3`, `_4`) | 149 |
| Filenames requiring cleaning rules | 324 |
| `Προτάσεις` folder videos (excluded from single-sign import) | 26 (22 unique to `Προτάσεις`) |

### Overlap & Import Disposition

| Disposition | Keys | Rule |
|---|---:|---|
| `keep_existing` | **707** | Existing playable (non-quarantined) sign kept untouched |
| `replace_quarantined` | **11** | Existing sign is quarantined/broken — STS candidate replaces it (behind accuracy gate) |
| `fill_unrecorded` | **12** | Existing library/lecture-plan sign has no pose yet — STS fills it |
| `import_single_greek` | **4411** | New single Greek word |
| `import_multi_word` | **2715** | New multi-word Greek phrase (2+ words, outside `Προτάσεις`) |
| `import_english_or_latin` | **42** | Pure English/Latin term (e.g. `iPad`, `byte`, `AIDS`) — review before import |
| `import_mixed_script` | **23** | Mixed Greek + Latin phrase (e.g. `διεύθυνση IP`, `μνήμη ram`) |
| `import_number` | **98** | Number sign not already recorded |
| `import_other` | **4** | Symbol / measurement entries (e.g. `45°`, `90°`, `180°`, `360°`) |
| `exclude_sentence` | **22** | Whole sentence/exclamation in `Προτάσεις` — do NOT import as single sign |
| **Total new import candidates** | **7293** | Plus 11 quarantine replacements + 12 unrecorded fills |

### Import Priority Tiers (for STS-3 behind the SA1/SA2 accuracy gate)

| Tier | Keys | Definition |
|---|---:|---|
| **Tier 1** | **33** | Lecture vocabulary/transcripts + `lecture_plan.json` + quarantine replacements + unrecorded fills |
| **Tier 2** | **4692** | Academic & general categories (`tekhnologia-upologiston`, `Επιστήμη`, `Τεχνολογία`, `Παιδαγωγικά`, `Γλώσσα`, `Γενικά`, `Κοινωνικές Σπουδές`) |
| **Tier 3** | **2591** | Remaining categories |

## 2. Categories (ordered by specificity priority)

When the same word appears in 2+ categories, the more specific / academic category wins (e.g. `tekhnologia-upologiston` / `Επιστήμη` / `Τεχνολογία` over `Γενικά` / `Νοηματική Γλώσσα για Αρχάριους` / `Baby signs`).

| Priority | Category | `.mp4` videos | Import tier |
|---:|---|---:|---|
| 1 | `tekhnologia-upologiston` | 169 | Tier 2 (academic/general) |
| 2 | `Επιστήμη` | 554 | Tier 2 (academic/general) |
| 3 | `Τεχνολογία` | 354 | Tier 2 (academic/general) |
| 4 | `Παιδαγωγικά` | 351 | Tier 2 (academic/general) |
| 5 | `Υγεία & Ιατρική` | 788 | Tier 3 |
| 6 | `Κοινωνικές Σπουδές` | 2127 | Tier 2 (academic/general) |
| 7 | `Γεωγραφία & Ταξίδια` | 211 | Tier 3 |
| 8 | `Αθλητισμός & Αναψυχή` | 424 | Tier 3 |
| 9 | `Τέχνη & Ψυχαγωγία` | 552 | Tier 3 |
| 10 | `Φαγητά & Ποτά` | 274 | Tier 3 |
| 11 | `Θρησκεία` | 309 | Tier 3 |
| 12 | `Τρόπος Ζωής` | 787 | Tier 3 |
| 13 | `Γλώσσα` | 1704 | Tier 2 (academic/general) |
| 14 | `Γενικά` | 724 | Tier 2 (academic/general) |
| 15 | `Νοηματική Γλώσσα για Αρχάριους` | 185 | Tier 3 |
| 16 | `Baby signs` | 222 | Tier 3 |
| 17 | `Προτάσεις` | 26 | excluded (sentences) |

## 3. Overlap: Quarantine Replacements (11) & Unrecorded Fills (12)

### Quarantined/broken signs replaceable by STS

| Word | Existing ID | Gloss | Chosen STS category | File |
|---|---|---|---|---|
| `μαγαζί` | `g-cff7c716` | ΜΑΓΑΖΙ | `Κοινωνικές Σπουδές` | `μαγαζί.mp4` |
| `πίνω` | `g-d2aaceae` | ΠΙΝΩ | `Φαγητά & Ποτά` | `πίνω.mp4` |
| `ποιος` | `who` | ΠΟΙΟΣ | `Γλώσσα` | `ποιος.mp4` |
| `προς` | `g-f760a5e2` | ΠΡΟΣ | `Γλώσσα` | `προς.mp4` |
| `συν` | `g-ce8725c6` | ΣΥΝ | `Γλώσσα` | `συν.mp4` |
| `βαρετός` | `lec_boring` | ΒΑΡΕΤΟ | `Γενικά` | `βαρετός.mp4` |
| `λίγο` | `little` | ΛΙΓΟ | `Γενικά` | `λίγο.mp4` |
| `πονάω` | `g-f529af41` | ΠΟΝΑΩ | `Γενικά` | `πονάω.mp4` |
| `ποσό` | `how-much` | ΠΟΣΟ | `Γενικά` | `ποσό.mp4` |
| `προτιμώ` | `lec_prefer` | ΠΡΟΤΙΜΩ | `Γενικά` | `προτιμώ.mp4` |
| `ραντεβού` | `g-df9d4fa4` | ΡΑΝΤΕΒΟΥ | `Γενικά` | `ραντεβού.mp4` |

### Unrecorded existing signs fillable by STS (showing up to 30 of 12)

| Word | Existing ID | Gloss | Chosen STS category | File |
|---|---|---|---|---|
| `βαθμός` | `grade` | ΒΑΘΜΟΣ | `Παιδαγωγικά` | `βαθμός.mp4` |
| `διδάσκω` | `teach` | ΔΙΔΑΣΚΩ | `Παιδαγωγικά` | `διδάσκω.mp4` |
| `βοήθεια` | `help` | ΒΟΗΘΑΩ | `Υγεία & Ιατρική` | `βοήθεια.mp4` |
| `δεδομένα` | `data` | ΔΕΔΟΜΕΝΑ | `Κοινωνικές Σπουδές` | `δεδομένα.mp4` |
| `εργασία` | `homework` | ΕΡΓΑΣΙΑ | `Κοινωνικές Σπουδές` | `εργασία.mp4` |
| `κεφάλαιο` | `chapter` | ΚΕΦΑΛΑΙΟ | `Κοινωνικές Σπουδές` | `κεφάλαιο.mp4` |
| `τελευταίος` | `last` | ΤΕΛΕΥΤΑΙΟ | `Αθλητισμός & Αναψυχή` | `τελευταίος.mp4` |
| `λύση` | `solve` | ΛΥΝΩ | `Γλώσσα` | `λύση.mp4` |
| `παράδειγμα` | `example` | ΠΑΡΑΔΕΙΓΜΑ | `Γλώσσα` | `παράδειγμα.mp4` |
| `σημαντικά` | `important` | ΣΗΜΑΝΤΙΚΟ | `Γλώσσα` | `σημαντικά.mp4` |
| `σύνολο` | `set` | ΣΥΝΟΛΟ | `Γλώσσα` | `σύνολο.mp4` |
| `λεπτό` | `minute` | ΛΕΠΤΟ | `Γενικά` | `λεπτό.mp4` |

## 4. Top Lecture-Vocabulary STS Candidates (16 total)

Words found in committed lecture transcripts (`διάλεξη_7_γράφοι.vtt`, `διάλεξη.vtt`, `sample_el.srt`) or `lecture_plan.json` that are currently missing, unrecorded, or quarantined:

| Word | Action | Kind | Chosen category | File |
|---|---|---|---|---|
| `συνδέω` | `import_single_greek` | `single_greek` | `Τεχνολογία` | `συνδέω.mp4` |
| `βαθμός` | `fill_unrecorded` | `single_greek` | `Παιδαγωγικά` | `βαθμός.mp4` |
| `ακμή` | `import_single_greek` | `single_greek` | `Υγεία & Ιατρική` | `ακμή.mp4` |
| `διαφάνεια` | `import_single_greek` | `single_greek` | `Κοινωνικές Σπουδές` | `διαφάνεια.mp4` |
| `κεφάλαιο` | `fill_unrecorded` | `single_greek` | `Κοινωνικές Σπουδές` | `κεφάλαιο.mp4` |
| `βγαίνω` | `import_single_greek` | `single_greek` | `Γλώσσα` | `βγαίνω.mp4` |
| `δυσκολία` | `import_single_greek` | `single_greek` | `Γλώσσα` | `δυσκολία.mp4` |
| `ξεκινώ` | `import_single_greek` | `single_greek` | `Γλώσσα` | `ξεκινώ.mp4` |
| `παράδειγμα` | `fill_unrecorded` | `single_greek` | `Γλώσσα` | `παράδειγμα.mp4` |
| `περνώ` | `import_single_greek` | `single_greek` | `Γλώσσα` | `περνώ.mp4` |
| `πλήθος` | `import_single_greek` | `single_greek` | `Γλώσσα` | `πλήθος.mp4` |
| `συνεκτικός` | `import_single_greek` | `single_greek` | `Γλώσσα` | `συνεκτικός.mp4` |
| `σύνολο` | `fill_unrecorded` | `single_greek` | `Γλώσσα` | `σύνολο.mp4` |
| `υπάρχω` | `import_single_greek` | `single_greek` | `Γλώσσα` | `υπάρχω.mp4` |
| `βαρετός` | `replace_quarantined` | `single_greek` | `Γενικά` | `βαρετός.mp4` |
| `προτιμώ` | `replace_quarantined` | `single_greek` | `Γενικά` | `προτιμώ.mp4` |

## 5. Cross-Category Duplicates (1280 keys)

Sample of words present in 2+ folders and the specificity rule applied (full list in the JSON plan):

| Word | Videos | All categories | Winner | Why |
|---|---:|---|---|---|
| `πόδι` | 6 | `Baby signs`, `Επιστήμη`, `Νοηματική Γλώσσα για Αρχάριους` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους' |
| `αεροπλάνο` | 5 | `Baby signs`, `Γεωγραφία & Ταξίδια`, `Τεχνολογία` | `Τεχνολογία` | preferred 'Τεχνολογία' (rank 3) over 'Baby signs', 'Γεωγραφία & Ταξίδια' |
| `αποθήκη` | 5 | `Γλώσσα`, `Κοινωνικές Σπουδές`, `Τέχνη & Ψυχαγωγία`, `Τρόπος Ζωής` | `Κοινωνικές Σπουδές` | preferred 'Κοινωνικές Σπουδές' (rank 6) over 'Γλώσσα', 'Τέχνη & Ψυχαγωγία', 'Τρόπος Ζωής' |
| `αυτοκίνητο` | 5 | `Baby signs`, `Γεωγραφία & Ταξίδια`, `Νοηματική Γλώσσα για Αρχάριους`, `Τεχνολογία` | `Τεχνολογία` | preferred 'Τεχνολογία' (rank 3) over 'Baby signs', 'Γεωγραφία & Ταξίδια', 'Νοηματική Γλώσσα για Αρχάριους' |
| `καλός` | 5 | `Γενικά`, `Γλώσσα`, `Νοηματική Γλώσσα για Αρχάριους` | `Γλώσσα` | preferred 'Γλώσσα' (rank 13) over 'Γενικά', 'Νοηματική Γλώσσα για Αρχάριους' |
| `λάμπα` | 5 | `Baby signs`, `Νοηματική Γλώσσα για Αρχάριους`, `Τεχνολογία`, `Τρόπος Ζωής` | `Τεχνολογία` | preferred 'Τεχνολογία' (rank 3) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους', 'Τρόπος Ζωής' |
| `παράφραση` | 5 | `Γλώσσα`, `Παιδαγωγικά`, `Τέχνη & Ψυχαγωγία` | `Παιδαγωγικά` | preferred 'Παιδαγωγικά' (rank 4) over 'Γλώσσα', 'Τέχνη & Ψυχαγωγία' |
| `πορτοκάλι` | 5 | `Baby signs`, `Γενικά`, `Νοηματική Γλώσσα για Αρχάριους`, `Φαγητά & Ποτά` | `Φαγητά & Ποτά` | preferred 'Φαγητά & Ποτά' (rank 10) over 'Baby signs', 'Γενικά', 'Νοηματική Γλώσσα για Αρχάριους' |
| `σπίτι` | 5 | `Baby signs`, `Γλώσσα`, `Νοηματική Γλώσσα για Αρχάριους`, `Τέχνη & Ψυχαγωγία` | `Τέχνη & Ψυχαγωγία` | preferred 'Τέχνη & Ψυχαγωγία' (rank 9) over 'Baby signs', 'Γλώσσα', 'Νοηματική Γλώσσα για Αρχάριους' |
| `τόνος` | 5 | `Γλώσσα`, `Επιστήμη`, `Τέχνη & Ψυχαγωγία`, `Φαγητά & Ποτά` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Γλώσσα', 'Τέχνη & Ψυχαγωγία', 'Φαγητά & Ποτά' |
| `τρέμω` | 5 | `Γενικά`, `Γλώσσα`, `Τεχνολογία`, `Υγεία & Ιατρική` | `Τεχνολογία` | preferred 'Τεχνολογία' (rank 3) over 'Γενικά', 'Γλώσσα', 'Υγεία & Ιατρική' |
| `αναμόρφωση` | 4 | `Γλώσσα`, `Θρησκεία`, `Κοινωνικές Σπουδές`, `Τέχνη & Ψυχαγωγία` | `Κοινωνικές Σπουδές` | preferred 'Κοινωνικές Σπουδές' (rank 6) over 'Γλώσσα', 'Θρησκεία', 'Τέχνη & Ψυχαγωγία' |
| `γενεαλογία` | 4 | `Επιστήμη`, `Τρόπος Ζωής` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Τρόπος Ζωής' |
| `γιογιό` | 4 | `Baby signs`, `Αθλητισμός & Αναψυχή`, `Τρόπος Ζωής` | `Αθλητισμός & Αναψυχή` | preferred 'Αθλητισμός & Αναψυχή' (rank 8) over 'Baby signs', 'Τρόπος Ζωής' |
| `δεινόσαυρος` | 4 | `Baby signs`, `Επιστήμη`, `Κοινωνικές Σπουδές`, `Νοηματική Γλώσσα για Αρχάριους` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Baby signs', 'Κοινωνικές Σπουδές', 'Νοηματική Γλώσσα για Αρχάριους' |
| `δίδυμος` | 4 | `Θρησκεία`, `Νοηματική Γλώσσα για Αρχάριους`, `Τρόπος Ζωής`, `Υγεία & Ιατρική` | `Υγεία & Ιατρική` | preferred 'Υγεία & Ιατρική' (rank 5) over 'Θρησκεία', 'Νοηματική Γλώσσα για Αρχάριους', 'Τρόπος Ζωής' |
| `εγκαταλείπω` | 4 | `Αθλητισμός & Αναψυχή`, `Κοινωνικές Σπουδές`, `Παιδαγωγικά` | `Παιδαγωγικά` | preferred 'Παιδαγωγικά' (rank 4) over 'Αθλητισμός & Αναψυχή', 'Κοινωνικές Σπουδές' |
| `καναπές` | 4 | `Baby signs`, `Νοηματική Γλώσσα για Αρχάριους`, `Τρόπος Ζωής` | `Τρόπος Ζωής` | preferred 'Τρόπος Ζωής' (rank 12) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους' |
| `καραβίδα` | 4 | `Baby signs`, `Επιστήμη`, `Φαγητά & Ποτά` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Baby signs', 'Φαγητά & Ποτά' |
| `κλαίω` | 4 | `Baby signs`, `Γενικά`, `Γλώσσα`, `Νοηματική Γλώσσα για Αρχάριους` | `Γλώσσα` | preferred 'Γλώσσα' (rank 13) over 'Baby signs', 'Γενικά', 'Νοηματική Γλώσσα για Αρχάριους' |
| `μαμά` | 4 | `Baby signs`, `Τρόπος Ζωής` | `Τρόπος Ζωής` | preferred 'Τρόπος Ζωής' (rank 12) over 'Baby signs' |
| `μωβ` | 4 | `Baby signs`, `Γενικά`, `Νοηματική Γλώσσα για Αρχάριους` | `Γενικά` | preferred 'Γενικά' (rank 14) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους' |
| `νερό` | 4 | `Baby signs`, `Επιστήμη`, `Νοηματική Γλώσσα για Αρχάριους`, `Φαγητά & Ποτά` | `Επιστήμη` | preferred 'Επιστήμη' (rank 2) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους', 'Φαγητά & Ποτά' |
| `όμορφος` | 4 | `Γενικά`, `Γλώσσα`, `Τρόπος Ζωής` | `Τρόπος Ζωής` | preferred 'Τρόπος Ζωής' (rank 12) over 'Γενικά', 'Γλώσσα' |
| `παιδί` | 4 | `Baby signs`, `Κοινωνικές Σπουδές`, `Νοηματική Γλώσσα για Αρχάριους` | `Κοινωνικές Σπουδές` | preferred 'Κοινωνικές Σπουδές' (rank 6) over 'Baby signs', 'Νοηματική Γλώσσα για Αρχάριους' |
| `παρακολουθώ` | 4 | `Baby signs`, `Γλώσσα` | `Γλώσσα` | preferred 'Γλώσσα' (rank 13) over 'Baby signs' |
| `πιτσαδόρος` | 4 | `Κοινωνικές Σπουδές`, `Φαγητά & Ποτά` | `Κοινωνικές Σπουδές` | preferred 'Κοινωνικές Σπουδές' (rank 6) over 'Φαγητά & Ποτά' |
| `ποδήλατο` | 4 | `Baby signs`, `Αθλητισμός & Αναψυχή`, `Τεχνολογία` | `Τεχνολογία` | preferred 'Τεχνολογία' (rank 3) over 'Baby signs', 'Αθλητισμός & Αναψυχή' |
| `ποντίκι` | 4 | `Baby signs`, `tekhnologia-upologiston`, `Επιστήμη`, `Νοηματική Γλώσσα για Αρχάριους` | `tekhnologia-upologiston` | preferred 'tekhnologia-upologiston' (rank 1) over 'Baby signs', 'Επιστήμη', 'Νοηματική Γλώσσα για Αρχάριους' |
| `προσαρμογή` | 4 | `Γλώσσα`, `Τέχνη & Ψυχαγωγία` | `Τέχνη & Ψυχαγωγία` | preferred 'Τέχνη & Ψυχαγωγία' (rank 9) over 'Γλώσσα' |

## 6. Filename Cleaning Rules (324 files touched)

| Cleaning rule | Files |
|---|---:|
| `variant_suffix` | 275 |
| `spaced_number` | 18 |
| `trailing_punct` | 10 |
| `trailing_paren` | 9 |
| `slash_underscore` | 7 |
| `leading_article` | 3 |
| `stray_underscore` | 1 |
| `slash_pair` | 1 |

### Examples of cleaned filenames

| Category | Raw stem | Cleaned | Kind | Rules |
|---|---|---|---|---|
| `Baby signs` | `Γεια!` | `Γεια` | `single_greek` | trailing_punct |
| `Baby signs` | `μαμά_2` | `μαμά` | `single_greek` | variant_suffix:_2 |
| `Baby signs` | `πόδι_2` | `πόδι` | `single_greek` | variant_suffix:_2 |
| `tekhnologia-upologiston` | `url (Ενιαίος Εντοπιστής Πόρων)` | `url` | `english_or_latin` | trailing_paren |
| `tekhnologia-upologiston` | `usb (Ενιαίος Σειριακός Δίαυλος)` | `usb` | `english_or_latin` | trailing_paren |
| `tekhnologia-upologiston` | `wi-fi (ασύρματη πιστότητα)` | `wi-fi` | `english_or_latin` | trailing_paren |
| `tekhnologia-upologiston` | `www (Παγκόσμιος Ιστός)` | `www` | `english_or_latin` | trailing_paren |
| `tekhnologia-upologiston` | `zip (συμπιεσμένος φάκελος)` | `zip` | `english_or_latin` | trailing_paren |
| `tekhnologia-upologiston` | `αρχείο Η_Υ` | `αρχείο Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `εκκινώ Η_Υ` | `εκκινώ Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `εξοπλισμός Η_Υ` | `εξοπλισμός Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `ιός Η_Υ` | `ιός Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `προγραμματισμός Η_Υ` | `προγραμματισμός Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `πρόγραμμα _δούρειος ίππος` | `πρόγραμμα δούρειος ίππος` | `multi_word` | stray_underscore |
| `tekhnologia-upologiston` | `πρόγραμμα Η_Υ` | `πρόγραμμα Η/Υ` | `multi_word` | slash_underscore:Η/Υ |
| `tekhnologia-upologiston` | `συσκευή αποθήκευσης_2` | `συσκευή αποθήκευσης` | `multi_word` | variant_suffix:_2 |
| `Αθλητισμός & Αναψυχή` | `άμυνα_2` | `άμυνα` | `single_greek` | variant_suffix:_2 |
| `Αθλητισμός & Αναψυχή` | `αθλητικός_2` | `αθλητικός` | `single_greek` | variant_suffix:_2 |
| `Αθλητισμός & Αναψυχή` | `γήπεδο_2` | `γήπεδο` | `single_greek` | variant_suffix:_2 |
| `Αθλητισμός & Αναψυχή` | `εγκαταλείπω_2` | `εγκαταλείπω` | `single_greek` | variant_suffix:_2 |
| `Γενικά` | `1 000 000 000` | `1000000000` | `number` | spaced_number |
| `Τέχνη & Ψυχαγωγία` | `(η) ηθοποιός` | `ηθοποιός` | `single_greek` | leading_article:(η) |
| `Τρόπος Ζωής` | `ανύπαντρος_ανύπαντρη` | `ανύπαντρος` | `single_greek` | slash_pair:ανύπαντρος/ανύπαντρη |

## 7. English/Latin (42) & Mixed-Script (23) Entries

Pure English/Latin terms (kept tagged as `english_or_latin`; check against `wordpolicy.EN_TERMS` before exposing in the matcher):

`3G` (tekhnologia-upologiston), `ADSL` (tekhnologia-upologiston), `bit` (tekhnologia-upologiston), `byte` (tekhnologia-upologiston), `gigabyte` (tekhnologia-upologiston), `gigahertz` (tekhnologia-upologiston), `google` (tekhnologia-upologiston), `hotmail` (tekhnologia-upologiston), `iPad` (tekhnologia-upologiston), `java` (tekhnologia-upologiston), `kilobyte` (tekhnologia-upologiston), `mac os` (tekhnologia-upologiston), `megabyte` (tekhnologia-upologiston), `Microsoft Windows` (tekhnologia-upologiston), `msn` (tekhnologia-upologiston), `photoshop` (tekhnologia-upologiston), `terabyte` (tekhnologia-upologiston), `twitter` (tekhnologia-upologiston), `unix` (tekhnologia-upologiston), `url` (tekhnologia-upologiston), `usb` (tekhnologia-upologiston), `wi-fi` (tekhnologia-upologiston), `Windows` (tekhnologia-upologiston), `www` (tekhnologia-upologiston), `youtube` (tekhnologia-upologiston), `zip` (tekhnologia-upologiston), `mini` (Τεχνολογία), `Adidas` (Κοινωνικές Σπουδές), `Angela Merkel` (Κοινωνικές Σπουδές), `Apple` (Κοινωνικές Σπουδές), `Donald Trump` (Κοινωνικές Σπουδές), `Efsli` (Κοινωνικές Σπουδές), `KODA` (Κοινωνικές Σπουδές), `Putin` (Κοινωνικές Σπουδές), `Uber` (Κοινωνικές Σπουδές), `UNESCO` (Κοινωνικές Σπουδές), `AIDS` (Υγεία & Ιατρική), `Bayer` (Υγεία & Ιατρική), `HIV` (Υγεία & Ιατρική), `playstation 3` (Αθλητισμός & Αναψυχή), `CD` (Τέχνη & Ψυχαγωγία), `red bull` (Φαγητά & Ποτά)

Mixed Greek + Latin entries (`mixed_script`):

`διεύθυνση IP` (tekhnologia-upologiston), `θύρα USB` (tekhnologia-upologiston), `μνήμη ram` (tekhnologia-upologiston), `μνήμη rom` (tekhnologia-upologiston), `παιχνίδι SIMS` (tekhnologia-upologiston), `pH του εδάφους` (Επιστήμη), `πτυχίο bachelor` (Παιδαγωγικά), `lacto χορτοφάγος` (Κοινωνικές Σπουδές), `Κατάλογος περιοχών παγκόσμιας κληρονομιάς της UNESCO` (Κοινωνικές Σπουδές), `κατάστημα της Apple` (Κοινωνικές Σπουδές), `παιδικό χωριό SOS` (Κοινωνικές Σπουδές), `τρομοκρατία ISIS` (Κοινωνικές Σπουδές), `βιταμίνη C` (Υγεία & Ιατρική), `σύνδρομο Down` (Υγεία & Ιατρική), `κάνω skateboard` (Αθλητισμός & Αναψυχή), `παιχνιδοκονσόλα Wii` (Αθλητισμός & Αναψυχή), `δίσκος bluray` (Τέχνη & Ψυχαγωγία), `φασόλια Pinto` (Φαγητά & Ποτά), `ADIDAS εταιρία αθλητικών ειδών` (Τρόπος Ζωής), `λαιμόκοψη V` (Τρόπος Ζωής), `μέγεθος XL` (Τρόπος Ζωής), `μέγεθος XXL` (Τρόπος Ζωής), `σημείο G` (Τρόπος Ζωής)

## 8. `Προτάσεις` Folder (26 videos — NOT imported as single signs)

| # | Raw filename stem | Cleaned text |
|---:|---|---|
| 1 | `αποχαιρετισμός` | αποχαιρετισμός |
| 2 | `Αποχωρώ από αυτή τη ζωή` | Αποχωρώ από αυτή τη ζωή |
| 3 | `από...εώς` | από...εώς |
| 4 | `Γεια!` | Γεια |
| 5 | `δε θέλω` | δε θέλω |
| 6 | `Δεν επιτρέπονται φωτογραφίες` | Δεν επιτρέπονται φωτογραφίες |
| 7 | `διασκεδάζω` | διασκεδάζω |
| 8 | `ε` | ε |
| 9 | `ε;` | ε |
| 10 | `Εντάξει!` | Εντάξει |
| 11 | `Ζήτω!` | Ζήτω |
| 12 | `Καλό σαββατοκύριακο` | Καλό σαββατοκύριακο |
| 13 | `Καλώς ήρθατε!` | Καλώς ήρθατε |
| 14 | `ουάου` | ουάου |
| 15 | `ουφ!` | ουφ |
| 16 | `πιάστηκε στα πράσα` | πιάστηκε στα πράσα |
| 17 | `πιστεύω στις δυνάμεις μου` | πιστεύω στις δυνάμεις μου |
| 18 | `Σσσς!` | Σσσς |
| 19 | `τα λέμε` | τα λέμε |
| 20 | `Τη γλίτωσε από το κουδούνι` | Τη γλίτωσε από το κουδούνι |
| 21 | `τρελαίνομαι` | τρελαίνομαι |
| 22 | `χάνω επαφή` | χάνω επαφή |
| 23 | `Χρόνια Πολλά` | Χρόνια Πολλά |
| 24 | `χωρίς έλεος` | χωρίς έλεος |
| 25 | `Ω!` | Ω |
| 26 | `ωχ` | ωχ |

## 9. Multi-word Entries Outside `Προτάσεις`

Found **2723** distinct multi-word Greek entries (plus **23** mixed-script phrases). SignBridge's `matcher.SignLibrary` supports multi-word lookup via `self.phrases` (longest-match first), so technical compound terms (e.g. `βάση δεδομένων`, `ηλεκτρονικός υπολογιστής`, `γραμμή εργαλειών`) can be imported as phrase entries after passing the SA1/SA2 accuracy gate, while long descriptive glosses (>3 words) should be held for review.

