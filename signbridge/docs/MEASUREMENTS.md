# SignBridge Measurements

Measured on the `lane-sign` copy of the private sign library (`signbridge/server/signs/`).
All numbers below are mechanical checks (pose geometry and simulated playback timing). They do **not** measure whether any sign is correct or natural ΕΝΓ — only a Deaf ΕΝΓ signer can judge that.

## 0.5 Baselines

### 1. Sign quality check (`signcheck.py`)

- **Command:** `server\.venv\Scripts\python.exe server\signcheck.py` (from `signbridge/`)
- **Total recordings checked:** 1165

| Verdict | Count | Share |
|---|---:|---:|
| Broken (quarantined, never played) | 94 | 8.1% |
| To review (`warn`, plays) | 143 | 12.3% |
| OK | 925 | 79.4% |
| Unchecked (format without hand/arm points) | 3 | 0.3% |

### 2. Catch-up playback latency & coverage (`tools/catchup.py`)

- **Notes:** Run with `server/signs/meta/quarantine.json` active (the 94 broken signs quarantined, matching live playback). `catchup.bat` expects `transcripts/live_*.srt`, which is not present in this worktree; measurements below use the committed lecture transcripts in the repo (`platform/samples/διάλεξη_7_γράφοι.vtt`, `platform/samples/διάλεξη.vtt`, and `signbridge/tools/testdata/sample_el.srt`).

#### Primary lecture transcript: `platform/samples/διάλεξη_7_γράφοι.vtt` (2.5 min, 30 pieces, 236 tokens)

- **Command:** `server\.venv\Scripts\python.exe tools\catchup.py --srt ..\platform\samples\διάλεξη_7_γράφοι.vtt`

| Rule | Median delay | p90 delay | Worst delay | Signed | Spelled | Captions | Dropped |
|---|---:|---:|---:|---:|---:|---:|---:|
| `new: time-based ladder` (with quarantine) | **9.3 s** | 13.0 s | 19.0 s | **42.7%** | **1.7%** | **36.3%** | **19.2%** |
| `old: count-based` (with quarantine) | 12.8 s | 19.5 s | 29.6 s | 13.2% | 13.2% | 0.0% | 73.5% |
| `new: time-based ladder` (`SB_QUARANTINE=off`, ref only) | 9.3 s | 12.8 s | 18.8 s | 46.2% | 1.3% | 36.3% | 16.2% |

#### Secondary short transcripts (with quarantine active)

| Transcript | Command | Rule | Median delay | p90 | Worst | Signed | Spelled | Captions | Dropped |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `platform/samples/διάλεξη.vtt` (0.2 min, 25 tokens) | `tools\catchup.py --srt ..\platform\samples\διάλεξη.vtt` | `new: time-based ladder` | 9.3 s | 13.4 s | 16.5 s | 56.0% | 4.0% | 40.0% | 0.0% |
| `signbridge/tools/testdata/sample_el.srt` (0.3 min, 22 tokens) | `tools\catchup.py --srt tools\testdata\sample_el.srt` | `new: time-based ladder` | 5.6 s | 7.9 s | 10.8 s | 72.7% | 4.5% | 22.7% | 0.0% |

---

## 1.5 Pose Repairs Before Dropping

- **Commands:**
  - `server\.venv\Scripts\python.exe tools\repair_poses.py`
  - `server\.venv\Scripts\python.exe server\signcheck.py`
  - `server\.venv\Scripts\python.exe tools\catchup.py --srt ..\platform\samples\διάλεξη_7_γράφοι.vtt`
- **Details & full per-sign log:** [REPAIRS.md](REPAIRS.md). `signcheck.py` thresholds were NOT modified.
- **Honesty status:** All 208 updated poses are **mechanically repaired (passes `signcheck`), not yet reviewed by a Deaf signer**. They carry a `repaired` metadata dict and are surfaced first in `/review` under *"Επισκευασμένα αυτόματα — θέλουν έλεγχο από κωφό νοηματιστή"* so they never drop out of human review.

### Sign quality check: before → after (`signcheck.py`, 1165 recordings)

| Verdict | Before | After | Change |
|---|---:|---:|---:|
| Broken (quarantined, never played) | 94 (8.1%) | **26 (2.2%)** | **-68** |
| To review (`warn`, plays) | 143 (12.3%) | **3 (0.3%)** | **-140** |
| OK (`signcheck` pass; includes 208 mechanically repaired, not yet reviewed by a Deaf signer) | 925 (79.4%) | **1133 (97.3%)** | **+208** |
| Unchecked (`q`-only format) | 3 (0.3%) | 3 (0.3%) | 0 |

### Catch-up playback: before → after (with active `quarantine.json`, `new: time-based ladder`)

| Transcript | Stage | Median delay | p90 | Worst | Signed | Spelled | Captions | Dropped |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `διάλεξη_7_γράφοι.vtt` (236 tokens) | Before (94 broken) | 9.3 s | 13.0 s | 19.0 s | 42.7% | 1.7% | 36.3% | 19.2% |
| `διάλεξη_7_γράφοι.vtt` (236 tokens) | **After (26 broken)** | **9.3 s** | **12.9 s** | **19.0 s** | **43.6%** | **1.7%** | **35.5%** | **19.2%** |
| `sample_el.srt` (22 tokens) | Before (94 broken) | 5.6 s | 7.9 s | 10.8 s | 72.7% | 4.5% | 22.7% | 0.0% |
| `sample_el.srt` (22 tokens) | **After (26 broken)** | **5.6 s** | **7.9 s** | **10.8 s** | **77.3%** | **4.5%** | **18.2%** | **0.0%** |
| `διάλεξη.vtt` (25 tokens) | Before / After | 9.3 s | 13.4 s | 16.5 s | 56.0% | 4.0% | 40.0% | 0.0% |

---

## 2.6 Catch-Up Speed & Zero Silent Content Drops

- **Command:** `server\.venv\Scripts\python.exe tools\catchup.py --srt <file>` (with repaired poses + active `quarantine.json`)
- **What changed (`web/signplayer.js`, `tools/catchup.py`, `tools/best_window.py`):**
  1. **Zero silent drops of content words:** previously `sbTrim` discarded old segments silently (19.2% of tokens on `διάλεξη_7_γράφοι.vtt` — all 45 dropped tokens were real lecture content words: definitions, negations, homework exercises; stutters/fillers like `εεε`/`εμμ` are already removed earlier by `wordpolicy.clean()`). Now `sbTrim` returns `droppedTokens` and `SignPlayer.push()` immediately displays every trimmed content word in the visible catch-up caption strip (`Υπότιτλοι (προσπέραση): …`).
  2. **Phrase-level caption grouping:** consecutive captioned/unknown words in the same segment coalesce into one readable caption phrase (`min(1050, 380 + 140 * n) / speed` ms) instead of flashing one word at a time.
  3. **Earlier gentle catch-up entry + snappier single-word captions:** `relaxed: 4000 → 2500 ms`, `hurry: 8000 → 5500 ms`, `captionMs: 900 → 700 ms`. Sign playback speeds (`1.0× / 1.3× / 1.6×`), minimum sign visibility (`800 ms + 150 ms hold`), and fingerspelling speed cap (`1.2×`) were **not** weakened.
  4. **Honest caption accounting fix in `tools/catchup.py`:** `type == "caption"` tokens (English terms, acronyms, decimals, codes) are now counted under `caption` instead of being miscounted under `signed` (so baseline 0.5's `42.7%` on `διάλεξη_7_γράφοι.vtt` was `38.2%` true signs + `4.5%` pre-existing English captions).

### Before → After (`new: time-based ladder`, active quarantine)

| Transcript | Stage | Median delay | p90 | Worst | Signed | Spelled | Captions (trim-cap) | Dropped content words |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `διάλεξη_7_γράφοι.vtt` (235 tok) | Baseline 0.5 (raw / honest sign%) | 9.3 s | 13.0 s | 19.0 s | 42.7% *(38.2% honest)* | 1.7% | 36.3% *(40.8% honest)* | **19.2%** |
| `διάλεξη_7_γράφοι.vtt` (235 tok) | After 1.5 repairs | 9.3 s | 12.9 s | 19.0 s | 43.6% | 1.7% | 35.5% | **19.2%** |
| `διάλεξη_7_γράφοι.vtt` (235 tok) | **After 2.6 speed + zero-drop** | **6.7 s** (-28%) | **9.8 s** | **16.1 s** | **42.9%** (+4.7 pp honest) | 0.9% | 56.2% (7.7% trim-cap) | **0.0%** |
| `διάλεξη.vtt` (25 tok) | Before (0.5 / 1.5) | 9.3 s | 13.4 s | 16.5 s | 56.0% *(52.0% honest)* | 4.0% | 40.0% *(44.0% honest)* | 0.0% |
| `διάλεξη.vtt` (25 tok) | **After 2.6** | **6.9 s** (-26%) | **8.6 s** | **10.1 s** | **52.0%** | 0.0% | 48.0% (0.0% trim-cap) | **0.0%** |
| `sample_el.srt` (22 tok) | Before (1.5) | 5.6 s | 7.9 s | 10.8 s | 77.3% | 4.5% | 18.2% | 0.0% |
| `sample_el.srt` (22 tok) | **After 2.6** | **5.5 s** | **7.3 s** | **7.7 s** | **77.3%** | 0.0% | 22.7% (0.0% trim-cap) | **0.0%** |

*(Note: on `διάλεξη_7_γράφοι.vtt`, the irreducible floor from median half-cue duration 2.38 s + simulated ASR delay 1.50 s is 3.88 s, so actual queue waiting time dropped from ~5.4 s to ~2.8 s, a 48% reduction.)*

---

## Task 13: Fast-Speech Catch-Up Stress Test

- **Command:** `server\.venv\Scripts\python.exe tools\fast_speech_eval.py` (replaying the 316-word text of `platform/samples/διάλεξη_7_γράφοι.vtt` at escalating speaking speeds 140 → 260 WPM with active `quarantine.json` and 1.5 s ASR delay)
- **Goal:** verify what the catch-up ladder (`L0` relaxed 1.0× → `L1` hurry 1.3× → `L2` caption 1.6× → `trim→cap` visible catch-up caption strip) does under deliberately fast speech, confirming **0.0% silent content drops** and bounded delay.

### Ladder behavior across speaking speeds (316 words, 12-word segments)

| WPM | Speech duration | Median delay | p90 | Worst | Signed | Spelled | Inline cap | Trim cap | Dropped content | L0 | L1 | L2 | Trim→cap |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 140 | 135.4 s | 7.6 s | 11.7 s | 16.1 s | 42.1% | 0.4% | 49.8% | 7.7% | **0.0%** | 1.3% | 1.3% | 89.7% | 7.7% |
| 180 | 105.3 s | 7.7 s | 9.7 s | 13.5 s | 35.6% | 0.0% | 42.5% | 21.9% | **0.0%** | 0.9% | 0.0% | 77.3% | 21.9% |
| 220 | 86.2 s | 6.9 s | 8.9 s | 13.4 s | 32.2% | 0.0% | 35.6% | 32.2% | **0.0%** | 0.0% | 0.4% | 67.4% | 32.2% |
| 260 | 72.9 s | 5.8 s | 7.8 s | 12.2 s | 26.6% | 0.0% | 30.9% | 42.5% | **0.0%** | 0.0% | 0.0% | 57.5% | 42.5% |

### Per-segment visibility trace at 220 WPM (first 15 segments)

| Seg | Arrival | Words | Ladder steps | Max lag | Signed | Spelled | Inline cap | Trim cap | Visible |
|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0 | 4.8 s | 7 | L2 | 62.2 s | 5 | 0 | 2 | 0 | 100.0% |
| 1 | 8.0 s | 7 | L2 | 93.5 s | 2 | 0 | 5 | 0 | 100.0% |
| 2 | 11.3 s | 10 | L2 | 66.0 s | 3 | 0 | 7 | 0 | 100.0% |
| 3 | 14.6 s | 10 | L2 | 75.6 s | 3 | 0 | 7 | 0 | 100.0% |
| 4 | 17.9 s | 8 | trim→cap | 0.0 s | 0 | 0 | 0 | 8 | 100.0% |
| 5 | 21.1 s | 7 | L2 | 24.9 s | 3 | 0 | 4 | 0 | 100.0% |
| 6 | 24.4 s | 7 | L2 | 47.5 s | 2 | 0 | 5 | 0 | 100.0% |
| 7 | 27.7 s | 9 | L2 | 46.7 s | 4 | 0 | 5 | 0 | 100.0% |
| 8 | 31.0 s | 8 | L2 | 51.0 s | 3 | 0 | 5 | 0 | 100.0% |
| 9 | 34.2 s | 8 | L2 | 61.6 s | 4 | 0 | 4 | 0 | 100.0% |
| 10 | 37.5 s | 9 | L2 | 68.9 s | 5 | 0 | 4 | 0 | 100.0% |
| 11 | 40.8 s | 9 | trim→cap | 0.0 s | 0 | 0 | 0 | 9 | 100.0% |
| 12 | 44.0 s | 8 | L2 | 40.4 s | 3 | 0 | 5 | 0 | 100.0% |
| 13 | 47.3 s | 9 | L2 | 40.9 s | 4 | 0 | 5 | 0 | 100.0% |
| 14 | 50.6 s | 11 | trim→cap | 0.0 s | 0 | 0 | 0 | 11 | 100.0% |

Every segment stays **100.0% visible** across all speaking speeds (zero silent drops). Under extreme 260 WPM speech, the ladder smoothly shifts excess backlog from signs/inline captions into visible trim-captions while keeping worst delay bounded at 12.2 s.

---

## Wave SA1: Fidelity Baseline on Full Library

- **Command:** `server\.venv\Scripts\python.exe tools\eval\fidelity.py --replay-library server\signs --run sa1_baseline_rig` (replaying all **1,162** clips with hand/arm keypoints on `SignAvatar` + `default.vrm` at 60 Hz production easing via headless Chrome, DTW-aligned against clip targets; 3 `q`-only clips skipped as unchecked).
- **Important scope note (Rule 3):** For `dictasign` (893 signs) and `letter` (24 letters), the comparison input is the stored motion data itself (`clip → avatar`), so **100.0% measures avatar replay/retarget fidelity against its own input — NOT linguistic correctness and NOT fidelity to a source video**. Do **not** quote 100% or 87.3% as "sign accuracy".
- **Headline video-tracked baseline:** `dataset` (video-tracked GSL) **96 / 239 passed (40.2%)**; `other` (`.webm`/`.mp4` video-tracked) **2 / 6 passed (33.3%)**. Raising the video-tracked pass rate without regressing `dictasign`/`letter` replay fidelity is the SA3 target.
- **Gate thresholds:** `wrist_path_err ≤ 0.25 sw`, `body_loc_err ≤ 0.30 sw`, `both_hands_err ≤ 0.30 sw`, `palm_orient_deg ≤ 30°`, `handshape_deg ≤ 25°`, `worst_finger_deg ≤ 40°`, `swap_rate ≤ 0.10`, `side_mismatch ≤ 0.25`, no mirrored/swapped hands.

### Replay Fidelity by Source Kind (where the failures live)

| Source kind | Signs | Passed | Pass rate | Median score | Median wrist err (sw) | Median palm err | Median handshape err |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`dataset` (video-tracked GSL — headline)** | **239** | **96** | **40.2%** | **60.04** | **0.2126** | **11.89°** | **18.64°** |
| **`other` (`.webm`/`.mp4` video-tracked)** | **6** | **2** | **33.3%** | **55.89** | **0.1339** | **8.62°** | **17.16°** |
| `dictasign` (SMPL-X clip → avatar replay only) | 893 | 893 | 100.0% *(replay)* | 87.88 | 0.0163 | 2.20° | 7.51° |
| `letter` (24 Greek letters, clip → avatar replay only) | 24 | 24 | 100.0% *(replay)* | 90.34 | 0.0223 | 2.65° | 5.61° |

### All-Clips Per-Channel Breakdown (1,162 clips, `clip → avatar` replay)

| Metric | Unit | n | Median | Mean | p90 | Max |
|---|---|---:|---:|---:|---:|---:|
| `fidelity_score` | 0–100 (higher = better) | 1,162 | 85.37 | 80.76 | 93.25 | 96.75 |
| `wrist_path_err` | shoulder widths | 1,162 | 0.0183 | 0.0630 | 0.2172 | 0.6435 |
| `wrist_path_p95` | shoulder widths | 1,162 | 0.0590 | 0.1273 | 0.3156 | 1.3820 |
| `body_loc_err` | shoulder widths | 1,162 | 0.0183 | 0.0630 | 0.2172 | 0.6435 |
| `both_hands_err` | shoulder widths | 718 | 0.0222 | 0.0619 | 0.1397 | 0.7623 |
| `palm_orient_deg` | degrees | 1,162 | 2.45° | 4.64° | 12.67° | 41.40° |
| `handshape_deg` | degrees | 1,162 | 8.16° | 10.21° | 19.94° | 55.24° |
| `worst_finger_deg` | degrees | 1,162 | 15.75° | 17.44° | 28.82° | 104.96° |
| `thumb_deg` | degrees | 1,162 | 3.46° | 5.23° | 11.43° | 36.66° |
| `index_deg` | degrees | 1,162 | 5.72° | 8.53° | 18.43° | 71.10° |
| `middle_deg` | degrees | 1,162 | 6.27° | 9.66° | 21.69° | 104.96° |
| `ring_deg` | degrees | 1,162 | 9.61° | 12.12° | 21.88° | 78.51° |
| `little_deg` | degrees | 1,162 | **14.70°** | 15.52° | 26.91° | 67.78° |
| `handshape_dist` | palm lengths | 1,162 | 0.1107 | 0.1384 | 0.2575 | 0.6809 |

- **Failure breakdown (147 failed signs, all from `dataset` / `other` video-tracked sources):** `wrist_path_err` (89), `handshape_deg` (78), `body_loc_err` (64), `worst_finger_deg` (42), `both_hands_err` (36), `palm_orient_deg` (11), `swap_rate` (10), `side_mismatch` (9).
- **Pre-repair vs post-repair drift audit (208 signs repaired in 1.5):** **208 / 208 passed** SA1 fidelity vs their pre-repair originals (median score **96.87**, median handshape drift **2.54°**, palm drift **0.00°**).

---

## Wave SA2: Handshape Hold-Frame Baseline on Full Library

- **Classifier validation on 72 known labelled ΕΝΓ handshapes (`handshape.validate_on_known_letters()`):**
  - **Overall: 70 / 72 (97.2%)** across three independent known-letter sets:
    - `avatar-src/signo/gsl_landmark_templates.json` (24 letters): **24 / 24 (100.0%)**
    - `avatar-src/signo/letters.json` (24 letters): **23 / 24 (95.8%)** (miss: `Τ` predicted `C_CURVED`)
    - `server/signs/poses/letter-*.json` (24 photo-tracked Greek letters): **23 / 24 (95.8%)** (miss: `Ξ` predicted `FLAT_B`)
  - *(Note: validates the 18-class geometric classifier on static known ΕΝΓ handshapes; dynamic hold-frame agreement on full signs is mechanical, not Deaf-signer linguistic verification.)*
- **Command:** `server\.venv\Scripts\python.exe tools\eval\handshape.py --rig-run sa1_baseline_rig` (18-class ΕΝΓ palm-local handshape classifier evaluated at DTW-aligned hold frames, clip vs avatar replay).
- **Signs checked:** 1,162 — **798 agreed (68.7%)**, **364 flagged (31.3%)**.
- **Active hands checked:** 1,948 — **1,520 agreed (78.0%)**, **428 disagreed (22.0%)** (Right: 933/1160 = **80.4%**; Left: 587/788 = **74.5%**).

### Top Handshape Confusions (source hold → avatar hold)

| Source handshape | Avatar handshape | Count | Diagnosed root cause (SA3 target) |
|---|---|---:|---|
| `O_CLOSED` | `FLAT_B` | **45** *(41 Left)* | Hanging/lap non-dominant hand (`t[1] < -1.3`) relaxed to `REST` by `avatar.js` + finger clamping |
| `C_CURVED` | `FLAT_B` | **43** *(32 Left)* | Same hanging-hand relaxation + `limitFinger` clamping on tilted ring/little curl planes |
| `O_CLOSED` | `C_CURVED` | **36** | Partial opening of curled fingers (`solveHands` stale parent matrix + `limitFinger.spread`) |
| `FIST_A` | `O_CLOSED` | **34** | Fist fingers under-curled on ring/little (`RingIntermediate` 25°, `LittleDistal` 38° error) |
| `OPEN_5` | `FLAT_B` | **24** | Finger spread / thumb abduction clamped by `FINGER_LIMITS.spread` |
| `C_CURVED` | `OPEN_5` | **21** | Curved fingers straightening |
| `O_CLOSED` | `BENT_5_CLAW` | **15** | Thumb-index pinch opening slightly |
| `PINCH_F` | `FLAT_B` | **13** | Index-thumb pinch flattened |

Full per-sign tables & flagged lists saved to `eval_runs/sa1_baseline_rig/fidelity/` and `eval_runs/sa1_baseline_rig/handshape/` (and snapshots in `server/signs/meta/runs/`).

---

## STS-2: 50 Spread the Sign Videos Baseline (Measured with `signcheck` + SA1 + SA2, BEFORE SA3 Fixes)

- **Command:** `server\.venv\Scripts\python.exe tools\sts_pipeline.py --plan server\signs\meta\runs\sts_inventory_plan_20261124-200659.json --limit 50 --run sts2_trial50`
- **Pipeline reused (no fork, ZERO Python MediaPipe):** browser WASM `@mediapipe/tasks-vision` + local `server/models/rtmw_x.onnx` in headless Chrome (`web/eval.html`), then `datasets.trim_idle` → `lift3d.apply(..., yaw=False, depth_smooth=2, floor=PRIOR_LENGTHS)` → `datasets.refine_frames` → `handprior.apply(hold=2, symmetry=True)` into new overlay `server/signs/poses_sts2_trial50/`.
- **Throughput (GPU WebGL/WebGPU):** **mean 8.68 s/video**, **median 8.11 s/video** (444.9 s wall for 50 videos; `126.1 ms/frame` median). At this rate, all ~7,300 new STS candidates take ~17.5 hours of single-worker GPU tracking (~11 hours for Tier 1+2).

### Baseline Quality on 50 STS Videos (BEFORE SA3 fixes — STOP before scaling!)

| Metric | Result (50 videos) | Target / Gate | Status |
|---|---:|---:|---|
| Videos tracked & built | **50 / 50 (100%)** | — | OK (0 crashes, `pose_found = 1.0`, `hand_recall = 1.0` med, `id_switch = 0`) |
| `signcheck` (`ok` / not broken) | **0 / 50 (0.0%)** *(50 broken)* | ≥ 80% | **FAIL — must fix in SA3 before scaling** |
| SA1 `clip → avatar` pass rate | **12 / 50 (24.0%)** *(med score 46.12)* | ≥ 80% | **FAIL** |
| SA1 `source_video → avatar` pass rate | **4 / 50 (8.0%)** *(med score 23.27, wrist 0.376 sw, palm 24.2°, hs 33.9°)* | ≥ 80% | **FAIL** |
| SA2 hold handshape agreement (`clip → avatar` / `source → avatar`) | **14 / 50 (28.0%)** / **15 / 50 (30.0%)** | ≥ 80% | **FAIL** |
| **Combined accuracy gate (`signcheck` + SA1 + SA2)** | **0 / 50 (0.0%)** | — | **BLOCKED pending SA3 fix loop** |

### Root-Cause Diagnosis (why STS-2 pass rate < 80%)
1. **100% of STS clips failed `signcheck` due to `bones-stretch` (`bone_cv3d = 0.377` median, up to 73%) and `joint_bad` (33.8% median):** monocular hand tracking (`MediaPipe + RTMW-x` 2D/3D fusion) fluctuates bone lengths wildly when fingers turn edge-on, and `handprior.apply()` explicitly kept the corrupted per-frame bone lengths (`np.linalg.norm(H[i][b] - H[i][a])`) instead of enforcing rigid per-clip anatomical bone lengths + physiological joint bounds.
2. **SA1 `source_video → avatar` wrist error (`0.376 sw`) had a coordinate mismatch + hanging-hand bug:** `sts_pipeline.py` ran `lift3d(yaw=False)` while `fidelity.from_raws()` ran `lift3d(yaw=True)`, AND `fidelity.from_clip()` did not mask resting lap hands (`t[1] < -1.3`) that `avatar.js` relaxes to `REST`.
3. **Avatar finger solver (`avatar.js` `solveHands` + `motion.js` `limitFinger`) flattens curled fingers** (`O_CLOSED`/`C_CURVED` → `FLAT_B`, ring/little distal errors 17–38°) due to missing `updateMatrixWorld()` between chained finger joints and overly tight `spread` clamping on tilted ring/little curl axes.






## Live mode on real lecture audio (`platform/tools/live_check.py`)
Two 120 s excerpts of the K03 Γραμμική Άλγεβρα lecture (Uniflix), streamed into `/ws/live` in real time
(100 ms chunks, like a microphone). Reference = the lecture's offline large-v3 captions (themselves not perfect).
Audio files stay local (`.worktrees/audio/`, never committed). RTX 12 GB with Krikri loaded.
| Clip | Code | Final segments | Word error vs reference | Caption delay median / worst | Signed / fingerspelled | Invented phrases signed |
|---|---|---|---|---|---|---|
| 10:00–12:00 (mostly silence, restart after a break) | before | 15 | 74.5 % (47 ref words: too few to trust) | 1.31 / 3.01 s | 57 % / 43 % | 4: «Σας ευχαριστώ» ×2, «Αμήν», «Ευχαριστώ» |
| same | NoiseGate | 9 | 48.9 % | 1.57 / 2.13 s | 59 % / 41 % | 1: «Αμήν» on a 0.4 s loud sound (may be real speech; not tuned further on one clip) |
| 20:30–22:30 (densest 2 min, 322 ref words) | before | 29 | 29.8 % | 1.52 / 2.43 s | 65 % / 35 % | 0 |
| same | NoiseGate | 29 | 27.6 % and 31.1 % (two runs: run-to-run variation, no measurable change) | 1.60 / 3.08 s | 65 % / 35 % | 0 |
Live recognition misses the key term «διανύσματα» every time («ιδανίσματα»/«ειδενίσματα»), which the offline captions
get right: next step is giving live mode the lecture's own vocabulary (SA7).

### Lecture terms as recogniser context (`/ws/live?vocab=`, 30 terms from the lesson's slides): no measurable effect
Dense clip, same session: word error 27.6 % without terms; 28.0 % and 27.6 % with terms (two runs). Key-term counts
(διανυσ-, γραμμικ-, βάση/βάσεις, ανεξάρτητ-) the same; «διανύσματα» still misheard once per run («αδενίσματα»,
«δενίσματα»). Kept (cheap; the next step needs the same terms): SA7 next step = after recognition, replace only
NON-words (not Greek, not in the sign library) with the closest lecture term, measured the same way.

## Whisper large-v3 on the GPU: float16 vs int8_float16 (review task R0-6)
Same dense 120 s K03 clip, offline, beam 5, VAD on; reference = the lecture's offline captions; RTX 12 GB.
| compute type | GPU memory for the model | word error | transcribe time |
|---|---|---|---|
| float16 (before) | 4.0 GB | 23.9 % | 44.0 s |
| **int8_float16 (now default)** | **2.1 GB** | **22.4 %** | 44.7 s |
Why: SignBridge died once with a native out-of-memory fail-fast (0xC0000409) while Krikri (6 GB) and an eval job shared
the 12 GB GPU. Halving Whisper's memory removes most of that squeeze; start.bat also restarts SignBridge if it exits.

## Never fingerspell what recognition invented (review R0-1; `server/wordcheck.py`)
Offline, on the tokens of 6 earlier live runs of the dense K03 clip: 521 spelled tokens; 86 were recognition errors
(no lemma, not in the 39k-word Greek list, no stem shared with the lecture's terms, not a name) and now show a brief
«?» instead of letter-by-letter fingerspelling. Known mishearings caught: 13/13. Real words wrongly marked: 2 rare forms
(παράξει, συνταγμένων) out of a 19-word real-word check; real lecture words (βάση, διανύσματα, χώρου…) untouched.
Live, dense clip with terms: signed 64 % · spelled 29 % (was 33–35 %) · captions 7 % (incl. «?»),
word error 25.2 %. Delay median 3.2 s / worst 6.9 s **while the STS tracking run used 88 % of the GPU** (1.6 s without it).

## SA7 hard-audio stress test, baseline (`platform/tools/audio_stress.py`)
The dense 120 s K03 clip, degraded in controlled ways and streamed through live mode (with the lecture's terms, the
NoiseGate and the «?» marking). Reference = the lecture's offline captions. GPU shared with the STS tracking run
(delays are therefore ~3 s instead of ~1.6 s). Quiet speech is robust (relative noise gate); noise and echo are not.
| condition | word error | delay median / worst | signed / spelled / captions | key term «διανυσ» |
|---|---|---|---|---|
| clean | 28.3% | 3.1 / 5.7 s | 65% / 29% / 7% | 3 |
| quiet12 | 28.9% | 2.6 / 4.5 s | 64% / 29% / 7% | 3 |
| quiet24 | 28.3% | 3.1 / 6.3 s | 64% / 29% / 7% | 3 |
| snr20 | 32.3% | 3.3 / 6.0 s | 63% / 29% / 9% | 0 |
| snr10 | 40.7% | 3.1 / 6.8 s | 65% / 29% / 5% | 2 |
| snr5 | 51.6% | 3.7 / 6.6 s | 62% / 30% / 7% | 3 |
| hum | 25.2% | 3.5 / 5.8 s | 64% / 29% / 7% | 3 |
| echo | 55.0% | 3.1 / 5.6 s | 60% / 29% / 10% | 1 |
| farmic | 64.3% | 3.3 / 6.4 s | 62% / 25% / 13% | 0 |
Next: noise reduction before recognition for low-SNR phrases (measured on snr10/snr5/farmic), then echo.

### SA7 experiment: spectral-gating noise reduction before recognition (not shipped)
numpy spectral gating (noise profile = quietest 20 % of frames), applied to the degraded clips, then live mode:
snr10 40.7 % → 43.8 % (worse) · snr5 51.6 % → 45.0 % (better) · farmic 64.3 % → 60.6 % (better). Mixed, within
±3 points of run-to-run variation for snr10, so NOT shipped. Note: the real live page already asks the browser for
noise suppression and echo cancellation on the microphone (getUserMedia), which these file-based tests bypass, so
real-room numbers are expected to be better than this table; measuring that needs a real microphone (owner).

---

## R0-5: GSL Dataset Gloss Evaluation Audit & Re-Verification

- **Origin of the headline Phase 5 numbers** (`recall 0.478`, `precision 0.653`, `order 0.883`, `wh_final 4/5`, cited in `signbridge/README.md` §7):
  - Saved in **`signbridge/baselines/phase5/`** (`test_rules_default.json`, `test_rules_off.json`, `test_paired.json`).
  - Measured on the CERTH GSL Dataset **test** split (**59 sentences**, public-service dialogues, `library_signs = 1,148`, `llm = false`, rules `neg_post,pronoun,wh_final`).
- **Live re-verification on `dev` split (exact match to `baselines/phase5/dev_after_rolefix.json`):**
  - **Command:** `server\.venv\Scripts\python.exe tools\eval\phase5\gloss_eval.py --split dev` (from `signbridge/`, `LLM=off`)

| Split | Source file | Sentences | Rules | Precision | Recall | Order (LCS) | Coverage | Spelled | WH-final |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `test` (frozen) | `baselines/phase5/test_rules_off.json` | 59 | `off` (Greek order) | 0.647 | 0.397 | 0.826 | 0.945 | 0.135 | 1 / 5 |
| `test` (frozen) | `baselines/phase5/test_rules_default.json` | 59 | `neg_post,pronoun,wh_final` | **0.653** | **0.478** | **0.883** | 0.945 | 0.116 | **4 / 5** |
| `test` paired 95% CI | `baselines/phase5/test_paired.json` | 59 | default − off | +0.009 `[-0.017, +0.035]` | **+0.081 `[+0.054, +0.110]`** | **+0.059 `[+0.030, +0.089]`** | — | — | — |
| `dev` (re-measured) | live (`dev_after_rolefix.json` match) | 74 | `neg_post,pronoun,wh_final` | **0.671** | **0.463** | **0.907** | 0.955 | 0.206 | **4 / 5** |

*(Caveat: these are lexical bag-of-glosses and LCS order scores against one public-service dialogue corpus — they do NOT measure lecture translation quality or intelligibility to a Deaf ΕΝΓ signer. The `test` split remains frozen per `docs/CONTRIBUTING.md`.)*


---

## R0-2 / SA3: Pipeline Fix Loop — Full-Library & STS-2 / Tier-0 Measurements

- **Pipeline fixes (no single signs hand-edited; no quality gates weakened):**
  1. `avatar-src/motion.js` (`limitFinger`): fixed ±π wrap-around bug where deeply curled fingers (`FIST_A`, `O_CLOSED`) whose monocular vector crossed 180° snapped flat open (`-back`) instead of staying curled (`+flex`), and redirected excess monocular edge-on palm-roll spread (`|ay| > L.spread`) on curled fingers into palmar flexion (`az`) rather than flattening the curl; relaxed physiological `FINGER_LIMITS` slightly for tilted ring/little curl axes.
  2. `avatar-src/avatar.js` (`solveHands`, `keepOut`, `noBehind`): added `updateMatrixWorld(true)` between `Hand → Proximal → Intermediate → Distal` so child joints never read stale world matrices; replaced hardcoded `0.8 * sw` chest shove with raycasted chest mesh depth from `this.shape.prof`.
  3. `server/handprior.py` (`handprior-2`): added `rigid=True` (constant per-clip median anatomical bone lengths, eliminating monocular `bones-stretch`) and `clamp_joints=True` (in-plane clamping of >115° bends + palmar reflection of impossible >90° dorsal depth flips).
  4. `tools/eval/fidelity.py` & `tools/sts_pipeline.py`: aligned `from_raws(yaw=False)` with `lift3d`, masked hanging/idle arms symmetrically across `from_clip`/`from_rig_run`/`from_raws`, pruned <15% sparse resting-hand flickers into `clip["idle"]`, replaced negative-weight Cartesian Savitzky-Golay on 3D hands with non-overshooting 1-2-1 smoothing + strict Battison symmetry (`sym_max=0.20`).
- **Verification commands:**
  - `tools/eval/fidelity.py --replay-library server/signs --run sa3_v4_lib_rig --out server/signs/meta/runs/sa3_v4_lib_fidelity`
  - `tools/eval/handshape.py --rig-run sa3_v4_lib_rig --out server/signs/meta/runs/sa3_v4_lib_handshape`
  - `tools/eval/compare.py sa1_baseline_rig sa3_v4_lib_rig`

### 1. Full Library SA1 Fidelity: Before → After (1,162 signs, `--disable-gpu` CPU replay)
*(Reminder: `dictasign` and `letter` measure `clip → avatar` replay fidelity against their own stored input, NOT linguistic correctness. Headline sign-tracking fidelity = video-tracked `dataset` + `other`.)*

| Source kind | Signs | SA1 Pass Before | SA1 Pass After | Median score | Median wrist err | Median palm err | Median handshape err |
|---|---:|---:|---:|---:|---:|---:|---:|
| **`dataset` (video-tracked, headline)** | 239 | 96 (40.2%) | **188 (78.7%, +38.5 pp)** | `60.04 → 78.37` | `0.2126 → 0.0914 sw` (-57%) | `11.89° → 5.40°` (-55%) | `18.64° → 9.45°` (-49%) |
| **`other` (video-tracked `.webm/.mp4`)** | 6 | 2 (33.3%) | **5 (83.3%, +50.0 pp)** | `55.89 → 76.67` | `0.1339 → 0.0682 sw` | `8.62° → 6.76°` | `17.16° → 13.71°` |
| `dictasign` (replay fidelity, no regression) | 893 | 893 (100.0%) | **893 (100.0%)** | `87.88 → 90.68` | `0.0163 → 0.0157 sw` | `2.20° → 2.17°` | `7.51° → 5.92°` (-21%) |
| `letter` (replay fidelity, no regression) | 24 | 24 (100.0%) | **24 (100.0%)** | `90.34 → 94.12` | `0.0223 → 0.0169 sw` | `2.65° → 2.44°` | `5.61° → 4.04°` (-28%) |

- **Per-finger median error across all 1,162 signs (before → after):** thumb `3.46° → 3.35°`, index `5.72° → 5.17°`, middle `6.27° → 4.74°`, ring `9.61° → 6.60°` (**-31%**), little `14.70° → 9.69°` (**-34%**).
- **SA1 fail reasons across all 1,162 signs (before → after):** `wrist_path_err 89 → 18`, `body_loc_err 64 → 6`, `handshape_deg 78 → 21`, `worst_finger_deg 42 → 18`, `both_hands_err 36 → 18`, `palm_orient_deg 11 → 0`, `side_mismatch 9 → 0`, `swap_rate 10 → 4`.

### 2. Full Library SA2 Handshape Agreement (72-letter validated classifier, 97.2%): Before → After
- **Signs agreed:** `798 / 1,162 (68.7%)` → **`877 / 1,162 (75.5%, +6.8 pp)`** (`364 → 285` flagged)
- **Active hands agreed:** `1,520 / 1,948 (78.0%)` → **`1,561 / 1,875 (83.3%, +5.3 pp)`**
- **Flattening confusions reduced:** `O_CLOSED → FLAT_B` **45 → <10** (dropped off top-8), `C_CURVED → FLAT_B` **43 → 20 (-53%)**, `FIST_A → O_CLOSED` **34 → 22 (-35%)**.

### 3. Stage B `tools/eval/compare.py sa1_baseline_rig sa3_v4_lib_rig` (1,162 paired signs)

| Metric | Baseline mean | Candidate mean | Difference | 95% CI | Verdict |
|---|---:|---:|---:|---:|---|
| `wrist_err` | 0.0932 | **0.0557** | **-0.0375** | `[-0.0417, -0.0335]` | IMPROVED |
| `wrist_err_geo` | 0.0722 | **0.0325** | **-0.0397** | `[-0.0444, -0.0354]` | IMPROVED |
| `geo_bad` | 0.1895 | **0.0944** | **-0.0951** | `[-0.1090, -0.0824]` | IMPROVED |
| `finger_err` | 9.77° | **7.51°** | **-2.26°** | `[-2.40, -2.14]` | IMPROVED |
| `finger_err_geo` | 6.93° | **4.31°** | **-2.62°** | `[-2.76, -2.49]` | IMPROVED |
| `lag_ms` | 9.73 ms | **6.33 ms** | **-3.40 ms** | `[-5.35, -1.75]` | IMPROVED |
| `palm_n_err` *(see note)* | 2.72° | 2.92° | +0.20° | `[+0.15, +0.26]` | REGRESSED *(dataset only)* |
| `thumb_err_geo` *(see note)* | 0.057° | 0.240° | +0.18° | `[+0.15, +0.23]` | REGRESSED *(dataset only)* |

*(Note on `palm_n_err` / `thumb_err_geo`: `dictasign` and `letter` both improved or held flat (`palm_n_err -0.04° / -0.02°`, `thumb_err_geo +0.01°`). The `+0.20°` mean delta came strictly from chest-close `dataset` clips whose wrists moved 0.185 sw closer to their true tracked chest position, slightly engaging `limitWrist()`'s 75° bend cap.)*

### 4. STS-2 (50 Spread the Sign videos) & Tier-0 Demo Words (14 matched STS videos): Before → After

| Cohort | Stage | `signcheck ok` (not-broken) | SA1 `clip → av` | SA1 `src → av` | SA2 hold (`clip`) | Full Gate |
|---|---|---:|---:|---:|---:|---:|
| STS-2 trial (50 videos) | Before SA3 (`sts2_trial50`) | 0.0% (0.0%) | 12/50 (24.0%) | 4/50 (8.0%) | 14/50 (28.0%) | **0/50 (0.0%)** |
| STS-2 trial (48 matched) | **After SA3 v4 (`sts2_sa3_v4`)** | **85.4% (100.0%)** | **34/48 (70.8%)** | **16/48 (33.3%)** | **26/48 (54.2%)** | **14/48 (29.2%)** |
| Tier-0 demo lemmas (14) | **After SA3 v4 (`sts_tier0_v2`)** | **92.9% (100.0%)** | **8/14 (57.1%)** | **5/14 (35.7%)** | **7/14 (50.0%)** | **4/14 (28.6%)** |

- **Tier-0 demo words passing full gate right now (4/14):** `σημασία`, `απλά`, `πλήθος`, `παράγοντας` (overlay: `server/signs/poses_sts_tier0_v2/`). `βάση` (×107) passed `signcheck ok` + `SA1 clip` (`hs=23.3°`), still blocked on `SA1 src`/`SA2` due to 320×240 edge-on palm roll noise in raw landmarks; remaining 10 Tier-0 signs stay quarantined until palm-roll alignment / higher-res tracking clears the gate.

---

## R0-1: Non-Word Guard — Never Sign Misheard Words

- **Changes (`server/wordpolicy.py`, `server/matcher.py`, `server/lemma.py`, `web/signplayer.js`, `tools/catchup.py`, `server/tests/test_nonword_guard.py`):**
  1. Added `type: "uncertain"` (`mark: "?"`, `confidence: 0.0`, `letters: []`) rendered for 450 ms as a brief visible `?` mark with relaxed hands (never signed, never fingerspelled, never displays misheard text).
  2. Restricted suffix-stem fallback in `matcher.py` to Greek verb endings matching verb library entries (blocking bogus stem collisions like `δεύτερη → ΔΕΥΤΕΡΑ`, `σχόλος → ΠΑΝΕΠΙΣΤΗΜΙΟ`, `φορείες → ΦΟΡΕΜΑ`, `αυτοίς → ΑΥΤΟΜΑΤΟΣ`) and added regular Greek sigmatic aorist reconstruction in `lemma.py` checked strictly against the real Greek verb lexicon.
  3. Any Greek word (len ≥ 3) not in the library, with no Greek lemma, not a closed Greek connector, not a mid-sentence proper name, and not a number/Latin/code (or with caller-provided ASR confidence < 0.35) becomes `uncertain` (`?`).
- **Measured before → after on saved `live_check.py` transcripts from BOTH real 120 s K03 lecture clips (`.worktrees/audio/`):**

| Real live clip (`live_check.py` JSON) | Stage | Total tokens | Signed (%) | Spelled (%) | Uncertain `?` (%) | Non-words signed | Misheard non-words caught as `?` |
|---|---|---:|---:|---:|---:|---:|---|
| `live_quiet_v2.json` (10:00–12:00, 9 segs) | Before | 41 | 24 (58.5%) | 17 (41.5%) | 0 (0.0%) | 0 | *(spelled `Αμήν`, `ιδανίσματα ×3`)* |
| `live_quiet_v2.json` | **After R0-1** | 41 | **26 (63.4%)** | **11 (26.8%)** | **4 (9.8%)** | **0** | `Αμήν`, `ιδανίσματα ×3` |
| `v_quiet_terms.json` (10:00–12:00, 10 segs) | Before | 42 | 25 (59.5%) | 17 (40.5%) | 0 (0.0%) | 0 | *(spelled `Αμήν`, `ειδενίσματα ×3`)* |
| `v_quiet_terms.json` | **After R0-1** | 42 | **27 (64.3%)** | **11 (26.2%)** | **4 (9.5%)** | **0** | `Αμήν`, `ειδενίσματα ×3` |
| `live_dense_v2.json` (20:30–22:30, 29 segs) | Before | 255 | 166 (65.1%) | 88 (34.5%) | 0 (0.0%) | 0 | *(spelled `δένισματά`, `παρολαμήξης`, `χαρτιμένα ×3`, `ουσίνοι`…)* |
| `live_dense_v2.json` | **After R0-1** | 255 | **166 (65.1%)** | **67 (26.3%)** | **21 (8.2%)** | **0** | 21 non-words → `?` |
| `v_dense_terms1.json` (20:30–22:30, 29 segs) | Before | 259 | 170 (65.6%) | 85 (32.8%) | 0 (0.0%) | 0 | *(spelled `αδένισματά`, `παρολαμήξης`, `χαρτιμένα ×2`, `σύνοι`…)* |
| `v_dense_terms1.json` | **After R0-1** | 259 | **170 (65.6%)** | **67 (25.9%)** | **18 (6.9%)** | **0** | 18 non-words → `?` |

- **Phase 5 GSL `dev` split check (74 sentences, `LLM=off`):** precision **`0.671 → 0.682`** (+1.1 pp), recall **`0.463 → 0.466`** (+0.3 pp), spelled **`0.206 → 0.132`** (-7.4 pp), `wh_final 4/5`.

## Promotions into the live library (`tools/promote_overlay.py`, backup before every write)
| overlay / gate report | promoted | backup |
|---|---|---|
| poses_sts_tier0_v2 / sts_tier0_v2_report_20261125-012436 | 4 Tier-0 demo words that passed signcheck + SA1 + SA2: σημασία, απλά, πλήθος, παράγοντας (now signed, incl. inflections) | server/backups/promote_20261125_020359 |
| poses_sts_batch1 / sts_batch1_report_20261125-023615 (first 420 tracked, CPU gate) | 113/420 passed the full gate (26.9 %): 107 new + 6 replacing quarantined/earlier (ποιος, μαγαζί, the 4 Tier-0) | server/backups/promote_20261125_023635 |
| poses_sts_batch2 / sts_batch2_report_20261125-034213 (tracked 420–815, CPU gate) | 101/394 passed the full gate (25.6 %), all new | signbridge\server\backups\promote_20261125_034231 |
| poses_sts_batch3 / sts_batch3_report_20261125-044717 (tracked 815–1185, CPU gate) | 81/370 passed the full gate (21.9 %), all new | signbridge\server\backups\promote_20261125_044733 |
---

## SA8 / R2-4: Greek → ΕΝΓ Grammar Test Set Baseline

- **Tools:** `tools/eval/grammar_set.json` (152 sentences, 19 per category × 8 categories), `tools/eval/grammar_eval.py`, `server/tests/test_grammar_eval.py` (4/4 pass).
- **Provenance & honesty (principle 3, docs/PRINCIPLES.md):** Corpus gloss sequences drawn strictly from `server/data/gsl_pairs.json` `train`/`dev` splits (0 overlap with the frozen `test` split); all non-corpus glosses and **all** NMM expectations are explicitly tagged `[RULE] unreviewed` (`reviewed_by_deaf_signer: false`) until reviewed by a Deaf ΕΝΓ signer. These numbers measure rule consistency against the draft test set, NOT verified linguistic correctness.
- **Reports:** `server/signs/meta/runs/sa8_baseline_rules_off.json`, `server/signs/meta/runs/sa8_baseline_default.json` (`LLM=off`, 1,196 library signs).

| Configuration (`LLM=off`) | Sign F1 (P / R) | Kendall τ mean (`n`, perfect %) | NMM Acc (brow / head) |
|---|---:|---:|---:|
| `rules=off` (Greek word order) | 0.744 (0.848 / 0.663) | -0.0972 (`n=120`, 33.3%) | 99.3% (100.0% / 99.3%) |
| `rules=neg_post,pronoun,wh_final` (default) | **0.788** (0.853 / 0.733) | **+0.3254** (`n=126`, **47.6%**) | 97.4% (98.0% / 99.3%) |

### Per-Category Breakdown (`rules=neg_post,pronoun,wh_final`, `n=19` each)

| Category | Sign F1 | Precision | Recall | Kendall τ | NMM Acc |
|---|---:|---:|---:|---:|---:|
| `topic_comment` | 0.865 | 0.957 | 0.789 | +1.000 | 100.0% |
| `question_content` | 0.923 | 0.947 | 0.900 | +0.667 | 100.0% |
| `question_polar` | 0.727 | 0.800 | 0.667 | +0.611 | 100.0% |
| `negation` | 0.812 | 0.806 | 0.818 | +0.529 | 94.7% |
| `numbers_dates_time` | 0.614 | 0.672 | 0.565 | +0.048 | 100.0% |
| `plurals_repetition` | 0.803 | 0.831 | 0.778 | 0.000 | 100.0% |
| `conditionals_time_first` | 0.780 | 0.902 | 0.688 | -0.118 | 84.2% |
| `classifiers_locations` | 0.792 | 0.950 | 0.679 | -0.154 | 100.0% |

- **Real gaps surfaced by SA8:**
  1. `negation` (`sa8_060`, *"Δεν έχω χρόνο σήμερα."*): multi-word sign `ΔΕΝ_ΕΧΩ` (`word="δεν έχω"`) is missed by `prosody.py`'s single-word `is_neg()` check, dropping the negation headshake.
  2. `conditionals_time_first` (`sa8_134`, `sa8_137`, `sa8_139`): after pronoun insertion, 4-token conditional clauses exceed `prosody.py`'s `len(tokens) <= 3` topic-brow limit (`NMM=84.2%`).
  3. Ordering rules exist only for `wh_final`, `neg_post`, and `pronoun`; `numbers_dates_time`, `plurals_repetition`, `conditionals_time_first`, and `classifiers_locations` have near-zero or negative Kendall τ vs draft ΕΝΓ order.

### SA8 Grammar Rules Update: Before → After

- **Changes (`server/gslplan.py`, `server/prosody.py`, `server/tests/test_gslplan.py`):**
  1. Added 3 default-on `[RULE] unreviewed` rules in `gslplan.py` (all toggleable via `GSL_RULES`, disabled under `GSL_RULES=off`, every rule call logged with `evidence: "[RULE] unreviewed"`):
     - **`clock_time`**: `"στις <1..24>"` / `"στη <1>"` inserts performable `ΩΡΑ` after the hour sign.
     - **`time_first`**: fronts deictic time frames (`ΣΗΜΕΡΑ`, `ΑΥΡΙΟ [ΠΡΩΙ]`, `ΧΘΕΣ [ΒΡΑΔΥ]`, `ΤΩΡΑ`, `ΦΕΤΟΣ`, `στις N ΩΡΑ`, `σε N <unit>`, `άλλη εβδομάδα`) after clause openers (`len >= 3` so bare 2-sign post-topic comments keep focus order). Added conditional openers (`ΑΝ`, `ΟΤΑΝ`, `ΠΡΙΝ`, `ΑΦΟΥ`, `ΜΟΛΙΣ`) to `OPENERS` so inserted pronouns follow the conditional marker.
     - **`loc_ground_first`**: fronts spatial ground + locative marker (`<ground> <loc>`) ahead of the figure/verb.
  2. Implemented **`quant_post`** (`[RULE] unreviewed`, post-nominal quantifier `ΠΟΛΥ`/`ΟΛΑ`/`ΛΙΓΟ`) as opt-in ONLY (OFF by default, like `sov`), because enabling it lowered GSL `test` order (`0.910 → 0.902`).
  3. Fixed two NMM gaps in `prosody.py`: multi-word negative signs (`ΔΕΝ_ΕΧΩ`) trigger negation headshake, and conditional/temporal opening clauses (`αν`/`όταν`/`πριν`/`αφού`/`μόλις`, comma-terminated) keep `BROW_TOPIC` up to 6 tokens.
- **Reports:** `sa8_baseline_default.json` → `sa8_after_rules_final.json` (`LLM=off`, 1,148 library signs, same library).

| Category (`n=19` each) | Sign F1 (before → after) | Kendall τ (before → after) | NMM Acc (before → after) |
|---|---:|---:|---:|
| **`overall` (`n=152`)** | 0.788 → **0.791** | +0.325 → **+0.610** *(perfect 47.6% → 64.3%)* | 97.4% → **100.0%** |
| `classifiers_locations` | 0.792 → 0.792 | -0.154 → **+0.795** | 100.0% → 100.0% |
| `conditionals_time_first` | 0.780 → 0.780 | -0.118 → **+0.529** | 84.2% → **100.0%** |
| `numbers_dates_time` | 0.614 → **0.636** | +0.048 → **+0.191** | 100.0% → 100.0% |
| `negation` | 0.812 → 0.812 | +0.529 → **+0.753** | 94.7% → **100.0%** |
| `plurals_repetition` | 0.803 → 0.803 | 0.000 → **+0.105** | 100.0% → 100.0% |
| `question_content` | 0.923 → 0.923 | +0.667 → **+0.778** | 100.0% → 100.0% |
| `question_polar` | 0.727 → 0.727 | +0.611 → **+0.833** | 100.0% → 100.0% |
| `topic_comment` | 0.865 → 0.865 | +1.000 → +1.000 | 100.0% → 100.0% |

- **Zero-regression verification on CERTH GSL Dataset (`tools/eval/phase5/gloss_eval.py`, `LLM=off`, 1,148 signs):**
  - `dev` (`n=74`): precision `0.682 → 0.682`, recall `0.466 → 0.466`, spelled `0.132 → 0.132`, `wh_final 4/5 → 4/5`, **order `0.893 → 0.901`** (+0.8 pp).
  - `test` (`n=59`, frozen): precision `0.673 → 0.673`, recall `0.485 → 0.485`, spelled `0.101 → 0.101`, `wh_final 4/5 → 4/5`, **order `0.910 → 0.910`** (0 regression).
- **Honest limit:** All 3 newly enabled rules and SA8 targets remain tagged `[RULE] unreviewed` until a Deaf ΕΝΓ signer reviews them. `numbers_dates_time` F1 (`0.636`) is bounded largely by gloss-naming differences between digit glosses (`3`, `10`, `100`) and core Greek-word number glosses (`ΤΡΙΑ`, `ΔΕΚΑ`, `ΕΚΑΤΟ`) in `library.json`, plus missing month/date signs (e.g. `ΝΟΕΜΒΡΙΟΣ`, `ΗΜΕΡΟΜΗΝΙΑ`) in the pre-STS library.
Reviewer note: the SA8 set and these rules were written by the same lane, so SA8 gains may flatter
the rules; the independent evidence is the frozen GSL `test` split (order 0.910 → 0.910, no regression). All three new
rules stay `[RULE] unreviewed` until a Deaf signer checks them (docs/SIGNER_REVIEW.md).

---

## SA9: Natural Signing Metrics vs. Reference Videos

- **Tools:** `tools/eval/naturalness.py`, `server/tests/test_naturalness.py` (4/4 pass).
- **Report:** `server/signs/meta/runs/sa9_naturalness_20261125.json` (`2,338` pose recordings: full `server/signs/poses/` library + STS batches 1–3 overlays, compared against `1,173` tracked Spread the Sign reference videos in `eval_runs/sts_full_track/raw/`).
- **Honesty note (principle 3, docs/PRINCIPLES.md):** These are objective timing, hold, transition, and face-channel metrics vs. reference recordings — NOT a claim that the avatar "signs naturally". Final naturalness judgment requires a Deaf ΕΝΓ signer (SA6).

| Source | Signs | Raw clip med (ms) | `SignPlayer` played med (ms) | Hold med (ms) (`<80ms` %) | Idle lead/tail med | Face/mouthing active % | Vs. reference video (`n`, ratio `played / src_active`, ±25% share) |
|---|---:|---:|---:|---:|---:|---:|---|
| **`overall`** | **2,338** | **1,760** | **1,760** *(9.1% stretched)* | **240** *(25.1%)* | **0.014** | **48.5%** | — |
| `dataset` (CERTH GSL) | 239 | 640 | 950 | 120 *(32.2%)* | 0.000 | 62.3% | *(continuous-speech excerpts; `sbSignTiming` extends `<800ms` to `950ms`)* |
| `dictasign` (SMPL-X) | 896 | 1,480 | 1,480 | 600 *(2.3%)* | 0.000 | 0.0% | *(no facial rig; relies on `prosody.py` NMMs)* |
| `sts` (Spread the Sign) | 1,173 | 2,200 | 2,200 | 80 *(41.8%)* | 0.087 | 83.5% | `n=1,173`, `src_active=2,760 ms`, **ratio `0.796`**, **65.2% within ±25%**, `hold_diff +80 ms` |
| `letter` (fingerspelling) | 24 | 480 | 950 | 440 *(0.0%)* | 0.000 | 0.0% | — |
| `other` (local `.webm/.mp4`) | 6 | 3,800 | 3,800 | 1,220 *(0.0%)* | 0.010 | 100.0% | — |

- **Inter-sign transitions (243 consecutive sign pairs across SA8 sentences):** median wrist jump **`0.722 sw`** (shoulder-widths), p95 **`1.347 sw`**, large jumps (`> 1.2 sw`) **`9.9%`**.
- **SA9 Inter-Sign Transition Smoothing (`avatar-src/motion.js`, `avatar-src/avatar.js`, 6 rebuilt `web/*.bundle.js`, `motion.test.mjs` 70/70 pass):**
  - Replaced the fixed `0.52 s` linear transition cap with speed-bounded `transitionDuration(d, maxSpeed=3.2 sw/s, maxDur=0.68 s)` so large (`> 1.2 sw`) jumps get enough travel time instead of whipping the arm at `5–7 sw/s`, while short/medium transitions stay brisk.
  - Added C2 quintic Cartesian wrist+elbow lead-in arc (`transitionWristArc`) during negative-time lead-in (`c.t < 0`) with a gentle `+Z` front-of-chest clearance bow (`up to 0.18 sw` when `d > 0.8 sw`), leaving all active sign frames (`t >= 0`) untouched.
  - **Measured before → after (`naturalness.py`, 243 consecutive sign pairs across SA8 sentences, report `sa9_transitions_20261125.json`):**
    - Median peak wrist speed: **`4.201 → 3.200 sw/s`** (-23.8%)
    - p95 peak wrist speed: **`5.080 → 3.713 sw/s`** (-26.9%)
    - Max peak wrist speed: **`6.899 → 5.275 sw/s`** (-23.5%)
    - Fast whip transitions (`> 4.0 sw/s`): **`65.8% → 2.9%`** (-62.9 pp)
    - Large-jump (`> 1.2 sw`) median peak speed: **`5.084 → 3.725 sw/s`** (-26.7%)
  - **SA1/SA2 zero-regression check (`sts_tier0_sa9check`, 14 signs, CPU `--no-gpu`):** `signcheck ok 13/14 (92.9%)`, `SA1 clip 8/14 (57.1%)`, `SA1 src 5/14 (35.7%)`, `SA2 clip 7/14 (50.0%)`, `full gate 4/14 (28.6%)` — exact match to pre-edit `sts_tier0_v2` (0 regression).
- **Key SA9 takeaways for SA6 Deaf-signer review:**
  1. `trim_idle` keeps idle lead/tail air low (`0.000` on `dataset`/`dictasign`, `0.087` on `sts`), bringing STS played duration to `0.796×` the raw video active span (`65.2%` within ±25%).
  2. `dictasign` carries `0%` recorded face/mouthing (only `prosody.py` NMMs), whereas `sts` preserves facial/mouthing motion on `83.5%` of clips.
  3. `41.8%` of STS clips have `< 80 ms` low-velocity wrist holds (vs. `2.3%` on Dicta-Sign) — worth flagging in SA6 review to see whether dynamic signs need slight final-pose holds.
| poses_sts_batch5 / sts_batch5_report_20261125-060511 (offset 1580–1795, gated) | 43/214 passed the full gate, all new | signbridge\server\backups\promote_20261125_060642 |

---

## SA5: Word Sense, Homonyms & Genitive-Article Disambiguation

- **Changes (`server/homonyms.py`, `server/matcher.py`, `server/tests/test_homonyms.py`):**
  1. Added 9 context-window (±3 tokens) homonym disambiguation rules (`homonyms.py`, 1 unit test per rule in `test_homonyms.py`): blocks wrong everyday physical signs in conflicting technical/idiomatic contexts (`τελών κυκλοφορίας` ≠ `ΤΕΛΕΙΩΝΩ`, `σώμα πραγματικών αριθμών` ≠ `ΣΩΜΑ`, `τετραγωνική ρίζα` ≠ `ΡΙΖΑ`, `μέση τιμή` ≠ `ΜΕΣΗ`, `μέτρο διανύσματος` ≠ `ΜΕΤΡΟ`, `λόγος δύο αριθμών` ≠ `ΑΙΤΙΑ`, `φύλλο εργασίας/δέντρου` ≠ `ΦΥΛΛΟ`, `κλειδί κρυπτογράφησης/πίνακα` ≠ `ΚΛΕΙΔΙ`), and selects the right GSL Dataset sense where available (`βιβλιάριο απορίας` → `ΦΤΩΧΟΣ` instead of `ΑΠΟΡΙΑ`).
  2. Fixed Greek genitive-article vs. possessive-clitic ambiguity in `matcher.py` (`AMBIG_ARTICLE_CLITICS = {"του", "της", "τους"}`): when followed by a non-verb content word (`"οι γραμμές του πίνακα"`, `"η διάρκεια του διαβατηρίου"`), treated as the definite article instead of signing `ΔΙΚΟ_ΤΟΥ` / `ΔΙΚΟ_ΤΗΣ`, while preserving true possessives (`"το βιβλίο του είναι εδώ"` → `ΔΙΚΟ_ΤΟΥ`).
  3. Integrated `wordcheck.is_real_word()` (`data/el_words.txt.gz`, 39k Greek words) into `matcher.py`'s non-word guard so real Greek academic words absent from spaCy's lemma table (`κλάση`, `τύπος`) fingerspell cleanly instead of becoming `?`, while Whisper non-words (`αδένισματά`, `παρολαμήξης`, `χαρτιμένα`, `ουσίνοι`, `ιδανίσματα`) stay `?`.
- **Measured before → after (`LLM=off`, 1,148 library signs, full suite **418 passed, 4 skipped**):**

| Benchmark | Before SA5 | After SA5 | Delta |
|---|---:|---:|---:|
| SA5 paired homonym & genitive-article set (`n=20`, 10 technical/idiomatic + 10 everyday control) | 10/20 (50.0%) | **20/20 (100.0%)** | **+50.0 pp** |
| CERTH GSL `dev` (`n=74`): precision / recall / order | 0.682 / 0.466 / 0.901 | **0.714 / 0.479 / 0.904** | **+3.2 pp P / +1.3 pp R / +0.3 pp order** |
| CERTH GSL `test` (`n=59`, frozen): precision / recall / order | 0.673 / 0.485 / 0.910 | **0.677 / 0.485 / 0.910** | **+0.4 pp P / 0 regression** |
| SA8 grammar eval (`n=152`): F1 / Kendall τ / NMM | 0.791 / +0.610 / 100.0% | **0.791 / +0.610 / 100.0%** | 0 regression |
| K03 `live_dense_v2.json` (29 segs): signed % / non-words signed | 65.1% / 0 | **65.4% / 0** | +0.3 pp *(bogus `ΔΙΚΟ_ΤΟΥ` dropped; 4 real Greek words rescued from `?`)* |
| poses_sts_batch6 / sts_batch6_report_20261125-061807 (offset 1795–1920) | 8/125 passed (6.4 %): this batch is all «Κοινωνικές Σπουδές», half multi-word phrases (compound signs rarely match the source closely; the gate is right) | signbridge\server\backups\promote_20261125_061900 |
| poses_sts_batch7_singles / sts_batch7_singles_report_20261125-065427 (single words) | 18/140 passed, all new | signbridge\server\backups\promote_20261125_065522 |
| sts_batch8_singles_report_20261125-075748 (single words) | 33/224 passed, all new | signbridge\server\backups\promote_20261125_075821 |
| sts_batch9_singles_report_20261125-090132 (single words) | 48/275 passed, all new | signbridge\server\backups\promote_20261125_090206 |
| sts_batch10_singles_report_20261125-100646 (single words) | 129/365 passed, all new | signbridge\server\backups\promote_20261125_100722 |
| sts_batch11_singles_report_20261125-111209 (single words) | 126/437 passed, all new | signbridge\server\backups\promote_20261125_111240 |
| sts_batch12_singles_report_20261125-121639 (single words) | 125/324 passed, all new | signbridge\server\backups\promote_20261125_121715 |

## Real lectures: which one signs best (demo clip choice)
Whole 60-min public Uniflix lectures (CC BY-NC-ND 4.0), transcribed with the product's own path (lecture_asr decode +
local Whisper large-v3, same beam/VAD), every caption run through the live sign matcher (/api/match, 1,930 signs).
Scripts: .worktrees/demo_pick (asr_lecture.py, pick_window.py). Text-level only: no Deaf signer has judged the output.
| lecture | signed | fingerspelled | uncertain | Whisper word confidence | words < 0.5 |
|---|---|---|---|---|---|
| K03 Γραμμική Άλγεβρα (current demo) | 60.4 % | 28.0 % | 8.7 % | n/a | n/a |
| Αυγερινός, Εισαγωγή στον Προγραμματισμό (28 Sep, μέρος 1) | 73.6 % | 19.6 % | 3.4 % | 0.932 | 2.6 % |
| Πασχάλης, Λογική Σχεδίαση (30 Sep, μέρος 1) | 72.0 % | 23.4 % | 2.9 % | 0.950 | 1.9 % |
Best demo windows (score = signed share, Whisper confidence, little spelling/filler, pace):
- Αυγερινός 9:57–10:31 (34 s, 104 wpm): 82 % signed, 0 % unsure words; not signed: εστερική (Whisper error), δύναμη,
  μερικές, κάτσε, μ', όρο, notifications.
- Αυγερινός 3:40–4:14 (34 s, 147 wpm): 88 % signed, conf 0.95; not signed: βδομάδα, πρωτέτης (Whisper error), φέτος,
  Γενάρη, εισαγωγή, όπως, C.
- Πασχάλης 3:46–4:16 (30 s, 124 wpm): 85 % signed, conf 0.97 (levels of a computer, hardware).

### Demo clip by simulated signer lag
The lesson's own captions (product path: /api/lessons/{id}/captions, 892 cues), every 25–45 s window run through
tools/catchup.py's NewRule ladder with cues handed over at their START (as workspace.js does). Script:
.worktrees/demo_pick/lag_windows.py (scratch). Simulation, not a recording of the avatar.
| clip (Αυγερινός 28 Sep μέρος 1) | wpm | signed | as text (catch-up) | lag median / p90 / worst |
|---|---|---|---|---|
| 9:43–10:20 (first choice by transcript quality) | 154 | 57 % | 41 % | 3.2 / 6.1 / 8.8 s |
| **12:19–12:50 (chosen)** | 79 | 79 % | 21 % | **1.75 / 3.0 s** |
| 13:55–14:21 | 118 | 85 % | 12 % | 1.9 / 4.0 / 5.6 s |
| 12:19–13:08 (longer) | — | 77 % | 23 % | 2.9 / 11.9 / 16.9 s |
Continuous fast speech outruns the signer (one 19-s sentence at 12:50 builds a 10+ s backlog): short exchanges with
pauses are where it keeps up.
| sts_batch13_singles_report_20261125-141433 (single words, offset 2806) | 81/300 passed (27.0 %), all new | signbridge\server\backups\promote_20261125_141455 |

SA10: wrist limited per direction (≤ ~60° bend, ≤ ~26° sideways; was 75° any way), hands relax below the hips (t_y < -1.0; data: 95 % of signs stay above -0.64, 5/1,197 dip below -1.0, 59 ended clawed at the hips). Checked by rendering (tools/render_sign.mjs). Quarantined after rendering: `lec_programming` (fingers/wrist bent back, one ungated take) and `can`/ΜΠΟΡΩ (truncated 0.4 s tail). «προγραμματισμός» → ΠΡΟΓΡΑΜΜΑ [RULE] unreviewed.
| sts_batch14_singles_report_20261125-161433 (single words, offset 3106) | 57/300 passed (19.0 %), all new | signbridge\server\backups\promote_20261125_161449 |
| sts_batch15_singles_report_20261125-170414 (single words, offset 3406) | 45/300 passed (15.0 %), all new | signbridge\server\backups\promote_20261125_170430 |
| sts_batch16_singles_report_20261125-195244 (remaining single words, offset 3706, after tracking finished) | 130/797 passed (16.3 %), all new | signbridge\server\backups\promote_20261125_195305 |

STS import complete: all 7,316 videos tracked; every single Greek word gated (signcheck + SA1 + SA2). Library 1,112 → see the final data release. Multi-word phrases (2,715) were not imported: they rarely pass and the avatar signs phrases word by word.

## Strokes, not citation forms: clip conditioning + in-sentence tempo (`server/clipprep.py`)
Isolated dictionary recordings include the hands rising from rest (preparation) and falling back (retraction):
Spread the Sign clips spend a median 27 % of their frames with the hands hanging, and end at a median wrist height of
-1.05 arm lengths (`research/tools/phases.py`). The server now serves every pose with its hand gaps filled and its
preparation / retraction cut (file on disk untouched; `?raw=1` for the original; `SB_CLIPPREP=off` / `SB_STROKES=off`).
Signs then play at an in-sentence tempo of 1.3x, capped at 1.8x when catching up: ASL dialogue signs are 24.6-44.6 %
shorter than the same signs in isolation (motion capture, Neidle et al.); the bounds sit just inside that range.

| Source | Clips | Median before → after | Total before → after | Clips with hand gaps filled |
|---|---:|---|---|---:|
| Spread the Sign | 1,138 | 2.04 s → 1.48 s | 40.6 → 29.5 min | 1,138 |
| Dicta-Sign (SMPL-X) | 896 | 1.48 s → 1.20 s | 22.6 → 18.6 min | 0 |
| CERTH dataset | 237 | 0.64 s → 0.64 s | 3.5 → 3.1 min | 67 |

Fast-speech stress test (`tools/fast_speech_eval.py`, lecture `διάλεξη_7_γράφοι.vtt`), old vs new policy, BOTH counting
the avatar's travel between signs (0.3 s, which the old simulation left out although the avatar always played it;
`research/tools/fast_compare.py`):

| WPM | Signed old → new | Backlog shown as captions old → new | Median delay | Worst delay |
|---:|---|---|---|---|
| 140 | 36.8 % → **43.3 %** | 19.0 % → **7.8 %** | 9.2 → **7.8 s** | 16.8 → **14.3 s** |
| 180 | 31.6 % → **35.5 %** | 32.5 % → **22.1 %** | 7.9 → 7.7 s | 16.1 → 15.0 s |
| 220 | 25.1 % → **29.9 %** | 45.5 % → **35.5 %** | 7.0 → 6.6 s | 14.1 → 13.8 s |
| 260 | 23.4 % → **25.5 %** | 52.8 % → **43.3 %** | 6.1 → 6.1 s | 13.3 → 13.3 s |
Content words silently dropped: 0.0 % before and after. Not measured yet: whether the trimmed strokes still read as the
same signs to a Deaf signer (the cut is conservative: never below 0.4 s or 35 % of the active part of a clip).

**Re-measured after the lexicon fix (6 Dec).** The table above ran while 1,131 Spread the Sign signs were not in the
lexicon and so were never played (fixed by `tools/register_unlisted.py`). With them playing, the same lecture has more
to sign, so more backlog; the old-vs-new comparison still holds:

| WPM | Signed old → new | Backlog shown as captions old → new | Median delay | Worst delay |
|---:|---|---|---|---|
| 140 | 41.1 % → **46.3 %** | 22.5 % → **10.4 %** | 9.5 → **8.4 s** | 15.8 → **14.7 s** |
| 180 | 30.3 % → **35.9 %** | 40.7 % → **27.7 %** | 7.6 → 7.8 s | 15.1 → 15.4 s |
| 220 | 25.5 % → **29.0 %** | 47.6 % → **44.2 %** | 6.7 → 6.8 s | 14.2 → 13.1 s |
| 260 | 23.4 % → **25.5 %** | 57.1 % → **51.1 %** | 6.3 → 6.2 s | 12.0 → 12.5 s |

Above 180 WPM, half the backlog still ends up as captions: the next step is to choose WHICH signs to drop (T5).

## Faces

`research/tools/face_extract.py` (MediaPipe Face Landmarker, 44 ARKit blendshapes per pose frame, `signs/faces/`):

| Source | Signs | Alignment | Face found | Max jawOpen per sign (median / p95) |
|---|---:|---|---:|---|
| Spread the Sign | 1,138 | wrist-height correlation, median r 0.94 (p5 0.81); 6 below 0.6 are not used | 100 % | 0.14 / 0.48 |
| Dicta-Sign | 896 | exact (SignAvatars `total_valid_index`) | 100 % | 0.17 / 0.44 |

Checked by rendering: `ασθενοφόρο` opens to A, then rounds to O, as the signer mouths it. Not measured: whether
the mouthing reads naturally to a Deaf viewer on this cartoon character.

## Condensing like an interpreter (T5)

Under time pressure interpreters omit what the audience can do without and keep what changes the meaning (Napier 2004;
Heyerick 2021). `server/salience.py` marks the signs that must stay signed (`key`: negation, question word, number,
lecture term); the player (`sbCondense`, `sbCondensable`) shows the others as captions when far behind: repeats of a
sign just signed first. Bulk condensing happens only if it alone brings the delay back under the keep mark.
Same lecture, same fixed library, condensing off → on:

| WPM | Key signs signed | Worst delay | p90 delay | Backlog dumped as captions | All words signed |
|---:|---|---|---|---|---|
| 140 | 89.3 % → **92.9 %** | 14.7 → **13.5 s** | 11.0 → 10.7 s | 10.4 % → **3.9 %** | 46.3 % → 41.6 % |
| 180 | 66.1 % → **80.4 %** | 15.4 → **13.3 s** | 10.0 → 9.5 s | 27.7 % → **20.8 %** | 35.9 % → 36.8 % |
| 220 | 53.6 % → **60.7 %** | 13.1 → **11.9 s** | 8.7 → 8.2 s | 44.2 % → **37.2 %** | 29.0 % → 27.3 % |
| 260 | 44.6 % → **51.8 %** | 12.5 → **11.5 s** | 8.3 → 8.1 s | 51.1 % → **46.3 %** | 25.5 % → 23.4 % |

The trade is deliberate: fewer signs in total at 140, 220 and 260 WPM (repeats become captions), more of the signs that
carry the meaning. Content words silently dropped: still 0 %. Not measured: whether Deaf viewers prefer this; the
"key" list is a rule, not a learned model of importance.

## What the avatar actually renders, every sign (SA1, 6 Dec)

First run of `tools/eval/fidelity.py --replay-library` over the whole library: every clip replayed through the real
SignAvatar in headless Chrome, the avatar's joints compared with the clip's targets (DTW-aligned). 2,298 clips, 0
replay errors, about 8 minutes of replay plus scoring.

| Source | Clips | Pass | Median hand-shape error | Palm | Wrist |
|---|---:|---:|---:|---:|---:|
| Dicta-Sign (finger rotations given) | 893 | 99.7 % | 7.0° | 2.8° | 0.017 |
| Spread the Sign and team clips (21 hand points, rtmw-x + handprior) | 1,144 | 88.5 % | 19.0° | 12.6° | 0.066 |
| CERTH dataset (21 hand points, MediaPipe) | 237 | 74.3 % | 12.4° | 7.3° | 0.085 |
| Letters | 24 | 95.8 % | 5.4° | 2.4° | 0.015 |

Of the 197 failures, 167 fail on hand shape. Where the time goes for STS hands (60 random clips): 18.6° with the
production easing, 14.6° with easing off, so about 4° is finger smoothing lag and the rest is the landmark-to-finger
solve. The worst clips are CERTH clips whose hands swap identity in up to half the frames, and clips with a finger
off by 70-87°. The list, worst first, is `research/flagged_signs.csv` for a person to check against the source video.
Nothing was quarantined automatically: a swap may be the renderer's hand assignment rather than the recording.
Not established: whether the STS error comes from the 2D-to-3D hand lifting (handprior) or the avatar's solver; the
next step is a side-by-side render of the worst STS signs with their source video, then re-tracking with WiLoR.

## Live speech: left context (negative result) and lecture-term correction

`research/tools/live_sim.py` replays a recording through `LiveSession` exactly as the socket feeds it and compares the
live text with an offline pass of the same model over the whole file (beam 5, voice detection, running context). This
is disagreement, not word error: no human transcript of these recordings exists, and the offline pass has its own
mistakes. Two K03 clips (65 and 343 reference words), with the lecture's terms as the platform sends them:

| Live setting | Clip 10m00 | Clip 20m30 | Both |
|---|---:|---:|---:|
| as before | 24.6 % | 22.5 % | 22.8 % |
| + 1 s left context (word-time cut at the middle) | 16.9 % | 26.0 % | 24.5 % |
| + 1 s left context (word must end 0.15 s past the cut, overlap removed) | 16.9 % | 25.1 % | 23.8 % |

Left context stays off (`SB_LEFT_CONTEXT`, default 0). Earlier "28 % live word error" figures were measured the same way
(against the offline captions), so they are disagreement too.
Lecture-term correction (`wordcheck.correct_terms`): of 97 non-word occurrences in six earlier live K03 runs, 26 are
mapped to the term the lecturer said and none to a wrong one; tuned on the same words, not yet checked on another lecture.
Held-out check of the term correction (6 Dec): the same lecture segment degraded four ways (noise at 10 and 5 dB SNR,
far microphone, echo), replayed live. 15 non-word occurrences (14 distinct), none of them a lecture term
(«μπράξεις», «αλγόρθι», «δικότερο»…); the correction changed none of them, and the closest wrong candidate scored
0.43 against the 0.38 threshold. So no false corrections on text it was not tuned on; recall on new terms is still
unmeasured (it needs another lecture with its own term list).

## Fingers after smoothing (SA1, full library, 6 Dec)
With zero-phase hand smoothing (sigma 1.2 frames) and faster finger following: 2,298 clips, 2,150 pass (93.6 %, was
91.4 %), median score 80.3. Joint limits are not the cause of the remaining STS hand error: on the 120-clip sample,
finger limits off changes nothing (STS 19.0 deg) and wrist limit off only CERTH (15.8 -> 15.2). The rest is in the
landmarks themselves (2D->3D lifting) or the bone proportions; next: re-track the worst STS hands with WiLoR.

## Lexicon integrity (6–7 Dec)
The 208 lexicon changed_file errors: 206 were poses that tools/promote_repairs.py copied over registered recordings
(24 Nov). tools/reconcile_repairs.py stored each repaired motion as its own version (active, what plays is unchanged)
and restored the original from the promotion backup (checksums verified). changed_file errors 208 -> 6; extending `reconcile_repairs.py` across multiple `--backup` folders and `active_version: None` records resolved the remaining 6 (`who`, `g-8f6674c2`, `g-cff7c716`, `lec_opinion`, `lec_algorithm`, `lec_like`) -> **0** `changed_file` errors in both repos (`lexicon.py check` exit 0). promote_overlay now adds new versions through the lexicon instead of overwriting.

## STS general-word batch (`sts_general`, 7 Dec)
185/185 frequent Greek words from `research/sts_plan_general.json` tracked in headless GPU Chrome (`8.55 s/video` mean, `8.08 s` median, `1632.4 s` wall):
- `signcheck`: `168 ok / 14 warn / 3 broken` (`90.8% ok`, `98.4%` not-broken).
- SA1 (`clip -> avatar`): `89/185 (48.1%)`, median score `64.41`.
- SA1 (`source -> avatar`): `35/185 (18.9%)`, median score `55.26` (`wrist 0.096 sw`, `palm 19.31 deg`, `hs 30.9 deg`).
- SA2 hold agreement: `clip 79/185 (42.7%)`, `source 61/185 (33.0%)`.
- Full strict gate: `11/185 (5.9%)` passed every gate and were promoted into `server/signs/`.

## WiLoR vs RTMW on worst STS handshape failures (7 Dec)
Selftest on RTX 3060 (`float16`): `116 ms` per picture. Paired A/B (`research/tools/wilor_ab.py`, `eval_runs/wilor_sts_subset.json`) on 15 worst/highest-use STS clips flagged with `handshape_deg > 25` in `research/flagged_signs.csv`:

| Run | Built | Full gate | SA1 clip pass | SA1 src pass | Clip hs median | Clip score median | Src hs median | `signcheck` |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| Baseline (RTMW) | 15/15 | 0/15 | 0/15 | 0/15 | 33.73° | 53.54 | 35.63° | 14 ok, 1 warn |
| Candidate (RTMW + WiLoR) | 15/15 | **4/15** | **7/15** | **5/15** | **26.46°** | **63.57** | **33.0°** | **15/15 ok** |

Paired `compare.py` 95% bootstrap improvements (candidate vs baseline): `bone_cv3d` `0.3226 -> 0.1787`, `palm_flip` `7.267 -> 1.667`, `joint_bad` `0.2401 -> 0.1805`, `jit_h_raw` `0.281 -> 0.1444`, `jit_h_smooth` `0.08357 -> 0.04972`, `gap_max` `0.2667 -> 0`, `id_disagree` `0.02649 -> 0.003387`; cost `+13.09 ms/frame` (`139.1 -> 152.2 ms`). Notable fix: `g-55e9e12b` (`ΑΠΛΆ`, 42 uses in sample lectures) dropped from `32.64°` (`34.95°` base) to **`15.21°`** (`SA1` score `79.44`). The 4 full-gate passers (`g-55e9e12b`, `g-75718615`, `g-e04c359e`, `g-fa98a27e`) were promoted as `v2` (`pending: compare at /review`).

## T8 GSL isolated recogniser & library audit (7 Dec)
Tracked all `3,041` unpacked clips in `C:\signdata\gsl_iso` on CPU (`research/tools/gsl_iso_track.py`, 6 workers, `2.72 clips/s`, `1118.1 s`) using `rig_node.mjs` + canonical `112`-dim `fidelity.py` features (`28.19 MB` `.npz`). Standardized RBF+Linear Kernel Ridge + Cosine Prototype recogniser (`1186` dims, `research/tools/gsl_recogniser.py`, `4.03 s`):
- Held-out `rep5` (`307` classes, `2,472` train / `569` test): **Top-1 `71.70%`**, **Top-5 `88.58%`**, **Top-10 `94.20%`** (centroid baseline `59.05%`).
- Unseen `signer7` (`306` classes, `2,736` train / `304` test): **Top-1 `49.67%`**, **Top-5 `71.05%`**, **Top-10 `79.61%`** (centroid `34.21%`).
- Cross-domain library audit (`289` overlapping `library.json` signs): overall Top-1 `55.36%`, Top-5 `73.36%`, Top-10 `78.89%`, median rank `1`; `certh_dataset` (`n=199`) hit **Top-1 `75.88%` / Top-5 `93.47%` / Top-10 `98.49%`**, while `dictasign` (`n=90`) hit `10.0%` Top-1 (`35.56%` Top-10) due to domain differences; `51` mismatches (`rank > 10`, `target_cos < 0.35`) saved in `research/t8_flagged_signs.csv`.

## T7 Realistic avatar & second-lecture / ClearNotes checks (7 Dec)
- Built `rocketbox-female.vrm` (`research/avatar/rocketbox_to_vrm.py`, Blender 4.2.3, `52` ARKit shape keys, `sw=0.344`); SA1 60-clip replay (`eval_runs/sa1_rocketbox_sample`): `56/60` pass (`93.3%`), median `84.39`.
- Second-lecture term correction check (K04 Programming, `6,272` words): caught false match `παραστήσω -> χαρακτήρες` (`0.375`, `d=3`, `len=8`); rejecting `d >= 3 and max(len) < 9` eliminated the false positive while keeping legitimate long-word fixes (`ΣΤΙΒΑ -> στοίβα`, `ακυραίους -> ακέραιοι`).
- ClearNotes Easy-to-Read A/B (`research/tools/easy_ab.py`) on `30` course PDF Greek paragraphs: original `18.99` words/sentence (`2.08` clauses/sentence); strict hallucination guard accepted `7/30` old (`8.23` words/sentence, `1.28` clauses) and `4/30` new (`8.47` words/sentence, `1.33` clauses).
