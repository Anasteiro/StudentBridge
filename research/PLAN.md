# StudentBridge research plan (Phase A → Phase B)

Base: the public StudentBridge repo at `81ae928` (newest code: post-EKPATHON frontend redesign), copied into this
private research repo (`research` branch) with the final sign data (`data-final`, 2,243 signs; byte-identical to
`SignBridge_data_2026-11-25-final.zip`). Baseline before any change: **425 Python tests pass (4 skipped), 72 avatar
tests pass.**

## 1. What the measurements say (Phase A analysis)

Numbers are from this repo's own measurement files or from scripts in `research/tools/` run on the real library.

| Area | Finding | Evidence |
|---|---|---|
| Keeping up with speech | At an ordinary **140 words/min only 42 % of words are signed**, 90 % of the time the player is at its fastest catch-up level, and a segment can lag 60–90 s. The signer cannot keep up with *normal* speech, not just fast speech. | `signbridge/docs/MEASUREMENTS.md` Task 13 |
| Why it is slow | Spread the Sign clips (1,138 signs, half the library) last a median **2.04 s**, and **27 %** of their frames have the hands hanging at rest. Each isolated recording includes the hands rising from rest (**preparation**) and dropping back (**retraction**). A fluent signer never does that between signs. Dicta-Sign (1.48 s) and CERTH clips are already trimmed. | `research/tools/phases.py` |
| "Hands not visible" bugs | **465 / 2,301 recordings (20 %)** lose a hand in more than 20 % of their frames. In `avatar.js`, a hand missing from a frame keeps its stale arm target while its fingers relax towards rest. When it reappears it snaps back. `blendFrames` also drops a side that only the next frame has. | `research/tools/survey.py`, `avatar.js` `applyFrame` / `blendFrames` / `solveHands` |
| Face | **896 Dicta-Sign signs have no face channel at all**, although the SMPL-X files hold jaw and expression parameters that the importer discards. The other clips carry only 7 Kalidokit values (5 mouth vowels, blink, "surprised"). Grammar brows are faked with the VRM presets `surprised` / `angry`, which also move the eyes and mouth. | `smplx_import.py` (jaw 156:159, expression 169:179 unread), `avatar.js` `EXPR` |
| Avatar | Anime-style VRM characters, 9 expression presets, no ARKit / FACS channels. | `server/signs/avatars/` |
| Speech recognition | Live word error **≈ 28 %** on a dense real lecture (large-v3, int8_float16, beam 5). Key terms are misheard every time («διανύσματα»). Prompting with lecture terms had **no measurable effect**. Noise and echo push errors to 41–64 %. | MEASUREMENTS.md "Live mode", "SA7" |
| Translation | Gloss recall 0.478 / precision 0.653 vs one reference translation (CERTH test split). No Deaf signer has reviewed any sign. | README §7 |
| Sign correctness | Only video-tracked CERTH signs could be checked against their source (40 % passed the fidelity gate). Owner: "many bugs and weird signing occur". | MEASUREMENTS.md SA1 |

## 2. What the research says (selected, with what we take from each)

**Sign language production (SLP)**
- *Neural Sign Actors* (Baltatzis et al., CVPR 2024, [arXiv 2312.02702](https://arxiv.org/abs/2312.02702)) and the
  phonology-guided diffusion baseline ([arXiv 2603.17388](https://arxiv.org/abs/2603.17388)): diffusion over SMPL-X is the research
  frontier for text-to-motion. Neither is trained for ΕΝΓ, and the authors call sentence-level signing "very challenging".
  → **Medium-term**: our retrieved-sign approach is the right core today. Learned models belong in the
  *transitions* (co-articulation), not in inventing signs.
- *Signs as Tokens / SOKE* (Zuo et al., ICCV 2025, [arXiv 2411.17799](https://arxiv.org/abs/2411.17799)): retrieval-enhanced
  multilingual generation that conditions on dictionary signs. That is the same "retrieve, then smooth" philosophy as
  ours, done with a learned decoder. → The long-term path for a learned GSL generator built on our library.
- *An Open-Source Gloss-Based Baseline for Spoken to Signed Language Translation* (Moryossef et al., AT4SSL 2023,
  [arXiv 2305.17714](https://arxiv.org/abs/2305.17714)) / sign.mt: concatenates dictionary poses, fills missing
  keypoints, and smooths. → Confirms that **gap filling and trimming** of dictionary clips are standard and necessary.
- Gesture-phase theory (Kita, van Gijn & van der Hulst 1998: preparation · stroke · retraction), applied to sign
  segmentation (movement-epenthesis literature). → **Trim preparation and retraction; let the transition model carry the
  hand between strokes.**

**Non-manual markers and face**
- *Towards AI-driven Sign Language Generation with Non-manual Markers* (CHI 2025, [arXiv 2502.05661](https://arxiv.org/abs/2502.05661)):
  adding facial expressions and head movements **raised user acceptance**. → The face is product-critical.
- McDonald 2025 (UAIS 24(1)), "Considerations on generating facial nonmanual signals on signing avatars";
  "Challenges and opportunities in portraying emotion in generated sign language" (ACM 2025): emotion and mouthing
  compete for the lower face; **layer channels** (lexical mouth, grammatical brows, affect) instead of overwriting them.
- Mouthing: ViSiCAST users found *wrong* mouthings among the most disturbing features. Portuguese SL avatar
  mouthing improved comprehension and naturalness ([arXiv 2307.06124](https://arxiv.org/abs/2307.06124)).
  A Birmingham thesis measures how often GSL signs are mouthed (Tsourma 2019). → Use **real recorded mouth
  motion** (MediaPipe blendshapes from the source video) before any synthetic visemes.
- MediaPipe Face Landmarker outputs **52 ARKit-compatible blendshapes** per frame. FacePilot already ships its
  model (`face_landmarker.task`). → Re-extract a rich face channel for the 1,138 STS signs from the 9,761 source
  videos that are on this PC.
- ΕΝΓ grammar sources: Antzakas 2006 (negation, City Univ. London), Koraka 2020 (wh-questions, Ioannina),
  Zeshan 2004/2006 (typology of interrogatives and negation). → Every face rule keeps its source or stays `[RULE]`.

**Avatar**
- Ready Player Me shut down on 31 Jan 2026 (Netflix acquisition), so it is not an option.
- **Microsoft Rocketbox** (MIT licence, 115 rigged realistic humans; ARKit-compatible blendshapes released in 2022
  through HeadBox; finger rigs) is the only *free, commercially usable, realistic* rigged human library found.
  → Convert one to VRM 1.0 with the 52 ARKit "perfect sync" expressions (Blender + VRM add-on). Our sign data is
  bone-agnostic, so it plays unchanged.
- NVIDIA Audio2Face-3D (open-sourced 2025, NVIDIA Open Model License; ARKit output) is an option for mouthing from
  audio, but a GSL mouthing is not lip sync. Recorded mouth motion comes first.

**Speech recognition (Greek)**
- Whisper large-v3 is the strongest zero-shot Whisper for Greek (Common Voice WER 13.7 %, Vakirtzian et al.,
  Interspeech 2024). large-v3-turbo falls behind sharply on informal Greek ([arXiv 2609.13498](https://arxiv.org/abs/2609.13498)), so we stay on large-v3.
- ufal **SimulStreaming** (IWSLT 2025) supersedes whisper_streaming (LocalAgreement) with AlignAtt policies and lower latency.
- Greek fine-tunes exist (podcast corpus [arXiv 2406.15284](https://arxiv.org/abs/2406.15284), medical dictation
  [arXiv 2509.23550](https://arxiv.org/abs/2509.23550)). → Lecture-domain fine-tuning is a later research task. It needs our own transcribed lectures.

**Translation to gloss**
- Few-shot / retrieval-augmented LLM gloss translation with a **lexicon-constrained mapper** (AulSign, ECAI 2025,
  [arXiv 2508.18183](https://arxiv.org/abs/2508.18183)). That is our glossify design, which validates it. Next is retrieval of
  similar CERTH training pairs as few-shot examples.

**Interpreting under time pressure**
- Human interpreters keep up with fast speech by **compression and strategic omission**, not by signing faster
  (Heyerick, VGT interpreters, CIOL). → The catch-up ladder should first drop low-content signs, then speed up.

**Evaluation with Deaf users**
- EASIER project questionnaire methodology (sign-lang@LREC 2024); comprehension / naturalness 1–5 scales; individual
  signs are recognised almost as well from avatars as from humans, but sentence comprehension lags. → The study
  protocol in §4.

**Greek resources on this PC that are not used yet**
- `C:\signdata\signavatars` (SignAvatars SMPL-X pickles, with face parameters), `C:\signdata\gsl_iso`
  (CERTH GSL isolated, 310 glosses: a sign recogniser to verify our signs), `C:\signdata\extra\GSLL_LEMMAS.xls`.
- GLaM-Sign / FEELIT (Greek multimodal corpus with GSL video, ~30 h), Greek Elementary School SLT dataset
  (28k GSL videos, ICCVW 2023): the largest public GSL corpora, for a future learned model.

## 3. The task list (one best way each, in the order I execute them)

Ranked by (impact on what a Deaf viewer sees) × (certainty it works) ÷ (time).

| # | Task | Why this one, why now | Done when (measured) |
|---|---|---|---|
| **T1** | **Stroke extraction**: trim preparation and retraction from every sign. Detect them from wrist height and speed (gesture phases), non-destructively at load time, with a safety floor. | Root cause of "can't keep up" and of the bobbing "up-down-up-down" look. | Median STS clip duration down. `tools/fast_speech_eval.py`: higher signed share and lower delay at 140–220 WPM. Tests. |
| **T2** | **Hand-gap repair**: interpolate short missing-hand gaps, hold at the edges, and keep a hand that goes out of frame at rest. Pure function plus tests, applied at clip load. | The "hands not visible / buggy" class: 20 % of recordings. | Count of clips with gaps before/after, no frozen or snapping hand in the replay test. Tests. |
| **T3** | **Face channel from video**: MediaPipe 52 blendshapes for every STS sign, plus jaw and mouth from the Dicta-Sign SMPL-X files. Stored as a compact frame channel `f`. | Dicta-Sign signs have no face channel; the rest have 7 values. Face = grammar plus lexical mouthing. | Share of signs with a face channel, values sane (range, smoothness). Tests. |
| **T4** | **Face playback with layers**: ARKit-named channels drive "perfect sync" expressions when the model has them, otherwise they map onto the VRM presets. Grammar brows/head (prosody) are layered over lexical mouth instead of overwriting it. Brows no longer borrow `surprised`/`angry`. | Expressiveness without breaking the current avatars. | Avatar unit tests for the mapping and layering; render check. |
| **T5** | **Interpreter-style catch-up**: when behind, drop low-information signs first (repeated pronouns, copula, auxiliaries, discourse fillers), then speed up. Every dropped sign stays visible as a caption (no silent drops, as today). | Compression is what human interpreters do. Speeding past 1.3× makes signs unreadable. | `fast_speech_eval.py`: signed share up, worst delay down, 0 % silent drops kept. |
| **T6** | **Speech recognition**: (a) give each live phrase ~1 s of the previous audio as left context, cut from the output, to fix boundary words; (b) after recognition, correct **non-words** to the closest lecture term (Greek-aware edit distance on folded forms). The SA7 next step. | Live word error 28 %, key terms always wrong, prompting proven ineffective. | Unit tests; WER on lecture audio if the audio is on this PC (otherwise the harness ships, marked as not yet measured). |
| **T7** | **Realistic human avatar**: Rocketbox (MIT) → VRM 1.0 with 52 ARKit expressions and fingers, via Blender automation. | The owner's request; a human face is needed for real non-manual expressiveness. | The avatar loads in SignBridge, plays a sign and a face channel. Licence noted. |
| **T8** | **Automatic sign verification**: a pose-based isolated sign recogniser trained on CERTH GSL isolated (310 glosses). Run it on the avatar's replay of our signs to flag signs that do not look like themselves. | Owner: signs are often wrong. A machine check scales where a human check can't (it still does not replace a Deaf signer). | Recogniser accuracy on its own test split; list of flagged library signs. |
| **T9** | **ClearNotes, research-grounded**: a Greek readability measure (sentence length, syllables/word, rare-word share from the 39k Greek list) for every adapted text, shown and logged so adaptation quality is measured, not assumed. | ClearNotes claims "easier" without a number. | Tests; before/after numbers on the sample lessons. |

Then the research roadmap (not for one day; needs people, data or months):

1. **Deaf signers in the loop** (the single most important step). ΟΜΚΕ, ΕΚΠΑ Μονάδα Προσβασιμότητας, and the GSL interpreter
   programme at the University of Macedonia. Run an EASIER-style study: 30 demo sentences, comprehension and
   naturalness on 1–5 scales, presented in ΕΝΓ.
2. **Own clean recordings** with a Deaf signer. Capture with one camera plus a phone (MediaPipe + WiLoR, already in the repo).
   Licensed for commercial use, so the Spread the Sign and Dicta-Sign signs can be retired from a commercial build.
3. **Learned co-articulation**: train a small motion model on the GSL continuous data (CERTH sentences, GLaM-Sign) to
   generate the transitions between retrieved strokes (SOKE-style retrieval + generation).
4. **Lecture-domain Greek ASR fine-tune** on our own transcribed lectures (whisper large-v3 + LoRA). Or SimulStreaming.
5. **Partnerships and funding**: ILSP / Athena RC (Krikri, GSL resources), CERTH (GSL datasets), NKUA. EU EAA-driven
   demand; Horizon Europe / national accessibility calls.

## 4. Rules I keep while doing this

Measure, then claim. No sign is called correct, and the face rules stay `[RULE]` unless a source says otherwise.
Data never goes in git. Nothing is pushed to the public hackathon repo. No AI attribution anywhere.
