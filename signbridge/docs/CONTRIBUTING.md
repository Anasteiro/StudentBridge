# Working on SignBridge together

New to Git? Good. This page assumes nothing. If you've used Git before, skip to [The rules for code](#the-rules-for-code).

## Git in one paragraph

Git keeps the full history of every file. GitHub is where our shared copy lives. Everyone works on a **branch**, a private line of changes, so nobody breaks the version that works. When your change is ready, you open a **pull request** (PR). Someone else looks at it, the tests run, and it gets **merged** into `main`. `main` must always run.

## The easy way: GitHub Desktop

1. Install [GitHub Desktop](https://desktop.github.com) and sign in with the GitHub account that was invited to this repo.
2. **File → Clone repository** → `Anasteiro/StudentBridge` → choose a folder → **Clone**.
3. Before you start working: **Fetch origin**, then **Pull**. You now have everyone's latest work.
4. **Current branch → New branch**. Name it after what you're doing, e.g. `headshake-scope` or `extension-plan-notes`.
5. Change files in any editor ([VS Code](https://code.visualstudio.com) is a good free one).
6. GitHub Desktop lists what you changed. Write a short summary of **what and why** (e.g. *"Headshake stops at the negated verb (was: end of phrase)"*), then **Commit**.
7. **Publish branch**, then **Create Pull Request**. Describe what you changed, how you tested it, and before/after numbers if you measured something.
8. Ask in the chat for a review. After it's merged: switch back to `main` and **Pull**.

Command-line equivalent: `git pull`, `git switch -c my-branch`, `git add -A`, `git commit -m "…"`, `git push -u origin my-branch`.

## Before every pull request

1. **Run the tests** (from the project folder):
   ```
   server\.venv\Scripts\python.exe -m pytest -q server\tests
   git checkout server/signs/meta/smplx_import.json
   ```
   If you changed `avatar-src/`: `cd avatar-src && npm test`, then rebuild the bundle ([SETUP](SETUP.md#the-3d-character-code)).
2. **Try it by hand** on <http://localhost:8000> with two or three sentences from `tools/eval/phase5/demo_sentences.txt`.
3. **Check what you're committing.** GitHub Desktop shows every file. Never commit: `settings.txt`, any `.zip`, anything in `server/signs/` except code-shipped files, keys or certificates. `.gitignore` blocks most of these; don't override it.

## The rules for code

These rules are what make our results believable. A judge, or a Deaf user, can trust what's on screen because of them.

1. **No invented grammar.** A rule that changes the signing needs a published source or a measured pattern, recorded in `gslplan.EVIDENCE` / `prosody.EVIDENCE`. Without one, the output must be marked as a guess (lower `conf`, `status: "inferred"`).
2. **No fake signs.** Never map a word to an unrelated sign "because it's close". Missing → fingerspell or a labelled card. An inferred sign (pronoun, possessive) is inserted only if it has a recording.
3. **Nothing unchecked plays.** New or imported recordings enter as `pending`. Don't add a shortcut that plays pending versions.
4. **One failure never stops the show.** A bad sign, a bad sentence or a slow language model must degrade to text / spelling / a card, and the session must go on. Write a test that forces the failure.
5. **Test first for bugs.** Reproduce the bug in a test (it fails), fix it (it passes), keep the test.
6. **Never overwrite someone's data.** Anything that writes to `server/signs/` makes a backup first (see `tools/backup_signs.py`, `tools/data_pack.py`).

## Measuring

If your change affects which signs come out or their order, measure it:

```
server\.venv\Scripts\python.exe tools\eval\phase5\gloss_eval.py --split dev --out before.json
(make your change)
server\.venv\Scripts\python.exe tools\eval\phase5\gloss_eval.py --split dev --out after.json
server\.venv\Scripts\python.exe tools\eval\phase5\demo_run.py > demo_after.txt
```

Put both summaries in the PR. Then:

- **Tune on `dev`, never on `test`.** The `test` split is measured **once**, when the team agrees, and that number is the one we report. If you look at test results and then change the code, the test number no longer means anything.
- **Report regressions.** If 3 sentences got better and 1 got worse, say so and show the worse one. An average can hide a broken case.
- **Don't oversell.** These scores compare us with one human translation. They don't prove the signing is understandable. Only a Deaf signer can tell us that.

## Good first tasks

From the current backlog, roughly easiest first. Say in the chat which one you're taking, so two people don't do the same thing.

| Task | Where | Skills |
|---|---|---|
| Run the 30 demo sentences and write down what looks wrong, with screenshots | demo page | none |
| Measure live latency on your PC with a real lecture recording (eval.bat → **T**) | `tools/eval/phase6/` | none |
| Contact a Deaf ΕΝΓ signer (ΟΜΚΕ, local Deaf associations, ΕΚΠΑ Μονάδα Προσβασιμότητας) | – | people |
| Show the plan notes (rules, spelled words, guesses) in the extension panel | `extension/panel.js`, copy from `web/app.js` `showPlan` | JavaScript |
| Headshake ends at the negated verb, not the end of the phrase | `server/prosody.py` `annotate` + test | Python |
| Add the phrase *πώς σε λένε* as one entry | `server/signs/meta/lecture_plan.json`, matcher phrases | Python / data |
| Review pending signs, most frequent words first (`trial.bat` → 5, then `/review`) | review page | patience |
| Pick the right sign for ambiguous words from context (γράφος vs γράφημα) | `server/glossify.py`, measure with `gloss_eval.py` | ML |
| Mark tense (past/future) when there's no time word | `server/gslplan.py` | linguistics + Python |

## Where things are written down

- `docs/` holds the guides, kept up to date with the code. If you change how something works, update its section in `HOW_IT_WORKS.md` in the same PR.
- `docs/ROADMAP_el.md` is the original task list (in Greek).
- **Issues** (GitHub tab) are for bugs and ideas: what you did, what you expected, what happened.
