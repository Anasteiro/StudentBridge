# final_rtmw_wilor vs final_mp (track)

items in both: 47; only in baseline: 0; only in candidate: 0

| metric | n | baseline mean | candidate mean | difference | 95 % interval | verdict |
|---|---|---|---|---|---|---|
| pose_found | 47 | 1 | 1 | +0 | [+0, +0] | no clear change |
| hand_recall_R | 47 | 0.8575 | 1 | +0.1425 | [+0.0786, +0.219] | IMPROVED |
| hand_recall_L | 47 | 0.8881 | 1 | +0.1119 | [+0.0624, +0.165] | IMPROVED |
| gap_max | 47 | 2.362 | 0 | -2.362 | [-3.34, -1.6] | IMPROVED |
| id_disagree | 47 | 0.0186 | 0 | -0.0186 | [-0.0393, -0.00319] | IMPROVED |
| id_switch | 47 | 0.06383 | 0 | -0.06383 | [-0.191, +0] | no clear change |
| wrist_gap_med | 47 | 0.05856 | 0.05836 | -0.0002043 | [-0.00432, +0.00393] | no clear change |
| wrist_gap_bad | 47 | 0.01617 | 0 | -0.01617 | [-0.0361, -0.00175] | IMPROVED |
| bone_cv3d | 47 | 0.1842 | 0.006079 | -0.1781 | [-0.194, -0.164] | IMPROVED |
| bone_cv2d | 47 | 0.2311 | 0.2192 | -0.01189 | [-0.0511, +0.0266] | context |
| joint_bad | 47 | 0.2492 | 0.03865 | -0.2106 | [-0.292, -0.13] | IMPROVED |
| palm_flip | 47 | 0.5106 | 0.06383 | -0.4468 | [-0.723, -0.17] | IMPROVED |
| jit_h_raw | 46 | 0.1401 | 0.06262 | -0.07752 | [-0.11, -0.049] | IMPROVED |
| jit_h_smooth | 47 | 0.04884 | 0.02713 | -0.02171 | [-0.0294, -0.0148] | IMPROVED |
| jit_a_raw | 47 | 0.03996 | 0.01953 | -0.02043 | [-0.0296, -0.0124] | IMPROVED |
| jit_a_smooth | 47 | 0.01518 | 0.01067 | -0.004511 | [-0.00647, -0.00286] | IMPROVED |
| z_floor | 47 | 0 | 0 | +0 | [+0, +0] | no clear change |
| out_of_frame | 47 | 0.1478 | 0.08821 | -0.05961 | [-0.0961, -0.0283] | context |
| palm_px | 47 | 35.48 | 40.85 | +5.376 | [+4.3, +6.56] | context |
| overlap | 47 | 0.1413 | 0.1732 | +0.03187 | [+0.00606, +0.0644] | context |
| recall_overlap | 13 | 0.9723 | 1 | +0.02766 | [+0, +0.0631] | no clear change |
| ms_frame | 47 | 95.65 | 180.1 | +84.43 | [+80.1, +89.3] | context |
| kept_frames | 47 | 15.43 | 15.3 | -0.1277 | [-0.383, +0] | context |

Environment:

| | baseline | candidate |
|---|---|---|
| bundles | {"eval.bundle.js": "dec97a5bef31a62e", "feeder.bundle.js": "e644fbeb967ceef6", " | {"eval.bundle.js": "dec97a5bef31a62e", "feeder.bundle.js": "e644fbeb967ceef6", " |
| commit | "unknown" | "unknown" |
| cpus | 12 | 12 |
| js_packages | {"@mediapipe/tasks-vision": "1.2.3", "@pixiv/three-vrm": "3.5.5", "kalidokit": " | {"@mediapipe/tasks-vision": "1.2.3", "@pixiv/three-vrm": "3.5.5", "kalidokit": " |
| machine | "AMD64" | "AMD64" |
| mediapipe_models | "storage.googleapis.com/mediapipe-models/*/float16/latest (hand_landmarker, pose | "storage.googleapis.com/mediapipe-models/*/float16/latest (hand_landmarker, pose |
| mediapipe_python | "1.2.3" | "1.2.3" |
| models | {"rtmpose_hand.onnx": "39e858936bca0f94", "rtmw_x.onnx": "b2dd00cce207d3c1"} | {"rtmpose_hand.onnx": "39e858936bca0f94", "rtmw_x.onnx": "b2dd00cce207d3c1"} |
| os | "Windows-11-10.0.26300-SP0" | "Windows-11-10.0.26300-SP0" |
| python | "3.12.10" | "3.12.10" |
