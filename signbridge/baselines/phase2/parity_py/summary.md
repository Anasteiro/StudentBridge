# parity_py (track)

1 of 1 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| pose_found | 1 | 1.0 | 1.0 | 1.0 | 0-1 | share of frames with a body pose |
| hand_recall_R | 1 | 1.0 | 1.0 | 1.0 | 0-1 | rig-Right hand found, over frames where the body model sees that wrist inside the picture |
| hand_recall_L | 1 | 1.0 | 1.0 | 1.0 | 0-1 | same for rig-Left |
| gap_max | 1 | 0.0 | 0.0 | 0.0 | frames | longest run of frames with a visible wrist but no hand, either side |
| id_switch | 1 | 0.0 | 0.0 | 0.0 | count per clip | hand-identity switches: both hands seen in consecutive frames and the crossed assignment fits much better |
| id_disagree | 1 | 0.0 | 0.0 | 0.0 | 0-1 | share of hand frames where the assigned side disagrees with the body model's nearest wrist |
| wrist_gap_med | 1 | 0.0436 | 0.0436 | 0.0436 | shoulder widths | median distance between the hand model's wrist and the body model's wrist |
| wrist_gap_bad | 1 | 0.0 | 0.0 | 0.0 | 0-1 | share of hand frames where that distance exceeds 0.5 shoulder widths |
| bone_cv3d | 1 | 0.2023 | 0.2023 | 0.2023 | coefficient of variation | variation over time of the 20 hand bone lengths in 3D, relative to the palm (a real hand's bones do not change length) |
| bone_cv2d | 1 | 0.2181 | 0.2181 | 0.2181 | coefficient of variation | same in the picture plane only (changes with legitimate rotation too: compare with bone_cv3d) |
| joint_bad | 1 | 0.26 | 0.26 | 0.26 | 0-1 | share of hand frames with a finger joint bent backwards over 30 degrees or folded over 120 degrees |
| palm_flip | 1 | 1.0 | 1.0 | 1.0 | count per clip | palm direction turning over 90 degrees between two consecutive frames (1/25 s) |
| out_of_frame | 1 | 0.42 | 0.42 | 0.42 | 0-1 | share of hand frames with a landmark outside the picture |
| palm_px | 1 | 36.0302 | 36.0302 | 36.0302 | px | median palm length in pixels (wrist to middle knuckle) |
| overlap | 1 | 0.0 | 0.0 | 0.0 | 0-1 | share of frames where the two hands' boxes overlap, or a hand overlaps the face |
| ms_frame | 1 | 141.3519 | 141.3519 | 141.3519 | ms | tracking time per frame on this machine |
| kept_frames | 1 | 25.0 | 25.0 | 25.0 | frames | frames kept after the feeder's trimming (= stored clip length) |
| jit_h_raw | 1 | 0.0716 | 0.0716 | 0.0716 | palm lengths per frame^2 | mean frame-to-frame acceleration of the 21 hand points, as tracked |
| jit_h_smooth | 1 | 0.0308 | 0.0308 | 0.0308 | palm lengths per frame^2 | same after the server smoothing (datasets.refine_frames) = what is stored |
| jit_a_raw | 1 | 0.0097 | 0.0097 | 0.0097 | shoulder widths per frame^2 | mean frame-to-frame acceleration of the wrist targets, as tracked |
| jit_a_smooth | 1 | 0.0054 | 0.0054 | 0.0054 | shoulder widths per frame^2 | same after smoothing |
| z_floor | 1 | 0.0 | 0.0 | 0.0 | 0-1 | share of wrist targets stuck at the -0.4 depth floor |
