# Phase 2 metric catalogue

Generated from `tools/eval/metrics.py` (METRICS). Each metric: what it measures, its unit, what counts as a failure. How it is calculated: the function named under each family, in metrics.py. Data needed: the raw records of a run of that kind.

## Stage A, real video, no ground truth

Calculated in `track_item()`. Data: `track` run: per-frame pose, hands, rig frames (browser page or Python replica).

**Limitations / what may be concluded:** Reference-free signals from the tracker's own output. They show that something is physically impossible or unstable; they cannot show that a plausible result is the RIGHT one (a confident, smooth, wrong handshape passes every one of them). Thresholds are starting points, not validated cut-offs. Absolute values depend on resolution and framing: compare runs on the same subset only.

| metric | measures | unit | failure when |
|---|---|---|---|
| `pose_found` | share of frames with a body pose | 0-1 | below 0.9: the signer is not framed or not visible |
| `hand_recall_R` | rig-Right hand found, over frames where the body model sees that wrist inside the picture | 0-1 | below 0.8 |
| `hand_recall_L` | same for rig-Left | 0-1 | below 0.8 |
| `gap_max` | longest run of frames with a visible wrist but no hand, either side | frames | over 6 (0.24 s): a lost hand the 4-frame gap fill cannot bridge |
| `id_disagree` | share of hand frames where the assigned side disagrees with the body model's nearest wrist | 0-1 | above 0.05 |
| `id_switch` | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better | count per clip | any |
| `wrist_gap_med` | median distance between the hand model's wrist and the body model's wrist | shoulder widths | above 0.25 |
| `wrist_gap_bad` | share of hand frames where that distance exceeds 0.5 shoulder widths | 0-1 | above 0.05 |
| `bone_cv3d` | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) | coefficient of variation | above 0.15: unstable depth or a broken hand |
| `bone_cv2d` | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) | coefficient of variation | context only |
| `joint_bad` | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees | 0-1 | above 0.05 |
| `palm_flip` | palm direction turning over 90 degrees between two consecutive frames (1/25 s) | count per clip | any: almost always an error |
| `jit_h_raw` | mean frame-to-frame acceleration of the 21 hand points, as tracked | palm lengths per frame^2 | compare runs |
| `jit_h_smooth` | same after the server smoothing (datasets.refine_frames) = what is stored | palm lengths per frame^2 | compare runs |
| `jit_a_raw` | mean frame-to-frame acceleration of the wrist targets, as tracked | shoulder widths per frame^2 | compare runs |
| `jit_a_smooth` | same after smoothing | shoulder widths per frame^2 | compare runs |
| `z_floor` | share of wrist targets stuck at the -0.4 depth floor | 0-1 | above 0.1: depth is being clipped |
| `out_of_frame` | share of hand frames with a landmark outside the picture | 0-1 | context: framing |
| `palm_px` | median palm length in pixels (wrist to middle knuckle) | px | below 20: too few pixels for finger detail |
| `overlap` | share of frames where the two hands' boxes overlap, or a hand overlaps the face | 0-1 | context: occlusion |
| `recall_overlap` | hand recall in those overlap frames | 0-1 | compare with hand recall |
| `ms_frame` | tracking time per frame on this machine | ms | context |
| `kept_frames` | frames kept after the feeder's trimming (= stored clip length) | frames | context |

## Stage B, avatar replay, exact

Calculated in `rig_item() / rig_run()`. Data: `rig` run: avatar joints at 60 Hz, production and easing-off.

**Limitations / what may be concluded:** Exact for what they measure: the avatar's joints against the targets it was given, on this VRM character. They do not say whether the targets were right (stage A) or whether the sign is right (linguistic). Values for one character do not carry over to another without re-running.

| metric | measures | unit | failure when |
|---|---|---|---|
| `wrist_err` | avatar wrist vs the wrist target while signing (arm not hanging), production easing | avatar shoulder widths | above 0.15 |
| `wrist_err_p95` | 95th percentile of the same | avatar shoulder widths | above 0.3 |
| `wrist_err_geo` | the same with easing switched off: the error left by limits, reach and body collisions alone | avatar shoulder widths | above 0.1 |
| `rest_err_geo` | hanging (resting) arms only: avatar wrist vs target with easing off | avatar shoulder widths | context: the resting hand is placed by the body rules, not the target |
| `lag_ms` | delay of the avatar wrist behind its target (best-matching shift) | ms | above 80 |
| `amp_ratio` | path length of the avatar wrist / path length of its target | ratio | below 0.85: movement is being shrunk |
| `palm_n_err` | angle between the avatar's palm normal and the target's | degrees | above 20 |
| `palm_f_err` | angle between the avatar's hand direction (wrist to middle knuckle) and the target's | degrees | above 20 |
| `finger_err` | mean angle between each avatar finger bone and its target segment, production easing | degrees | above 15 |
| `finger_err_geo` | the same with easing off: finger limits and solver alone | degrees | above 10 |
| `thumb_err_geo` | the same, thumb bones only | degrees | above 15 |
| `clamp_reach` | share of frames whose wrist target lies beyond the avatar's reach (99.5 %) | 0-1 | context |
| `clamp_close` | share of frames whose wrist target lies inside 25 % of reach | 0-1 | context |
| `geo_bad` | share of frames where, with easing off, the wrist misses its target by over 0.1 shoulder widths | 0-1 | above 0.1 |

## Closed loop, synthetic truth

Calculated in `loop_item()`. Data: `render` run + loop.py: rendered pictures, avatar joints, re-tracked rig frames.

**Limitations / what may be concluded:** Exact against a known answer, but the pictures are a rendered cartoon character: detection rates do not transfer to real video. Geometry errors (depth, mirroring, hand assignment, scaling) go through the same code real video does, so those do transfer as a lower bound.

| metric | measures | unit | failure when |
|---|---|---|---|
| `loop_recall_R` | rig-Right hand found in the rendered frames | 0-1 | below 0.9 |
| `loop_recall_L` | rig-Left hand found | 0-1 | below 0.9 |
| `loop_swap` | share of frames where the reconstructed hand is nearer the OTHER true hand | 0-1 | any |
| `loop_t_xy` | wrist target error in the picture plane (x, y), reconstructed vs true | shoulder widths | above 0.15 |
| `loop_t_z` | wrist target error in depth | shoulder widths | above 0.3 |
| `loop_t_reach` | wrist error after both are divided by arm length (what the avatar's IK actually uses) | fraction of arm length | above 0.1 |
| `loop_palm_n` | palm normal angle error, reconstructed vs true | degrees | above 25 |
| `loop_finger` | mean finger bone direction error, reconstructed vs true | degrees | above 20 |

## Stability (stability.py)

Same video changed in a way that must not change the sign (mirrored, recompressed, smaller). `h_dist` (palm lengths), `finger_deg`, `palm_deg` (degrees), `t_dist` (shoulder widths), `found_disagree` (share of hand-frames found in one version only), `side_swapped` (mirrored only: frames where the hands came out swapped). A lower bound on tracking noise; errors common to both versions are invisible to it.

## Quality audit (quality_audit.py)

Rank correlation (Spearman) between the feeder's stored quality fields and independent checks recomputed from the stored frames. Describes association, not calibration.
