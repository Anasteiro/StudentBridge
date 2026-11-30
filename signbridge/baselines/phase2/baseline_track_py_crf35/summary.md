# baseline_track_py_crf35 (track)

38 of 38 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| pose_found | 38 | 1.0 | 0.9989 | 1.0 | 0-1 | share of frames with a body pose |
| hand_recall_R | 38 | 0.7735 | 0.7417 | 0.9315 | 0-1 | rig-Right hand found, over frames where the body model sees that wrist inside the picture |
| hand_recall_L | 30 | 0.8763 | 0.8193 | 1.0 | 0-1 | same for rig-Left |
| gap_max | 38 | 4.0 | 5.5 | 11.6 | frames | longest run of frames with a visible wrist but no hand, either side |
| id_switch | 38 | 0.0 | 0.0 | 0.0 | count per clip | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better |
| id_disagree | 38 | 0.0 | 0.0447 | 0.1564 | 0-1 | share of hand frames where the assigned side disagrees with the body model's nearest wrist |
| wrist_gap_med | 38 | 0.0751 | 0.0812 | 0.1238 | shoulder widths | median distance between the hand model's wrist and the body model's wrist |
| wrist_gap_bad | 38 | 0.0 | 0.0625 | 0.2171 | 0-1 | share of hand frames where that distance exceeds 0.5 shoulder widths |
| bone_cv3d | 38 | 0.273 | 0.2703 | 0.3564 | coefficient of variation | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) |
| bone_cv2d | 38 | 0.3944 | 0.6421 | 1.0353 | coefficient of variation | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) |
| joint_bad | 38 | 0.3517 | 0.3687 | 0.6817 | 0-1 | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees |
| palm_flip | 38 | 7.0 | 8.6316 | 16.6 | count per clip | palm direction turning over 90 degrees between two consecutive frames (1/25 s) |
| out_of_frame | 38 | 0.0 | 0.0283 | 0.0422 | 0-1 | share of hand frames with a landmark outside the picture |
| palm_px | 38 | 25.1219 | 27.3135 | 35.4025 | px | median palm length in pixels (wrist to middle knuckle) |
| overlap | 38 | 0.0379 | 0.16 | 0.5199 | 0-1 | share of frames where the two hands' boxes overlap, or a hand overlaps the face |
| recall_overlap | 22 | 0.8743 | 0.8144 | 1.0 | 0-1 | hand recall in those overlap frames |
| ms_frame | 38 | 104.5674 | 109.4014 | 129.5215 | ms | tracking time per frame on this machine |
| kept_frames | 38 | 49.0 | 58.7632 | 104.3 | frames | frames kept after the feeder's trimming (= stored clip length) |
| jit_h_raw | 38 | 0.3557 | 0.3736 | 0.5937 | palm lengths per frame^2 | mean frame-to-frame acceleration of the 21 hand points, as tracked |
| jit_h_smooth | 38 | 0.0945 | 0.1029 | 0.1702 | palm lengths per frame^2 | same after the server smoothing (datasets.refine_frames) = what is stored |
| jit_a_raw | 38 | 0.0751 | 0.0701 | 0.1051 | shoulder widths per frame^2 | mean frame-to-frame acceleration of the wrist targets, as tracked |
| jit_a_smooth | 38 | 0.0299 | 0.029 | 0.0439 | shoulder widths per frame^2 | same after smoothing |
| z_floor | 38 | 0.0 | 0.0 | 0.0 | 0-1 | share of wrist targets stuck at the -0.4 depth floor |
