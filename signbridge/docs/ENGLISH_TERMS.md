# English Terms, Acronyms, Numbers & Proper Names Audit (Task 12)

- **Scope:** 20 real Greek university CS/Math lecture sentences containing English terms (`array`, `pointer`, `git`, `machine learning`, `bug`, `server`, etc.), acronyms (`TCP/IP`, `HTTP`, `RAM`, `GB`, `CPU`, `SQL`, `API`, `JSON`, `REST`, `AI`, `UNIX`, `PDF`), tech symbols (`C++`, `C#`, `Node.js`, `e-mail`, `O(n log n)`), numbers/decimals/percentages/times (`16`, `8`, `0`, `10`, `5`, `87.5%`, `3,14`, `10:30`), course/room codes (`K04`, `Α2`), and proper names (`Dijkstra`, `Παπαδόπουλος`, `GitHub`, `eClass`).
- **Note:** This audit checks whether tokens are preserved honestly (sign / fingerspell / caption) with **zero silent drops**. It does **not** claim ΕΝΓ linguistic correctness for any sign or rule (marked `[RULE]` where unreviewed by a Deaf signer).

## Silent Drops Found & Fixed

Running the 20 sentences against the pre-fix planner exposed 4 silent-drop / mangling bugs, all fixed in `server/prosody.py`, `server/wordpolicy.py`, `server/matcher.py`, and `web/signplayer.js` with regression tests in `server/tests/test_wordpolicy.py`:

1. **`C++` and `C#` silently dropped `++` and `#`:** `re.findall(r"\w+", text)` stripped non-word characters, turning `C++` and `C#` into `C` (a different language). Fixed via `wordpolicy.tokenize()` so `C++`, `C#`, `Node.js`, `TCP/IP`, and `e-mail` stay intact.
2. **Hyphenated `e-mail` leaked a bogus `"e"` caption:** `wordpolicy.EN_TERMS` already mapped `"e-mail": "μέιλ"`, but `\w+` split it into `e` + `mail`. With `wordpolicy.tokenize()`, `e-mail` stays intact and maps cleanly to `μέιλ`.
3. **Decimals (`3,14`, `87.5%`), percentages (`%`), and times (`10:30`) lost punctuation or split across clauses:** `prosody.PHRASE_SPLIT` split on `.`, `,`, `:` even between digits, and `\w+` dropped `%` — turning `87.5%` into `80 7 5` and `3,14` into two clauses (`3` / `14`). Fixed so `PHRASE_SPLIT` preserves intra-number/identifier punctuation and `matcher.py` emits formatted numbers as intact `caption` (`reason="number"`). Plain integers (`0`, `5`, `8`, `10`, `16`) still use number signs.
4. **Greek alphanumeric room codes (`Α2`) sent unrecorded digits to fingerspelling:** `Α2` fell through to `_spell("α2")`, asking the avatar for a non-existent `letter-2` pose. Fixed via `wordpolicy.is_code()` → intact `caption` (`reason="code"`).

## 20-Sentence Planner Audit (post-fix)

Legend:
- **SIGN** = approved/unreviewed sign with recorded pose (`pose` present, not quarantined).
- **UNREC-SPELL** = gloss in library/plan with no playable pose (or `needs_correction`), so the player fingerspells the Greek word (or captions when catching up).
- **SPELL** = Greek word not in library → fingerspelled with the 24 Greek letter handshapes.
- **CAPTION(reason)** = shown as a short text card (`english`, `acronym`, `number`, `code`) — never asks the avatar for Latin/digit handshapes it doesn't have.

| # | Input sentence | Target terms & planner output | Right or wrong? | Notes |
|---:|---|---|---|---|
| 1 | Το array αποθηκεύει στοιχεία στη μνήμη. | `array` → **SIGN** `ΠΙΝΑΚΑΣ` (`via=english`, `heard=array`); `στοιχεία` → **SIGN** `ΣΤΟΙΧΕΙΑ`; `αποθηκεύει`, `μνήμη` → **SPELL** | **Right** | Known English term mapped to Greek sign (`[RULE]` unreviewed); no drops. |
| 2 | Ο pointer δείχνει στη διεύθυνση της μεταβλητής. | `pointer` → **CAPTION**(`english`); `δείχνει` → **SIGN** `ΔΕΙΧΝΩ`; `διεύθυνση` → **SIGN** `ΔΙΕΥΘΥΝΣΗ`; `μεταβλητής` → **SIGN** `ΜΕΤΑΒΛΗΤΗ` | **Right** | Unknown English term captioned cleanly instead of freezing on Latin letters. |
| 3 | Χρησιμοποιούμε git commit και git push στο εργαστήριο. | `git`, `commit`, `git`, `push` → **CAPTION**(`english`); `χρησιμοποιούμε` → **SIGN**; `εργαστήριο` → **SIGN** | **Right** | All four English CLI terms preserved as captions; no drops. |
| 4 | Η πολυπλοκότητα του αλγορίθμου είναι O(n log n). | `O`, `n`, `log`, `n` → **CAPTION**(`english`); `αλγορίθμου` → **UNREC-SPELL** `ΑΛΓΟΡΙΘΜΟΣ`; `πολυπλοκότητα` → **SPELL** | **Partly right** | All letters kept (zero drops), though parentheses of `O(n log n)` are stripped as punctuation. `lec_algorithm` pose is `needs_correction` in `lexicon.json`. |
| 5 | Θα γράψουμε κώδικα σε C++ και Python. | `C++` → **CAPTION**(`english`); `Python` → **CAPTION**(`english`); `γράψουμε` → **SIGN** `ΓΡΑΦΩ`; `κώδικα` → **SIGN** `ΠΡΟΓΡΑΜΜΑ` | **Right** *(fixed)* | Before fix: `++` silently dropped (`C`). Now `C++` stays intact. |
| 6 | Το TCP/IP και το HTTP δουλεύουν πάνω από το δίκτυο. | `TCP/IP` → **CAPTION**(`acronym`); `HTTP` → **CAPTION**(`acronym`); `δουλεύουν` → **SIGN** `ΔΟΥΛΕΥΩ`; `δίκτυο` → **SPELL** | **Right** *(fixed)* | `TCP/IP` preserved as one acronym caption instead of dropping `/`. |
| 7 | Η RAM είναι 16 GB και η CPU έχει 8 πυρήνες. | `RAM`, `GB`, `CPU` → **CAPTION**(`acronym`); `16` → **SIGN** `16`; `8` → **SIGN** `ΟΚΤΩ`; `έχει` → **SIGN** `ΕΧΩ`; `πυρήνες` → **SPELL** | **Right** | Acronyms captioned, integer numbers signed cleanly. |
| 8 | Ο αλγόριθμος του Dijkstra βρίσκει τη συντομότερη διαδρομή. | `Dijkstra` → **CAPTION**(`english`); `του` → **SIGN** `ΔΙΚΟ_ΤΟΥ`; `βρίσκει` → **SIGN** `ΒΡΙΣΚΩ`; `αλγόριθμος` → **UNREC-SPELL**; rest **SPELL** | **Partly wrong** | `Dijkstra` captioned cleanly (right), **but** genitive article `του` before a proper name triggered the possessive clitic rule (`ΔΙΚΟ_ΤΟΥ` = "his") — pre-existing `matcher.py` B5 quirk, logged for follow-up. |
| 9 | Ο καθηγητής Παπαδόπουλος εξήγησε τη θεωρία γράφων. | `Παπαδόπουλος` → **SPELL** `ΠΑΠΑΔΟΠΟΥΛΟΣ`; `καθηγητής` → **SIGN**; `εξήγησε` → **SIGN**; `θεωρία` → **UNREC-SPELL**; `γράφων` → **UNREC-SPELL** `ΓΡΑΦΗΜΑ` | **Partly wrong** | Greek proper name `Παπαδόπουλος` fingerspelled (right). `γράφων` → `ΓΡΑΦΗΜΑ` (chart) is the known S2 word-sense ambiguity (README §7), not a drop. |
| 10 | Το μάθημα K04 γίνεται στην αίθουσα Α2 στις 10:30. | `K04` → **CAPTION**(`english`); `Α2` → **CAPTION**(`code`); `10:30` → **CAPTION**(`number`); `μάθημα`, `αίθουσα` → **SIGN**; `γίνεται` → **UNREC-SPELL** | **Right** *(fixed)* | Before fix: `Α2` sent digit `2` with no pose to fingerspelling, and `10:30` split across clauses on `:`. Both now stay intact as captions. |
| 11 | Το ποσοστό επιτυχίας είναι 87.5% ή 3,14. | `87.5%` → **CAPTION**(`number`); `3,14` → **CAPTION**(`number`); `ή` → **SIGN** `Η`; `επιτυχίας` → **SIGN**; `ποσοστό` → **SPELL** | **Right** *(fixed)* | Before fix: `%` silently dropped, `87.5` became `80 7 5`, and `3,14` split into two clauses. Now exact values stay visible. |
| 12 | Στείλτε το e-mail με το PDF μέχρι το deadline. | `e-mail` → **SPELL** `ΜΕΙΛ` (`via=english`); `PDF` → **CAPTION**(`acronym`); `deadline` → **SPELL** `ΠΡΟΘΕΣΜΙΑ` (`via=english`); `μέχρι` → **SIGN** | **Right** *(fixed)* | Before fix: `e-mail` emitted stray `e` caption. Note: `deadline`→`προθεσμία` spells 9 letters when relaxed (captioned under catch-up). |
| 13 | Στην SQL γράφουμε SELECT και JOIN σε πίνακες. | `SQL` → **CAPTION**(`acronym`); `SELECT` → **CAPTION**(`english`); `JOIN` → **CAPTION**(`acronym`); `γράφουμε`, `πίνακες` → **SIGN** | **Right** | All SQL keywords/acronyms preserved as captions (6-letter `SELECT` gets `english` reason since `is_acronym` caps at 5 chars; still displays identically as a text card). |
| 14 | Το API επιστρέφει JSON μέσω REST. | `API`, `JSON`, `REST` → **CAPTION**(`acronym`); `επιστρέφει`, `μέσω` → **SPELL** | **Right** | All 3 acronyms preserved as acronym captions. |
| 15 | Κάνουμε machine learning και AI με μεγάλα datasets. | `machine learning` → **SPELL** `ΜΗΧΑΝΙΚΗ`, `ΜΑΘΗΣΗ` (`via=english`); `AI` → **CAPTION**(`acronym`); `datasets` → **UNREC-SPELL** `ΔΕΔΟΜΕΝΑ` (`via=english`); `κάνουμε`, `μεγάλα` → **SIGN** | **Right** | Multi-word English phrase and plural `datasets` handled cleanly without drops. |
| 16 | Το bug στο recursive function προκάλεσε stack overflow. | `bug` → **UNREC-SPELL** `ΛΑΘΟΣ`; `recursive` → **CAPTION**(`english`); `function` → **UNREC-SPELL** `ΣΥΝΑΡΤΗΣΗ`; `stack`, `overflow` → **CAPTION**(`english`); `προκάλεσε` → **SPELL** | **Right** | Known English terms mapped to Greek glosses; unknown English terms captioned cleanly. |
| 17 | Δες το παράδειγμα στο GitHub και στο eClass. | `GitHub` → **CAPTION**(`english`); `eClass` → **CAPTION**(`english`); `παράδειγμα` → **UNREC-SPELL**; `δες` → **SPELL** | **Right** | Mixed-case product names preserved verbatim as captions. |
| 18 | Ο κώδικας σε C# ή Node.js τρέχει στον server. | `C#` → **CAPTION**(`english`); `Node.js` → **CAPTION**(`english`); `server` → **SPELL** `ΔΙΑΚΟΜΙΣΤΗΣ` (`via=english`); `κώδικας`, `ή`, `τρέχει` → **SIGN** | **Right** *(fixed)* | Before fix: `#` silently dropped (`C`) and `Node.js` split into `Node` + `js`. |
| 19 | Η βαθμολογία είναι από 0 έως 10, και η βάση είναι 5. | `0` → **SIGN** `ΜΗΔΕΝ`; `10` → **SIGN** `ΔΕΚΑ`; `5` → **SIGN** `ΠΕΝΤΕ`; `βάση` → **SIGN** `ΒΑΣΗ`; `βαθμολογία`, `έως` → **SPELL** | **Right** | All integer numbers signed cleanly. |
| 20 | Στο UNIX η εντολή chmod αλλάζει τα δικαιώματα στο Linux. | `UNIX` → **CAPTION**(`acronym`); `chmod` → **CAPTION**(`english`); `Linux` → **CAPTION**(`english`); `εντολή`, `αλλάζει`, `δικαιώματα` → **SIGN** | **Right** | Acronym, CLI command, and OS name all preserved as captions. |

## Summary

- **Silent drops after fix:** **0 / 20** sentences (down from 4 silent-drop / mangling cases in sentences 5, 10, 11, 12, 18).
- **Right:** 17 / 20 sentences cleanly handled; **Partly right / known non-drop quirks:** 3 / 20 (sentence 4: parentheses around `O(n log n)`; sentence 8: genitive article `του` before a proper name triggering possessive `ΔΙΚΟ_ΤΟΥ`; sentence 9: `γράφων` → `ΓΡΑΦΗΜΑ` word-sense ambiguity, card S2).
