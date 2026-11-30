# loop_640_tracked (loop)

16 of 16 items measured, 0 failed.

| metric | n | median | mean | p90 | unit | meaning |
|---|---|---|---|---|---|---|
| loop_recall_R | 16 | 0.8558 | 0.6827 | 0.9259 | 0-1 | rig-Right hand found in the rendered frames |
| loop_recall_L | 16 | 0.5238 | 0.5233 | 0.9254 | 0-1 | rig-Left hand found |
| loop_swap | 16 | 0.0176 | 0.0557 | 0.2052 | 0-1 | share of frames where the reconstructed hand is nearer the OTHER true hand |
| loop_t_xy | 16 | 0.1131 | 0.1148 | 0.1586 | shoulder widths | wrist target error in the picture plane (x, y), reconstructed vs true |
| loop_t_z | 16 | 0.8524 | 0.9111 | 1.2044 | shoulder widths | wrist target error in depth |
| loop_t_reach | 16 | 0.4577 | 0.4602 | 0.6075 | fraction of arm length | wrist error after both are divided by arm length (what the avatar's IK actually uses) |
| loop_palm_n | 16 | 31.662 | 34.2244 | 50.9648 | degrees | palm normal angle error, reconstructed vs true |
| loop_finger | 16 | 28.8434 | 28.3407 | 36.7081 | degrees | mean finger bone direction error, reconstructed vs true |
