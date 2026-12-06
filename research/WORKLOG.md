# Work log (research branch)

Environment notes for resuming:
- Python: `C:\Users\aanas\studentbridge\signbridge\server\.venv\Scripts\python.exe` (venv of the private repo; set PYTHONIOENCODING=utf-8)
- avatar-src/node_modules and server/models are junctions to the private repo copies.
- Sign data: copied from the private repo (== data-final release).
- Tests: `cd signbridge && $PY -m pytest -q -p no:cacheprovider server/tests` · `cd signbridge/avatar-src && npm test`

## Log
- Phase A done: research/PLAN.md. Baseline 425 py (4 skipped) + 72 js tests pass.
- T1 (strokes, gap fill, tempo) committed 3514f6a.
- 3981e13 FOUND: 1,131 STS signs never played (lexicon.json not updated by the Nov promotions). Fixed in the research
  copy of the data with `signbridge/tools/register_unlisted.py --apply`. The user's private repo data still has it:
  tell them to run the same command there (dry run first).
- f869280 T3/T4 faces: research/tools/face_extract.py -> signs/faces/ (1,138 STS + 896 Dicta-Sign, gitignored data);
  clipprep merges, avatar-src/face.js layers (lexical mouth, grammar brows), VRoid Fcl_* output verified by render.
  Per-token tempo (1.3 isolated recordings, 1.0 CERTH).
- abf0818 measurements re-run with the full library.
- 838a6e9 T5 condensing (server/salience.py "key"; sbCondense/sbCondensable; catchup.py mirror). Measured trade-off.
- Tools: research/tools/probe.mjs (live avatar state; takes screenshots so rAF runs), render_sign.mjs --size W,H.
- Research server: `cd signbridge/server && $PY app.py` on 127.0.0.1:8000 (restart after server code changes).
- Dicta-Sign videos: C:\signdata\dictasign_videos (887/896 mp4).
- Pre-existing, not touched: lexicon check reports 208 "changed_file" (poses edited after registration) - they play.
- Next: T8 sign verification (flag wrong/weird signs), T6 ASR, T9 ClearNotes readability, T7 realistic avatar notes.
- bddb1a8 T6b: wordcheck.correct_terms (phonetic match of non-words to lecture terms), wired in app.segment.
- T6a left context (speech.py LiveSession.LEFT_CONTEXT, SB_LEFT_CONTEXT) written + unit tests, NOT committed until
  measured: research/tools/live_sim.py replays K03 wavs (C:\Users\aanas\studentbridge\.worktrees\audio) vs offline
  beam-5 reference. Baseline disagreement 24.6 % / 22.5 %; with context clip 1 -> 16.9 %, clip 2 very slow (check latency).
- 070693c T7 Rocketbox->VRM scripts; running downloaded Blender was blocked by auto mode: user must run research/avatar.
- T8: SA1 fidelity sweep over all 2,298 clips: eval_runs/sa1_full (fidelity/ summary when scoring finishes).
- T9: already existed (adapter before/after readability + rare_pct); plan overstated the gap.
- Grammar eval unchanged vs private repo (F1 0.785, tau 0.61); low-tau categories have unreviewed [RULE] references only.
- No Claude/AI attribution in any changed file or commit (checked).
- 8764c39 T6a measured worse overall -> SB_LEFT_CONTEXT default 0 (kept as an opt-in experiment, documented).
- 0b59691 T8 SA1 library-wide: 91.4 % pass; hand shape dominates; research/flagged_signs.csv (197) for human review.
- Pushed branch `research` to the PRIVATE repo github.com/Anasteiro/StudentBridge-research (public repo untouched).
- Open next: side-by-side render of worst STS signs vs source video; WiLoR re-tracking of STS hands; finger easing
  (~4 deg of the STS hand error); run research/avatar (Blender) by hand; Deaf-signer review of flagged signs and of
  the [RULE] grammar references.

## Publishing rule (owner, 6 Dec)
Push every commit of branch `research` to BOTH remotes: `project` (github.com/Anasteiro/StudentBridge, branch
`research` only; never `main`, never touch its README) and `origin` (the private StudentBridge-research). Plans,
notes and measurements go along (research/PLAN.md, research/WORKLOG.md, signbridge/docs/MEASUREMENTS.md).
No AI attribution anywhere. Lecture transcripts and term lists stay out of git (research/.gitignore).

- ce55d0e Fingers: zero-phase smoothing of tracked hand points (sigma 1.2 frames) + faster finger following
  (HAND_EASE 1e-16). SA1 sample: STS 20.6 -> 19.0 deg, CERTH 16.6 -> 14.6, Dicta 6.2 -> 5.1, jitter unchanged.
  Full-library confirmation run: eval_runs/sa1_v2.
- b0a48fc render_sign.mjs uses virtual time; before it skipped most of each sign under the software renderer, so earlier
  visual checks saw fragments.
- T8 recogniser (plan): needs tracking of the 3,041 unpacked GSL isolated clips (C:\signdata\gsl_iso) first; no
  tracked takes exist on this PC. Deferred behind direct visual QA of sentences.
