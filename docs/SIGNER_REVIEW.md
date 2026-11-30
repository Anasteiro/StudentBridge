# Deaf signer review: 45–60 minutes (review R2-1 / Wave SA6)

The most important credibility step for SignBridge: until a Deaf signer has rated the signs, every sign stays
"automatic, unreviewed" on screen (principle 3, docs/PRINCIPLES.md). This page makes the session easy to run.

## Who and how
- One native or fluent ΕΝΓ signer (ideally Deaf). Offer to pay or thank them properly; their time is expert time.
- In person, with a Greek Sign Language interpreter if the team doesn't sign (ask the signer what they prefer).
- Consent, read or shown in writing: «Αξιολογείς τα νοήματα ενός αυτόματου χαρακτήρα. Δεν βιντεοσκοπούμε εσένα.
  Κρατάμε μόνο τις βαθμολογίες ανά νόημα. Μπορούμε να αναφέρουμε ότι ένας Κωφός νοηματιστής αξιολόγησε τα νοήματα,
  με ή χωρίς το όνομά σου, όπως προτιμάς.»

## Setup (5 min)
1. `start.bat` running; open **http://127.0.0.1:8000/review** (keyboard-only tool: each sign beside its source video).
2. Load the list of the 100 most frequent lecture signs (lane S prepares it: `signbridge/server/signs/meta/runs/`
   `review_top100_*.json`, from the lecture vocabulary and the K03 demo lesson).

## Rating (35–45 min, about 25 s per sign)
For each sign the signer gives one rating:
| Rating | Meaning | What we do |
|---|---|---|
| ✓ σωστό | right sign, understandable | keep, mark "reviewed" |
| ~ κατανοητό αλλά λάθος σχήμα/κίνηση | understandable but the handshape/movement/place is off | keep, add to the SA3 fix list |
| ✗ λάθος νόημα ή ακατανόητο | wrong or unreadable | quarantine at once (never shown) |
| ? άλλο νόημα σε αυτό το πλαίσιο | a different sign is used for this meaning in lectures | note the right gloss |
Ask at the end: «Τι σε ενόχλησε περισσότερο στον τρόπο που κινείται ο χαρακτήρας;» (write the answer word for word).

## Afterwards
- Export (`E` in the tool) → CSV into `signbridge/server/signs/meta/runs/` (data, never in git), summary counts into
  `signbridge/docs/MEASUREMENTS.md`: "N signs rated by a Deaf signer: a ✓, b ~, c ✗, d ?".
- ✗ signs are quarantined the same day; `[RULE]` grammar stays unreviewed unless they rated sentences too.
- What we may then say: "a Deaf signer rated our 100 most frequent lecture signs: a % correct …". Nothing more.

## If there is time: record the demo lecture's missing signs (10 min)
These lecture words have **no sign in any dataset we have** (checked: not in Spread the Sign, not in the Dicta-Sign
gloss list; «βάση» has only one 320×240 Spread the Sign video, which fails the accuracy gate). In the demo lecture the
avatar fingerspells them, «βάση» alone 107 times in 6 runs:
**βάση · χώρος · γραμμή · διάνυσμα · ελάχιστος · ανεξάρτητος** (then: πίνακας, διάσταση, υπόχωρος).
Record each 3 times with the SignBridge recorder (`http://127.0.0.1:8000/recorder`, good front light, plain
background, signer framed from the waist up). Ask how ΕΝΓ signers express them in a lecture (some are fingerspelled
or use a classifier by convention: then that is the right answer, write it down). Source field: "own recording".
