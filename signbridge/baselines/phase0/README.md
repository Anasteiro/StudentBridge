# Baseline — Phase 0

Every later phase is compared against this folder. Reproduce it with:

    python tools/baseline.py --signs <backup folder> --srt lecture_A_193404.srt --srt lecture_B_194734.srt --ud <folder with UD_Greek-GDT and UD_Greek-GUD> --out baselines/<phase>

Library: the user's backup (`library.json` sha256 `f8e9b84ce049fff1`),
used through a temporary copy. Lectures: the two live recordings (hashes in `manifest.json`). Language
model: off. Raw output of every tool is in `raw/`, unchanged. Running it twice gave identical numbers apart from timing.

**None of these numbers is a translation-accuracy measure.** "Signs available" means a recording exists, not that
it is the right sign; "found" is the share of reference glosses performed as a bag, ignoring order and meaning.

| Measure | Value | Kind |
| --- | --- | --- |
| Library entries (`library.json` / with lecture plan) | 1,112 / 1,148 | measured |
| Recording files (of which letters) | 1,159 (24) | measured |
| Entries that can play (recording or clip) | 1,106 | measured; clips folder was not in the backup |
| Entries without a recording | 42 (30 core/university + 12 lecture plan) | measured |
| Orphaned recordings | 29 (6 file-named, 23 Dicta-Sign) | measured |
| Words claimed by two entries | 4 | measured |
| Recordings awaiting review | — | not measurable: no review status exists yet |
| Feeder `dataset_score`, 10th–90th percentile (239 signs) | 0.946–0.992 (min 0.699) | measured |
| Feeder signs with a single take / agreement below 2 | 32 / 32 | measured |
| Recordings storing the doubtful flag | 0 | measured |
| Lecture A: signs available / spelled tokens / spelled time / signing time ÷ speech | 71% / 26.0% / 59.9% / 3.38× | measured; not accuracy |
| Lecture B: same | 62% / 22.6% / 53.4% / 3.21× | measured; not accuracy |
| Lecture A catch-up: delay median / 90% / worst; signed / caption / dropped | 11.3 / 17.7 / 29.2 s; 56.4% / 21.6% / 20.8% | simulated player clock |
| Lecture B catch-up: same | 12.1 / 19.9 / 33.1 s; 48.4% / 26.6% / 23.9% | simulated player clock |
| CERTH GSL pairs, dev split, matcher only: reference glosses in library / found / extra signs not in reference / spelled time / time ratio | 95.8% / 41.0% / 34.2% / 66.9% / 3.73× | measured; lexical recall, public-service domain |
| UD Greek test (18,062 words): correct / wrong / missed | 4,916 / 96 (1.9%) / 578 | measured |
| Text → sign list on the server, per subtitle line (229 lines) | median 0.36 ms, 95% 3.3 ms | measured on this machine |
| Python tests | 208 passed, 2 skipped (two glossify checks need signs this library lacks) | measured |
| Node tests | 55 passed | measured |
| Speech recognition WER | — | not measured: no corrected lecture transcript yet |
| End-to-end latency, speech end → sign start | — | not measured: needs live audio |
| Language-model glossify | — | not run here; test-split numbers are in ROADMAP.md |

The UD and CERTH numbers depend on the library: with the 130-entry core library (ROADMAP) UD gave 40 wrong; with
the user's 1,148 entries it gives 96. Always compare runs made on the same library.

`../phase0_after_recovery_on_copy/` is the same run after `tools/recover_orphans.py --apply` on a COPY of the
backup: playable 1,106 → 1,112; without recording 42 → 36; lecture A signs available 71 → 72%, spelled time 59.9 → 59.5%;
lecture B 62 → 63%, 53.4 → 52.9%; CERTH and UD unchanged.
