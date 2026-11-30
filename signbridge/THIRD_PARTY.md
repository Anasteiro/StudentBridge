# Open-source parts used in SignBridge

| Project | What we use it for | Licence |
|---|---|---|
| [three.js](https://github.com/mrdoob/three.js) | 3D rendering in the browser | MIT |
| [@pixiv/three-vrm](https://github.com/pixiv/three-vrm) | Loading and posing VRM characters | MIT |
| [Kalidokit](https://github.com/yeemachine/kalidokit) | Turning body/hand/face tracking into character bone rotations | MIT |
| [Signo](https://github.com/seograth/signo) | Greek fingerspelling model + the 24 letter handshapes used to generate the character's fingerspelling | MIT (© 2026 Signo Contributors) |
| [MediaPipe Tasks Vision](https://github.com/google-ai-edge/mediapipe) | Body, hand and face tracking in the recorder | Apache-2.0 |
| [faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Greek speech to text | MIT |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Downloading YouTube audio | Unlicense |
| [FastAPI](https://github.com/fastapi/fastapi) | Local server | MIT |

Default character: `server/signs/avatars/default.vrm` is pixiv's "VRM1_Constraint_Twist_Sample"
(© 2022 pixiv Inc.). Its VRM licence allows redistribution, modification and commercial use;
no credit is required (see https://vrm.dev/licenses/1.0/).

The bundles `web/avatar.bundle.js`, `web/recorder.bundle.js` and `extension/avatar.bundle.js`
are built from `avatar-src/` with `npm install` then:
`npx esbuild avatar.js --bundle --format=iife --minify --outfile=../web/avatar.bundle.js`
(and the same for `recorder.js`).

Signo files: `web/vendor/signo/gsl_model.json` (model weights), `avatar-src/signo/` (weights, letter
templates, extracted letter shapes and Signo's LICENSE). `avatar-src/gsl.js` is a JavaScript port of
Signo's classifier. (`server/signs/poses/letter-*.json` no longer comes from Signo - see the Greek
manual alphabet below.)

## Greek lemmatisation (spacy-lookups-data, MIT)

`server/data/el_lemma.json.gz` is spaCy's Greek lemmatiser data - `el_lemma_index.json`,
`el_lemma_exc.json` and `el_lemma_rules.json` from
[spacy-lookups-data](https://github.com/explosion/spacy-lookups-data) (Explosion AI, MIT licence) -
repacked as one gzipped file. The data is used unchanged; only the packaging differs.

`server/lemma.py` is our own code. It reads those tables directly, so the project needs no spaCy,
no numpy and no model download: the server stays a plain Python install on a laptop. The MIT
licence permits redistribution with attribution, which this section is.

## Sentence <-> gloss pairs (GSL Dataset, CC BY 4.0)
`server/data/gsl_pairs.json` is built by `tools/gsl_pairs.py` from `annotations.csv` of the GSL Dataset:
D. Kosmopoulos, N. Adaloglou, T. Chatzis, I. Papastratis, K. Dimitropoulos, P. Daras et al.,
"A Comprehensive Study on Deep Learning-based Methods for Sign Language Recognition"
(IEEE Trans. Multimedia, 2021); Zenodo record 3941811, licence CC BY 4.0. De-duplicated to 409 pairs,
used only to evaluate and as few-shot examples. Mirror used: github.com/iliasprc/slrzoo.

## Dicta-Sign GSL lexicon videos (Universität Hamburg) - not shipped
`tools/record_plan.py` downloads, on the user's machine, the Dicta-Sign concept videos
(sign-lang.uni-hamburg.de/dicta-sign/portal) for the lecture signs it lists, to be converted into motion
by the recorder. Used for an educational, non-commercial project; the videos themselves are not shipped.
Signs performed by hand are copied from the Online GSL Dictionary of the Institute of Educational Policy
(prosvasimo.iep.edu.gr).

## Spread the Sign (European Sign Language Centre) - not shipped
Greek sign videos downloaded by the user from spreadthesign.com and turned into motion on their own
machine. The site's footer carries "©2018 European Sign Language Center" and the project was produced
with support of the European Commission; the site publishes no licence for reuse. Nothing from it is
shipped with SignBridge and no video is redistributed - only motion data generated on the user's PC for
an educational demo at NKUA. Ask the European Sign Language Centre before publishing anything derived
from it, exactly as was done for the NTUA/CERTH datasets.

## Krikri (ILSP / Athena Research Center), run by Ollama - not shipped
`ilsp/Llama-Krikri-8B-Instruct`, built on Llama 3.1 (Llama 3.1 Community License). Downloaded on the
user's machine by `server/llm.command` / `llm.bat`; the project ships no model weights.

## Techniques we learned from (no code copied)

`avatar-src/motion.js` and `server/prosody.py` implement sentence-level signing: continuous
transitions between signs (co-articulation), phrase timing, and non-manual markers. No source
code from the works below is included; these are the ideas we read and implemented ourselves.

| Idea | Where it comes from |
|---|---|
| Inertialization: handle a transition as a post-process that carries the previous motion's momentum, instead of cross-fading two poses | David Bollo, *Inertialization: High-Performance Animation Transitions in 'Gears of War'*, GDC 2018 |
| "Dead blending": extrapolate the source motion forward and fade that into the destination, so only the current pose and its velocity are needed | Daniel Holden, *Dead Blending*, 2023 — https://theorangeduck.com/page/dead-blending |
| A transition's duration should depend on how far the hands have to travel between two signs | *A Simple Baseline for Spoken Language to Sign Language Translation* (ECCV 2024) — its learned "sign connector"; we approximate it geometrically |
| Co-articulation is part of the language, not a cosmetic detail; it covers duration, boundary and transition | Saunders et al., *Signing at Scale*, CVPR 2022 |
| A sign stream should carry timing and parallel non-manual channels, not just a list of glosses | *MMS Player* (DFKI, GPL-3.0) and its MultiModal Signstream format — concept only, no code used |

The non-manual rules in `server/prosody.py` (raised brows on a polar question, furrowed brows and
a forward head on a content question, a headshake spreading from the negation word, a topic marker
before a comma) follow patterns documented for several sign languages. **They have not yet been
checked by a Deaf Greek Sign Language signer.** Every rule is tagged `[RULE]` in that file so a
reviewer can correct them in one pass.

## Datasets

| Dataset | What we use | Terms |
|---|---|---|
| [GSL dataset](https://vcl.iti.gr/dataset/gsl/) (ITI/CERTH, Adaloglou et al. 2020) | Greek Sign Language video, isolated signs, used to build the first ~300 signs | CC BY 4.0 (Zenodo 3941811) |
| [SignAvatars](https://signavatars.github.io) (Imperial College London & Tencent AI Lab, ECCV 2024) | The HamNoSys subset: 889 Greek signs as SMPL-X joint angles, plus the Greek glosses and HamNoSys transcriptions in `datasets/hamnosys2motion/data.json` | Access by request, **non-commercial research only** |
| [Dicta-Sign](https://www.sign-lang.uni-hamburg.de/dicta-sign/portal/) | The original Greek Sign Language recordings and HamNoSys behind the SignAvatars HamNoSys subset | Dicta-Sign portal terms |

`server/signs/meta/dictasign_gsl.json` is extracted from the SignAvatars `data.json`: for each of the
889 Greek signs it keeps the gloss, the HamNoSys transcription and the portal video link.
`server/smplx_import.py` turns the SMPL-X motion into signs our character can perform; the column
layout it relies on was read off the data and then checked against the authors' own `vis.py`.

Signs imported this way carry `"source": "dictasign:gsl_<n>"` and `"dataset"` in their pose file, so
their origin travels with them. **They must not be used commercially** without permission from the
dataset owners.

### Hand mean pose (MANO)
`server/smplx_import.py` adds MANO's average relaxed hand pose back to imported SMPL-X finger
rotations (SignAvatars stores them relative to it, `flat_hand_mean=False`). The 45 numbers are the
published MANO right-hand mean (Romero, Tzionas & Black, "Embodied Hands", SIGGRAPH Asia 2017), as
also listed in SMPLer-X / SMPLest-X. MANO itself is licensed for non-commercial research use.

### Playback plausibility (no third-party code)
Finger joint ranges and the body/palm interpenetration clean-up in `avatar-src/motion.js` and
`avatar-src/avatar.js` follow the ideas of angle-limit and interpenetration terms in SMPLify-X
(Pavlakos et al. 2019), SignAvatars (Yu et al. 2024) and DexAvatar (2025); written from scratch.

### RTMW-x (OpenMMLab, Apache-2.0)
Whole-body pose model (133 keypoints), "RTMW: Real-Time Multi-Person 2D and 3D Whole-body Pose
Estimation" (Jiang et al., 2024). Downloaded by `server/models.py` from download.openmmlab.com
(Hugging Face mirror Tau-J/RTMPose as fallback) and run in the browser by `avatar-src/rtmw.js`.
Pre/post-processing (`avatar-src/rtmw_core.js`) follows rtmlib (Tau-J, Apache-2.0); written anew.

### RTMW3D-x (OpenMMLab RTMPose3D, Apache-2.0) - research only, not in the app
The same family with a depth output per point. Downloaded only on request (`python server/models.py rtmw3d`,
eval.bat option R) from the ONNX conversion on Hugging Face (Soykaf/RTMW3D-x, Apache-2.0, converted from the
OpenMMLab checkpoint `rtmw3d-x_8xb64_cocktail14-384x288-b0a0eab7_20240626`). The depth decoding (`decodeZ`) follows
rtmlib-ts (GOH23, read, not copied). Training data (cocktail14) includes non-commercial datasets: check before
any commercial use.

### Handshape priors (`server/handprior.py`)
The idea (hold the handshape within a sign; same shape in symmetric two-handed signs) is from SGNify (Forte et al.,
CVPR 2023). No SGNify code is used (its licence is research-only); written anew.

### WiLoR 3D hands (optional, installed by `server/wilor_setup.bat`)
- **WiLoR** — Potamias, Zhang, Deng, Zafeiriou, "WiLoR: End-to-end 3D Hand Localization and Reconstruction
  in-the-wild", CVPR 2025. Model weights: **CC-BY-NC-ND 4.0 (non-commercial)**.
- **WiLoR-mini** (warmshao) — inference packaging, pinned commit ebec42f. Unpacked into a separate
  environment (`.venv-wilor`); not shipped with SignBridge.
- **MANO** hand model (Max Planck Institute) — research licence, non-commercial. Register at
  https://mano.is.tue.mpg.de to accept the terms.
- **chumpy** (Matthew Loper, MIT), pinned commit 580566e.
SignBridge's own code around it (`wilor_core.py`, `wilor_service.py`, `wilor.py`, `wilor_setup.py`,
`avatar-src/wilor.js`) is written from scratch.

### Greek manual alphabet
The 24 fingerspelling shapes in `tools/letter_poses.json` are measured from photographs of a signer
making the Greek manual alphabet, supplied by the user - one still per letter. The photographs are not
redistributed here; what is kept is the geometry read out of them (21 hand points and the arm's
placement per letter). `tools/letters_from_photos.py` is the reconstruction and documents how it works;
re-running it needs the photographs and MediaPipe, neither of which the app itself needs.

The landmarks were read with Google's MediaPipe hand and pose landmarker models (Apache-2.0), run
locally at build time only. Neither model is shipped with SignBridge.

An earlier version of this alphabet was hand-authored from the chart "Ελληνικό Δακτυλικό Αλφάβητο" of
the Εθνικό Ίδρυμα Κωφών – Σχολή Ελληνικής Νοηματικής Γλώσσας and got eight letters wrong; it has been
replaced. All 24 letters, Ξ included, now have a photograph of their own. The whole alphabet still wants a check by a fluent GSL signer.

## Evaluation tools (Phase 2, `tools/eval/`)
No new code or model was copied in. The evaluation page reuses the project's existing libraries (MediaPipe Tasks,
three.js, three-vrm, Kalidokit, onnxruntime-web). The separate evaluation environment installs from PyPI: FastAPI,
Uvicorn, NumPy, OpenCV (Apache-2.0), MediaPipe (Apache-2.0), PyAV, requests. `--browser headless` additionally needs
Playwright (Apache-2.0), developer use only. Methods described in the Phase 2 report (SignAvatars, DexAvatar, SGNify,
HaMeR, WiLoR, RTMW, pose-evaluation metrics) were read, not copied. Example pictures in the report are frames of the
ITI/CERTH GSL dataset (CC BY 4.0, Adaloglou et al.).

## Greek word list (wordfreq, CC BY-SA 4.0)
`server/data/el_words.txt.gz` lists every Greek word in [wordfreq](https://github.com/rspeer/wordfreq) (Robyn Speer;
data CC BY-SA 4.0), accent-folded, one per line; built by `tools/make_el_words.py`. It is used only to tell real words
from speech-recognition errors (`server/wordcheck.py`), so the avatar never fingerspells a recognition error. This
derived list is distributed under CC BY-SA 4.0.
