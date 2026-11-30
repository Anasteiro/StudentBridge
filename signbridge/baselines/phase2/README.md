# Phase 2 baseline

Summaries only: no landmarks, no video frames (those stay in eval_runs/ on the machine that made them).
Machine: Linux, 2 CPU cores, no GPU. Code: the Phase 2 commit. Details per run in manifest.json.

| run | what | items |
|---|---|---|
| baseline_track_py | stage A, Python replica of the feeder tracking (MediaPipe only) | 38 videos (subset_sandbox 705becdf26e3) |
| baseline_track_py_flip / _crf35 / _s075 | the same videos mirrored / recompressed (CRF 35) / 3/4 size; stability_summary.json | 38 each |
| baseline_rig | stage B, production avatar code, easing on and off | 120 library clips (60 SMPL-X, 60 video) |
| loop_640_tracked | rendered avatar (640x480) tracked again, vs the avatar's joints | 16 clips |
| parity_py / parity_browser | the replica vs the browser path on one 1 s CERTH clip; stability_summary.json in parity_browser | 1 |
| quality_audit | feeder quality score vs independent checks | 239 recordings, 72 takes |
| inventory_sandbox | inventory of the 38 local videos | 38 |

Not measured here: RTMW-x, WiLoR, RTMPose-hand, face.
