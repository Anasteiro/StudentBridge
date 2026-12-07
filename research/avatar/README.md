# Realistic avatar (T7): Rocketbox -> VRM

Status: **done** (`rocketbox-female.vrm` exported and verified in `signbridge/server/signs/avatars/`).

Why Rocketbox: Microsoft Rocketbox avatars are MIT-licensed (since 12/2020), rigged with full fingers, and the
`*_facial.fbx` variants carry facial blendshapes, including ARKit-compatible ones (6/2022, Fang Ma & Matias Volonte).
The face pipeline built here (`signbridge/avatar-src/face.js`) drives the 52 ARKit-named morph targets directly
("arkit" mode), so the realistic head shows recorded mouthing and grammatical brows layered together.
(Ready Player Me, the usual alternative, shut down on 31 Jan 2026.)

Downloaded to `C:\signdata\avatar_build\dl` (kept out of the repo): Blender 4.2.3 portable, VRM Add-on for Blender
4.10.5, `Female_Adult_01_facial.fbx` and its textures.

What `rocketbox_to_vrm.py` fixes automatically:
- Reparents `Bip01 L/R Thigh` -> `Bip01 Pelvis` and `Bip01 L/R Clavicle` -> `Bip01 Spine2` (`use_connect=False`) so all
  52 VRM 1.0 humanoid bones validate cleanly, then applies `make_estimated_humanoid_t_pose` + `apply_humanoid_t_pose`.
- Strips `AK_NN_` prefixes on the 52 ARKit shape keys (`AK_01_BrowDownLeft` -> `BrowDownLeft`) so `faceRig()` detects
  `"arkit"` mode (`keys: 52`), and prunes the 123 unused viseme/AU/HB/SR shape keys.
- Relinks `Textures/*.tga`, converts to packed PNG (1024px body, 2048px head/opacity; ~27 MB VRM), fixes alpha on
  `f001_opacity`, and adds soft albedo emission fill (`0.14`) so chin/eye shadows remain readable.

Commands:
```
blender.exe -b --factory-startup -P research/avatar/inspect_fbx.py -- ...\Female_Adult_01_facial.fbx
blender.exe -b --factory-startup -P research/avatar/rocketbox_to_vrm.py -- <fbx> <out.vrm> <addon zip>
```

Measured:
- `faceRig.mode === "arkit"` (`52` ARKit targets), `armRest` / `handRest` valid (`sw = 0.344`).
- Rendered visually with `tools/render_sign.mjs --avatar rocketbox-female` (`ασθενοφόρο`, `Πού είναι η βιβλιοθήκη;`).
- `SA1` 60-clip sample (`tools/eval/fidelity.py --sample 60 --run sa1_rocketbox_sample`): `56 / 60 passed (93.3%)`,
  median score `84.39`.
