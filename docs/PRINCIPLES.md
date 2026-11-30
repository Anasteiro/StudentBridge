# Engineering principles

StudentBridge is built for students who are often an afterthought in software. These seven rules decide what we
ship. Code review rejects any change that breaks one, and tests enforce most of them.

1. **No university credentials, ever.** We never collect, store, log or script a university password or session
   cookie, never scrape behind someone else's access, and never bypass eClass "prevent download". The browser
   connector works only inside the student's own logged-in tab.
2. **Local-first.** No lecture content, video, audio or camera frame leaves the computer. Any network call to
   something other than `127.0.0.1` is listed in [SPEC.md §10](SPEC.md) and has a visible on/off switch.
3. **Measure, then claim.** No README, interface text or report says something is better, faster or correct unless
   a test or a measurement in the repository shows it. Mocks are labelled as mocks. Grammar and prosody rules that a
   Deaf signer has not checked stay marked `[RULE]` / "unreviewed".
4. **Respect data licences.** The sign library is not in git. Dicta-Sign and SignAvatars data are non-commercial
   only; Spread the Sign material is team-internal. Every sign keeps its `source` field. Data, models and keys are
   never committed.
5. **Never hide the original.** ClearNotes always keeps the source text one click away. If a meaning guard fails,
   the original text is shown. Guards are never loosened to make a test pass.
6. **Accessibility is the product.** Every screen works by keyboard alone, with visible focus, labels, correct
   `lang`, AA contrast, and the student's shared profile (theme, font size). Any motion can be turned off.
7. **Needs stay private.** A student's disability and needs stay on their own computer. Lecturer views show only
   aggregated, anonymous counts.
