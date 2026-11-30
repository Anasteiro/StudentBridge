# FacePilot: optional eye tracking (desktop app, `facepilot_app/`)

Status: **implemented and unit-tested; not yet tried by a person with a real camera** (the work was done
unattended, and turning on someone's camera without them present is not acceptable). Everything below marked
*simulated* comes from `facepilot_app/tools/eval_eye_fusion.py`, not from people.

## 1. What the two reference projects are (studied, not copied)
| | bugraskl/eye-tracker | wolfmanstout/talon-gaze-ocr |
|---|---|---|
| Licence | MIT | Apache-2.0 (repo `LICENSE`; GitHub shows "none" because of the subtrees) |
| Input | ordinary webcam | **Tobii hardware eye tracker** through Talon (`gaze_ocr/eye_tracking.py` loads Tobii DLLs) |
| Goal | coarse: which **monitor** you look at → move pointer/focus there | fine: **voice** command names a word; OCR finds it near the gaze; click/select it |
| Gaze model | MediaPipe face mesh through OpenCV DNN (they avoid the MediaPipe runtime: its native analytics uploader), solvePnP head pose + iris offsets, ridge regression with polynomial terms on gaze features only, leave-one-point-out grading | Tobii gaze points |
| Anti false-activation | dwell 300 ms, hysteresis, cooldown, mouse/typing grace, looking-away detection | activation is a spoken command; OCR only within a padded box around recent gaze |
| OCR | none | screen-ocr: WinRT (Windows), Talon/Apple (macOS), Tesseract/EasyOCR |
| Platform deps | Qt, OpenCV, platform layers | **Talon** (closed runtime) + Tobii; not a standalone engine |

Conclusions: talon-gaze-ocr cannot be used as an eye-tracking engine (no webcam gaze; Talon/Tobii only). Its useful,
portable idea is "gaze narrows where OCR looks". eye-tracker shows that webcam gaze is reliable at the level of
*regions*, which is why it switches monitors rather than pointing at buttons.

## 2. Design (what FacePilot does)
`src/eye_gaze.py` (pure NumPy, tested), `src/eye_tracking.py` (Qt), `src/ocr_targets.py` (optional OCR).
1. **Features** from the MediaPipe Face Landmarker FacePilot already runs: head yaw/pitch/roll and position
   (transformation matrix) + each iris' position in its eye. Blink / half-closed eyes, strong head turn, iris at
   the eye edge and disagreement between the eyes lower the **confidence**.
2. **Calibration**: 9 dots, ~1.6 s each (≈15 s), look naturally (head movement allowed). Ridge regression, degree
   and strength chosen by **leave-one-point-out** error, which is shown to the user as an honest grade in pixels.
   Saved per screen size; a different display setup asks for recalibration.
3. **Fusion = gaze jumps, head fine-tunes** ("MAGIC pointing", Zhai et al. 1999): when the smoothed gaze (One Euro)
   rests ≥300 ms farther than a set distance from the pointer, the pointer jumps there. The existing head gestures
   do the last centimetres and the existing wink/eye gestures click. **Gaze movement and activation are separate.**
4. **Safety rules**: head control and manual mouse always win (0.5 s / 1 s grace); cooldown 600 ms; low confidence →
   gaze ignored, head control continues; pause button + F8; everything off by default.
5. **Dwell click** (opt-in): visible progress ring, configurable 0.5–3 s, needs high confidence, fires once per
   visit, and by default arms only after a head fine-tune (so reading never clicks).
6. **OCR snap** (opt-in): a ≤440×440 px square around the resting gaze is read with the system OCR (Windows.Media.Ocr,
   Greek first; macOS Vision code present but **untested**) and the jump lands on the nearest word box.
   The crop stays in memory; nothing is stored or sent.

## 3. Documented weaknesses of gaze control and how this addresses them
- **Midas touch** (Jacob 1990): looking is not intending; long dwell reduces accidental selection but slows
  interaction ([MacKenzie ETRA 2018 notes](https://www.yorku.ca/mack/etra2018.html),
  [JEMR dwell/target-size study](https://bop.unibe.ch/JEMR/article/download/JEMR.12.3.8/10149/26999)).
  → no gaze clicks by default; dwell opt-in, configurable, once per visit, head-confirmed.
- **Gaze pointing errs more than head pointing** in a Fitts' law comparison
  ([PMC7880147](https://pmc.ncbi.nlm.nih.gov/articles/PMC7880147)). → gaze only for the coarse jump; head for the
  fine part.
- **Fatigue**: fixation durations grow with fatigue (same sources). → pause any time, head-only remains complete.
- **Apple Eye Tracking (iOS 18)**: guides report drift with lighting/position and advise recalibrating and raising
  dwell time when misclicks happen ([digitalcitizen](https://www.digitalcitizen.life/how-to-use-eye-tracking-on-iphone/),
  [9to5mac](https://9to5mac.com/2024/09/19/turn-on-iphone-eye-tracking-ios-18/)). No formal accessibility review was
  found. → short calibration, visible confidence/status, low-confidence fallback, adjustable dwell.

## 4. Evaluation (simulated, reproducible)
`python facepilot_app/tools/eval_eye_fusion.py`: 300 random targets (32–96 px) per row. It runs the real
`EyePolicy` and FacePilot's real head-pointer speed law. Assumed: the webcam error model, the user's steering
behaviour and wink reliability.

| Gaze quality | Method | Selected the right target | Median time (s) | 90th pct (s) | Unintended clicks while reading (per min) |
|---|---|---|---|---|---|
| good webcam (assumed ~60 px bias, 25 px jitter) | A gaze pointer + dwell | 15% | 2.28 | 6.45 | 4.0 |
| good webcam (assumed ~60 px bias, 25 px jitter) | B head only (current) | 100% | 4.55 | 5.82 | 0 (wink) |
| good webcam (assumed ~60 px bias, 25 px jitter) | C fused: gaze jump + head | 100% | 2.27 | 2.92 | 0 (dwell off) / 0.0 (dwell on) |
| good webcam (assumed ~60 px bias, 25 px jitter) | D fused + OCR snap | 100% | 1.92 | 2.95 | 0 (dwell off) / 0.0 (dwell on) |
| average webcam (assumed ~120 px bias, 45 px jitter) | A gaze pointer + dwell | 0% | 8.00 | 8.00 | 0.0 |
| average webcam (assumed ~120 px bias, 45 px jitter) | B head only (current) | 100% | 4.32 | 5.75 | 0 (wink) |
| average webcam (assumed ~120 px bias, 45 px jitter) | C fused: gaze jump + head | 100% | 3.15 | 4.42 | 0 (dwell off) / 0.0 (dwell on) |
| average webcam (assumed ~120 px bias, 45 px jitter) | D fused + OCR snap | 100% | 3.05 | 4.38 | 0 (dwell off) / 0.0 (dwell on) |

Read honestly: under these assumptions, pointing *with* gaze alone (A) fails for small targets, which matches why
eye-tracker only switches monitors. The fusion (C/D) keeps head-only accuracy and cuts the median time by about a third
to a half. Before the head-intent rule, dwell-on produced 2.5 unintended clicks/min while reading (good webcam); the
rule removed them in simulation. **Still to measure with people:** calibration grade on real webcams, latency,
lighting, glasses, recovery after looking away, fatigue.

## 5. Platform notes
- Windows 10/11 x64: built and tested here (unit + Qt offscreen + OCR on Greek text). DPI scaling handled by mapping
  pyautogui pixels to Qt logical pixels for the indicator; calibration is in normalised screen units.
- macOS (Apple Silicon): same Python code; built only on a native GitHub runner. Needs Camera + Accessibility
  permissions (existing) and, for OCR snap only, Screen Recording. Vision OCR untested.
- Primary monitor only (multi-monitor not handled yet).
