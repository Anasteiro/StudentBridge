# loop_pc2_r3d_loop_lift_noyaw_run_ds2_rtmw3d_f3d vs loop_pc2_r3d_loop_lift_noyaw_run_ds2 (loop)

items in both: 60; only in baseline: 0; only in candidate: 0

| metric | n | baseline mean | candidate mean | difference | 95 % interval | verdict |
|---|---|---|---|---|---|---|
| loop_recall_R | 60 | 0.9996 | 0.9996 | +0 | [+0, +0] | no clear change |
| loop_recall_L | 60 | 1 | 1 | +0 | [+0, +0] | no clear change |
| loop_swap | 60 | 0.03336 | 0.03336 | +0 | [+0, +0] | no clear change |
| loop_t_xy | 60 | 0.165 | 0.165 | +0 | [+0, +0] | no clear change |
| loop_t_z | 60 | 0.2844 | 0.3878 | +0.1034 | [+0.0679, +0.139] | REGRESSED |
| loop_t_reach | 60 | 0.194 | 0.2418 | +0.04777 | [+0.0303, +0.0665] | REGRESSED |
| loop_t_z_bias | 60 | 0.1117 | -0.008645 | -0.1203 | [-0.201, -0.041] | IMPROVED |
| loop_e_reach | 59 | 0.08754 | 0.1437 | +0.05618 | [+0.0397, +0.0746] | REGRESSED |
| loop_e_z | 59 | 0.0736 | 0.132 | +0.05837 | [+0.0409, +0.0778] | REGRESSED |
| loop_palm_n | 60 | 12.04 | 12.04 | +0 | [+0, +0] | no clear change |
| loop_finger | 60 | 19.5 | 19.5 | +0 | [+0, +0] | no clear change |

Environment:

| | baseline | candidate |
|---|---|---|
| bundles | {"eval.bundle.js": "cd3834b5237a9d6b", "feeder.bundle.js": "f044e8c93c4731a9", " | {"eval.bundle.js": "cd3834b5237a9d6b", "feeder.bundle.js": "f044e8c93c4731a9", " |
| commit | "unknown" | "unknown" |
| cpus | 12 | 12 |
| js_packages | {"@mediapipe/tasks-vision": "1.2.3", "@pixiv/three-vrm": "3.5.5", "kalidokit": " | {"@mediapipe/tasks-vision": "1.2.3", "@pixiv/three-vrm": "3.5.5", "kalidokit": " |
| machine | "AMD64" | "AMD64" |
| mediapipe_models | "storage.googleapis.com/mediapipe-models/*/float16/latest (hand_landmarker, pose | "storage.googleapis.com/mediapipe-models/*/float16/latest (hand_landmarker, pose |
| mediapipe_python | "1.2.3" | "1.2.3" |
| models | {"rtmpose_hand.onnx": "39e858936bca0f94", "rtmw3d_x.onnx": "4a289c0e99d47eb5", " | {"rtmpose_hand.onnx": "39e858936bca0f94", "rtmw3d_x.onnx": "4a289c0e99d47eb5", " |
| os | "Windows-11-10.0.26300-SP0" | "Windows-11-10.0.26300-SP0" |
| python | "3.12.10" | "3.12.10" |
