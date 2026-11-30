# Licences: what StudentBridge ships, downloads and uses

One place to answer "may we show / ship / sell this?".
Details per track: [signbridge/THIRD_PARTY.md](../signbridge/THIRD_PARTY.md), [signbridge/docs/DATA.md](../signbridge/docs/DATA.md),
[SPEC.md §10](SPEC.md). If this file and those disagree, those win; fix this file.

## 1. In git (shipped with the code)
| What | Where | Licence |
|---|---|---|
| Our own code and docs | everywhere | the team's (no public licence chosen yet: see §6) |
| Fonts: Commissioner, Didact Gothic, Fira Sans, Fira Mono, Noto Sans (Greek + Latin subsets, woff2) | `platform/web/fonts/` | SIL OFL 1.1 (licence files beside them) |
| axe-core (accessibility checks in our a11y tool) | `platform/web/vendor/axe-core/` | MPL-2.0 (LICENSE beside it, unmodified) |
| three.js, @pixiv/three-vrm, Kalidokit, MediaPipe Tasks Vision, onnxruntime-web (bundled by esbuild) | `signbridge/web/*.bundle.js`, `signbridge/extension/`, `signbridge/web/vendor/{mediapipe-wasm,ort}/` | MIT; MediaPipe Apache-2.0; onnxruntime-web MIT |
| Signo fingerspelling model + letter shapes | `signbridge/web/vendor/signo/`, `signbridge/avatar-src/signo/` | MIT (LICENSE beside it) |
| Default avatar `default.vrm` (pixiv "VRM1_Constraint_Twist_Sample") | `signbridge/server/signs/avatars/` | VRM Public License 1.0: redistribution, modification and commercial use allowed |
| Greek lemma tables (spacy-lookups-data) | `signbridge/server/data/el_lemma.json.gz` | MIT, credited in THIRD_PARTY.md |
| GSL Dataset sentence ↔ gloss pairs (NTUA/CERTH, Zenodo 3941811) | `signbridge/server/data/gsl_pairs.json` | CC BY 4.0: **credit the authors in the pitch** |
| Greek word list (39k words, accent-folded), built from wordfreq by `signbridge/tools/make_el_words.py` | `signbridge/server/data/el_words.txt.gz` | **CC BY-SA 4.0** (wordfreq data, Robyn Speer); the list itself is CC BY-SA 4.0 |
| Greek manual alphabet poses (24 letters) | `signbridge/server/signs/poses/letter-*.json` | geometry measured by us from photos of a signer supplied by the owner; photos not redistributed (THIRD_PARTY.md, "Greek manual alphabet") |

## 2. Installed by setup on the user's PC (not in git)
| What | Licence | Note |
|---|---|---|
| Python packages (FastAPI, uvicorn, pypdf, python-pptx/docx, Pillow, PyJWT, faster-whisper, av, numpy, …) | MIT / BSD / Apache-2.0 | `requirements*.txt` |
| wordfreq | MIT code, **CC BY-SA 4.0 data** | used at runtime only, data not redistributed by us |
| Optional: docling | MIT | large download, off by default |
| Optional: Piper TTS + voice el_GR-rapunzelina | **GPL-3.0** program (run as a separate process, not linked); voice trained on CC0 data | |
| Optional: lameenc | **LGPL-3.0** | dynamic use only |
| yt-dlp | Unlicense | SignBridge tools only |
| FacePilot `tasks-vision` + face landmark model | Apache-2.0 | `facepilot/vendor/` is gitignored, fetched by setup |
| Whisper large-v3 (via faster-whisper) | MIT (weights) | downloaded on first transcription (SPEC §10) |
| Krikri 8B (ILSP / Athena RC) via Ollama | **Llama 3.1 Community License** | never shipped; the user pulls it |

## 3. Sign data (private zip, never in git: principle 4, docs/PRINCIPLES.md)
| Source | Terms | What it means for us |
|---|---|---|
| SignAvatars / Dicta-Sign (~900 signs) | **non-commercial research only**, access by request | demo + university project only |
| Spread the Sign (European Sign Language Centre) | **no reuse licence published** | **team-internal only**; ask the ESLC before showing anything derived from it outside the team |
| Our own recordings | ours | |
Every sign keeps its `source` field, so a commercial build is one filter away (`tools/data_pack.py info` counts per source).
The zip is published only as a release of the **private** repo (DATA.md rules).

## 4. Lecture content shown in the demo
| Source | Terms | How we respect them |
|---|---|---|
| Uniflix / delos recorded lectures (NKUA) | videos **CC BY-NC-ND**; metadata for personal non-commercial use | played unchanged from the original address, credited, captions stay on the student's PC (SPEC §10) |
| eClass course files | the university's and the lecturers' | read only inside the student's own logged-in tab; never scraped, never re-published (principle 1, docs/PRINCIPLES.md) |

## 5. Audit (all branches, every blob in history)
- Secret patterns (cloud/GitHub/OpenAI/Anthropic/HF/Slack tokens, private keys, password assignments, eClass/Moodle
  session cookies): **0 found**.
- Personal data (student IDs, e-mail addresses): **0**, except the font author's contact address inside the OFL file
  `LICENSE-didact-gothic.txt` (it belongs there).
- Media and data: no video, audio, model weights or bulk sign poses were ever committed. Largest blobs are vendored runtimes
  (onnxruntime 29.5 MB, MediaPipe 14.7 MB wasm) and the 10.8 MB default avatar, all redistributable (§1).
- `.gitignore` covers `.worktrees/`, `.venv`, `node_modules`, `facepilot/models`, `facepilot/vendor`, `.env`, `*.key`, `*.pem`.
Method: every object of `git rev-list --objects --all` scanned with regexes (script kept out of the repo). Re-run before the freeze tag.

## 6. Open questions for the owner
- Choose a licence for our own code before anything is published (e.g. MIT for code; the sign data can never follow it).
- Spread the Sign: if any STS-derived sign is visible on stage, ask the ESLC first or keep those signs out of the demo build.
- Credit slide in the pitch: GSL Dataset authors (CC BY 4.0), Uniflix lecture + lecturer, Krikri (ILSP), Whisper.
