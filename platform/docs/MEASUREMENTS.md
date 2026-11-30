# Platform measurements (what the pitch may claim, and how each number was taken)

All runs on the owner's Windows PC (NVIDIA GPU, Ollama with `ilsp/Llama-Krikri-8B-Instruct` GGUF, local Whisper
large-v3), on the owner's own K03 «Γραμμική Άλγεβρα» material (synced from eClass by the Connector) and one public
Uniflix lecture (part 2, 59:52). Nothing was sent to a cloud service.

## Captions (local Whisper, via SignBridge `/api/lecture-captions`)
| what | result | method |
|---|---|---|
| 1 h lecture → captions | **915 s (15.3 min)**, 792 cues, `large-v3 (GPU)` | `POST /api/lessons/{id}/captions`, wall time from the job (`seconds`) and a 15 s poll; Krikri was also using the GPU for part of the run |

Consequence: never transcribe on stage. The demo lecture's captions are made beforehand and stored as a library file.

## Study space (workspace) load
| what | before | after | method |
|---|---|---|---|
| `GET /api/lessons/{id}/content`, 20-file lesson (15 PDFs of slides) | 17.2 s every open | 0.15 s (2nd open, also after a restart) | in-process TestClient, wall time; notes blocks cached by file sha256 + reader version |
| same, with 792 caption cues and alignment | – | 0.62 s | same |
| caption ↔ slides alignment coverage | 18 % (all decks in a row) | 32 % (own deck: «Διάλεξη 14», match 0.27) | `alignment.coverage`; deck chosen by TF-IDF cosine captions ↔ material |
| notes blocks after PDF clean-up | ≈7000 | 5555 | accents `΄Α`→`Ά`, icon-font names, running footers with page counters, beamer overlay pages |

## «Ρώτα τη διάλεξη» (answers only from the lecture, checked by code)
Live API, real lesson (captions + 15 decks), local Krikri. 5 questions:

| question | outcome | sources |
|---|---|---|
| Τι είναι η γραμμική θήκη; | checked answer, 2.2 s | slide (Διάλεξη 14) + lecture moment 18:16 |
| Πώς βρίσκουμε τη διάσταση; | no checked answer: the model added a «3» its cited passages don't have → passages shown | 4 slides + 2 lecture moments |
| Τι είναι η βάση ενός χώρου; | checked answer | slide (Διάλεξη 14) |
| Τι σημαίνει γραμμικώς ανεξάρτητα; | checked answer (a theorem, not the definition: retrieval limit) | slide (Διάλεξη 5) |
| Ποιος κέρδισε το Μουντιάλ; | "Δεν το βρίσκω…", no model call | – |

Earlier run on the notes only (6 questions): the guard rejected 3 real model errors (invented `v1` where the slides
say `a1`, an invented `2x2`, a determinant formula rewritten as `a11*a22 - a12*a21`) and showed the passages instead.
Honest summary for the pitch: **every answer shown cites the lecture, and code rejects answers whose numbers, symbols
or formulas are not in the cited sources**. We do not claim the answers are always complete or correct.

## «Δες το όπως κάθε φοιτητής» (one paragraph, 4 profiles)
| what | result | method |
|---|---|---|
| dyslexia + ADHD + easy + low vision for one K03 paragraph | 7.7 s total (parallel), 3 rewritten by the model and passed the guards, low vision = presentation only | `compare_api.adapt_one` with live Krikri |
| quality issue found | ADHD bullets repeated themselves (6 points from 3 sentences) → near-duplicate points now dropped (never one with a number/term) | manual read |
| open issue | easy-read added a "Σημείωση:" definition not in the source; the guards check numbers/terms/negation/length, not paraphrased meaning | to measure in the seeded-error guard benchmark |

## Meaning guards: seeded-error benchmark (`tools/guard_bench.py`)
Real sentences, known errors planted exactly as a model could make them; `guards.check_rewrite` must reject them.
Correct light rewrites must pass. Deterministic (seeded), no model.

| planted error | before (built-in 20 / K03 60) | after adding 2 checks |
|---|---|---|
| number changed | 10/10 · 23/27 | same |
| number invented | 20/20 · 60/60 | same |
| negation dropped | 9/9 · 2/3 | same |
| Latin term / variable changed | 6/8 · 5/8 | same |
| formula operator flipped (= → ≠, + → −) | **0/4 · 0/22** | **4/4 · 22/22** |
| half of the sentence dropped | 6/7 · 1/4 | same |
| word turned into its opposite (αυξάνει → μειώνει) | **0/11 · 0/8** | **6/11 · 5/8** |
| **total** | **74 % · 69 %** | **88 % · 89 %** |
| correct rewrites wrongly rejected | 0/35 · 0/85 | 0/35 · 0/85 |

Honest limits: the antonym check is a fixed list of 28 Greek pairs (it includes the benchmark's pairs, so the K03 row
is the fairer number); paraphrases that change meaning without numbers, symbols, negation or listed opposites are
NOT caught. Real Krikri on 8 math-heavy K03 paragraphs × 2 profiles: 5/16 adapted, 11/16 kept the original (shown
with the reason); the new operator check decided 2 of the 11 (one model-invented set of equations, one possibly a
dash read as a minus).

## Demo path, measured on the owner's PC (`platform/tools/demo_check.py`, RTX 12 GB, Krikri 8B)
Lesson: Γραμμική Άλγεβρα (K03), Uniflix lecture, 54:32, 789 caption cues, 20 course files.
| What | Before | After | How |
|---|---|---|---|
| Notes blocks in the study space | 7,469 (56 % repeats of animated slide steps) | 2,572 | build steps collapsed (`lessons.build_steps`, tests/test_slide_builds.py) |
| Study space load, warm | 0.56 s | 0.26–0.31 s | fewer blocks |
| «Δες το όπως κάθε φοιτητής», 4 profiles, first call | timed out at 180 s (cold model after reboot); then all 3 AI profiles «kept the original» on a formula-dense passage | 8.2 s, all 3 AI profiles adapted and passed the guards | model warmed at start (`OllamaClient.warm`), prose passage picked |
| Krikri first request after a reboot | 67 s load | ~1 s (loaded at start, same num_ctx) | `tests/test_llm_warm.py` |
| «Ρώτα τη διάλεξη», in-lecture question | n/a | 2.1 s, checked answer with 2 sources | demo_check |
| «Ρώτα τη διάλεξη», off-topic question | n/a | refused («not in this lecture»), 0.4 s | demo_check |
| Signer plan, 20 caption lines | n/a | 0.14 s; 84 signs, 64 fingerspelled, 5 captions (coverage 48 %) | demo_check → SignBridge /api/match |
| Lecturer «Έλεγξε τις διαφάνειές μου», 87-page deck | n/a | 1.2 s | demo_check |
The fingerspelled share (64 of 153 tokens) is the target of the Spread the Sign import.

## ClearNotes on math-heavy text: formula protection (review R1-2; `platform/tools/math_bench.py`)
The 8 most formula-dense paragraphs (≥ 25 words) of the K03 lesson's own decks × 2 profiles (dyslexia, easy), real
Krikri 8B, no cache. "Adapted" = the rewrite passed every guard; otherwise the original is kept (as always).
Formula protection: formula spans are cut out and replaced by placeholders before the model sees the text, then put back
byte-identical; if the model loses a placeholder, one guarded whole-paragraph attempt follows.
| | run 1 | run 2 | run 3 | run 4 |
|---|---|---|---|---|
| before (whole paragraph) | 2/16 | 3/16 | 3/16 | 1/16 |
| placeholders only (⟦n⟧, then @n@) | 5/16 | 4/16 | – | – |
| **placeholders + guarded fallback (now)** | – | – | **9/16** | **8/16** |
Placeholder style measured separately (8 paragraphs, dyslexia): Krikri kept every placeholder in 1/8 with ⟦n⟧, 3/8 with
[Τn], 4/8 with @n@. Run-to-run variation is ±2/16 (the model is not deterministic). Limits: 7–8/16 still keep the
original (the model rewrites formulas itself or drops one); never a changed formula shown.
Tried and reverted: adding a worked example to the placeholder instruction gave 6/16 and 6/16 (worse
than 8–9/16 without it); Krikri copied the example's wording. The instruction stays example-free.

## «Ρώτα τη διάλεξη» (slides only) on 6 real student questions, K03 lesson (real Krikri)
Before: «Τι είναι η βάση…;» answered with the definition of DIMENSION (grounded but off-question); «Πώς ελέγχω…
ανεξάρτητα;» began «Αν αυτός…» (pointing at nothing); 4/6 answered, 1 passages, 1 off-topic refused.
Changes (code, no guard loosened): definition questions rank passages that define the term ×1.6; an answer must contain
the term asked about and must not open with a dangling pronoun (else one retry, then the passages); a bracket stuck to a
variable («V)») is no longer mistaken for a new term (it had refused a correct definition).
After: the off-question and dangling answers are gone (now «Αν ο προσδιοριστής δεν είναι μηδέν…»); the off-topic
question is still refused. Honest limit: for «βάση» and «κλιμακωτή μορφή» the model often paraphrases the definition
too loosely (the support guard drops that sentence) or adds outside knowledge («απαλοιφή Gauss», refused): those show
the lecture's own passages instead of a written answer. Tried and reverted: an extra prompt line asking for the
definition first (no gain, one answer lost).
