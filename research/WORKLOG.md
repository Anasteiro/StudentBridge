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
