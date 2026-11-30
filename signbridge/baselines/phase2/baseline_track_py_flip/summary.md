# baseline_track_py_flip (track)

38 of 38 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| pose_found | 38 | 1.0 | 0.9989 | 1.0 | 0-1 | share of frames with a body pose |
| hand_recall_R | 30 | 0.8807 | 0.7767 | 1.0 | 0-1 | rig-Right hand found, over frames where the body model sees that wrist inside the picture |
| hand_recall_L | 38 | 0.9459 | 0.9007 | 1.0 | 0-1 | same for rig-Left |
| gap_max | 38 | 2.5 | 5.2368 | 15.3 | frames | longest run of frames with a visible wrist but no hand, either side |
| id_switch | 38 | 0.0 | 0.0263 | 0.0 | count per clip | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better |
| id_disagree | 38 | 0.0 | 0.023 | 0.0692 | 0-1 | share of hand frames where the assigned side disagrees with the body model's nearest wrist |
| wrist_gap_med | 38 | 0.0584 | 0.0618 | 0.0829 | shoulder widths | median distance between the hand model's wrist and the body model's wrist |
| wrist_gap_bad | 38 | 0.0 | 0.033 | 0.1023 | 0-1 | share of hand frames where that distance exceeds 0.5 shoulder widths |
| bone_cv3d | 38 | 0.2454 | 0.2486 | 0.3443 | coefficient of variation | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) |
| bone_cv2d | 38 | 0.3517 | 0.451 | 0.7374 | coefficient of variation | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) |
| joint_bad | 38 | 0.3064 | 0.3461 | 0.643 | 0-1 | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees |
| palm_flip | 38 | 4.0 | 5.2368 | 11.0 | count per clip | palm direction turning over 90 degrees between two consecutive frames (1/25 s) |
| out_of_frame | 38 | 0.0141 | 0.0335 | 0.0624 | 0-1 | share of hand frames with a landmark outside the picture |
| palm_px | 38 | 24.9183 | 27.4578 | 35.63 | px | median palm length in pixels (wrist to middle knuckle) |
| overlap | 38 | 0.0612 | 0.1783 | 0.5233 | 0-1 | share of frames where the two hands' boxes overlap, or a hand overlaps the face |
| recall_overlap | 24 | 0.8095 | 0.8032 | 1.0 | 0-1 | hand recall in those overlap frames |
| ms_frame | 38 | 111.1335 | 116.096 | 140.7261 | ms | tracking time per frame on this machine |
| kept_frames | 38 | 47.0 | 59.0263 | 100.8 | frames | frames kept after the feeder's trimming (= stored clip length) |
| jit_h_raw | 38 | 0.225 | 0.259 | 0.4223 | palm lengths per frame^2 | mean frame-to-frame acceleration of the 21 hand points, as tracked |
| jit_h_smooth | 38 | 0.0704 | 0.0763 | 0.1349 | palm lengths per frame^2 | same after the server smoothing (datasets.refine_frames) = what is stored |
| jit_a_raw | 38 | 0.0567 | 0.0611 | 0.1018 | shoulder widths per frame^2 | mean frame-to-frame acceleration of the wrist targets, as tracked |
| jit_a_smooth | 38 | 0.0255 | 0.0267 | 0.0446 | shoulder widths per frame^2 | same after smoothing |
| z_floor | 38 | 0.0 | 0.0 | 0.0 | 0-1 | share of wrist targets stuck at the -0.4 depth floor |
