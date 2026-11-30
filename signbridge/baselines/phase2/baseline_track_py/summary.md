# baseline_track_py (track)

38 of 38 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| pose_found | 38 | 1.0 | 0.9989 | 1.0 | 0-1 | share of frames with a body pose |
| hand_recall_R | 38 | 0.9011 | 0.8653 | 0.9857 | 0-1 | rig-Right hand found, over frames where the body model sees that wrist inside the picture |
| hand_recall_L | 30 | 0.9487 | 0.8941 | 1.0 | 0-1 | same for rig-Left |
| gap_max | 38 | 2.0 | 4.1842 | 7.2 | frames | longest run of frames with a visible wrist but no hand, either side |
| id_switch | 38 | 0.0 | 0.0263 | 0.0 | count per clip | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better |
| id_disagree | 38 | 0.0 | 0.0421 | 0.153 | 0-1 | share of hand frames where the assigned side disagrees with the body model's nearest wrist |
| wrist_gap_med | 38 | 0.0615 | 0.0657 | 0.0985 | shoulder widths | median distance between the hand model's wrist and the body model's wrist |
| wrist_gap_bad | 38 | 0.0169 | 0.0367 | 0.1236 | 0-1 | share of hand frames where that distance exceeds 0.5 shoulder widths |
| bone_cv3d | 38 | 0.2455 | 0.2508 | 0.3402 | coefficient of variation | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) |
| bone_cv2d | 38 | 0.3444 | 0.5206 | 1.071 | coefficient of variation | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) |
| joint_bad | 38 | 0.3054 | 0.3428 | 0.6455 | 0-1 | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees |
| palm_flip | 38 | 5.0 | 5.7632 | 12.3 | count per clip | palm direction turning over 90 degrees between two consecutive frames (1/25 s) |
| out_of_frame | 38 | 0.0 | 0.031 | 0.0788 | 0-1 | share of hand frames with a landmark outside the picture |
| palm_px | 38 | 25.5475 | 27.4494 | 34.782 | px | median palm length in pixels (wrist to middle knuckle) |
| overlap | 38 | 0.0882 | 0.1924 | 0.5452 | 0-1 | share of frames where the two hands' boxes overlap, or a hand overlaps the face |
| recall_overlap | 25 | 0.9667 | 0.8445 | 1.0 | 0-1 | hand recall in those overlap frames |
| ms_frame | 38 | 109.5941 | 116.5661 | 142.5769 | ms | tracking time per frame on this machine |
| kept_frames | 38 | 48.5 | 59.0789 | 100.9 | frames | frames kept after the feeder's trimming (= stored clip length) |
| jit_h_raw | 38 | 0.2278 | 0.2562 | 0.4317 | palm lengths per frame^2 | mean frame-to-frame acceleration of the 21 hand points, as tracked |
| jit_h_smooth | 38 | 0.0738 | 0.0754 | 0.1277 | palm lengths per frame^2 | same after the server smoothing (datasets.refine_frames) = what is stored |
| jit_a_raw | 38 | 0.0603 | 0.0624 | 0.1005 | shoulder widths per frame^2 | mean frame-to-frame acceleration of the wrist targets, as tracked |
| jit_a_smooth | 38 | 0.0272 | 0.0268 | 0.0403 | shoulder widths per frame^2 | same after smoothing |
| z_floor | 38 | 0.0 | 0.0 | 0.0 | 0-1 | share of wrist targets stuck at the -0.4 depth floor |
