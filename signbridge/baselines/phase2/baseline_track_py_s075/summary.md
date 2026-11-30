# baseline_track_py_s075 (track)

38 of 38 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| pose_found | 38 | 1.0 | 0.9989 | 1.0 | 0-1 | share of frames with a body pose |
| hand_recall_R | 38 | 0.9158 | 0.8644 | 1.0 | 0-1 | rig-Right hand found, over frames where the body model sees that wrist inside the picture |
| hand_recall_L | 30 | 0.9459 | 0.8778 | 1.0 | 0-1 | same for rig-Left |
| gap_max | 38 | 2.0 | 4.5789 | 8.6 | frames | longest run of frames with a visible wrist but no hand, either side |
| id_switch | 38 | 0.0 | 0.0263 | 0.0 | count per clip | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better |
| id_disagree | 38 | 0.0063 | 0.0483 | 0.1889 | 0-1 | share of hand frames where the assigned side disagrees with the body model's nearest wrist |
| wrist_gap_med | 38 | 0.0584 | 0.0691 | 0.0961 | shoulder widths | median distance between the hand model's wrist and the body model's wrist |
| wrist_gap_bad | 38 | 0.0135 | 0.0394 | 0.1454 | 0-1 | share of hand frames where that distance exceeds 0.5 shoulder widths |
| bone_cv3d | 38 | 0.2358 | 0.2477 | 0.3412 | coefficient of variation | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) |
| bone_cv2d | 38 | 0.35 | 0.4886 | 0.9567 | coefficient of variation | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) |
| joint_bad | 38 | 0.3077 | 0.3516 | 0.6533 | 0-1 | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees |
| palm_flip | 38 | 5.5 | 6.0526 | 12.2 | count per clip | palm direction turning over 90 degrees between two consecutive frames (1/25 s) |
| out_of_frame | 38 | 0.0 | 0.0269 | 0.0462 | 0-1 | share of hand frames with a landmark outside the picture |
| palm_px | 38 | 19.0399 | 20.5579 | 25.9548 | px | median palm length in pixels (wrist to middle knuckle) |
| overlap | 38 | 0.0659 | 0.1851 | 0.5612 | 0-1 | share of frames where the two hands' boxes overlap, or a hand overlaps the face |
| recall_overlap | 22 | 0.9714 | 0.8752 | 1.0 | 0-1 | hand recall in those overlap frames |
| ms_frame | 38 | 108.927 | 108.5736 | 131.9285 | ms | tracking time per frame on this machine |
| kept_frames | 38 | 49.5 | 56.3684 | 100.5 | frames | frames kept after the feeder's trimming (= stored clip length) |
| jit_h_raw | 38 | 0.2336 | 0.2735 | 0.4663 | palm lengths per frame^2 | mean frame-to-frame acceleration of the 21 hand points, as tracked |
| jit_h_smooth | 38 | 0.0734 | 0.0872 | 0.1351 | palm lengths per frame^2 | same after the server smoothing (datasets.refine_frames) = what is stored |
| jit_a_raw | 38 | 0.0528 | 0.0615 | 0.114 | shoulder widths per frame^2 | mean frame-to-frame acceleration of the wrist targets, as tracked |
| jit_a_smooth | 38 | 0.0283 | 0.0272 | 0.0446 | shoulder widths per frame^2 | same after smoothing |
| z_floor | 38 | 0.0 | 0.0 | 0.0 | 0-1 | share of wrist targets stuck at the -0.4 depth floor |
