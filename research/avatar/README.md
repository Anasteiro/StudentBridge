# Realistic avatar (T7): Rocketbox -> VRM

Status: **not done**. Everything up to running Blender is prepared; running a freshly downloaded Blender was blocked in
the unattended session, so the conversion has not been run and the scripts below are untested.

Why Rocketbox: Microsoft Rocketbox avatars are MIT-licensed (since 12/2020), rigged with full fingers, and the
`*_facial.fbx` variants carry facial blendshapes, including ARKit-compatible ones (6/2022, Fang Ma & Matias Volonte).
The face pipeline built here (`signbridge/avatar-src/face.js`) already drives ARKit-named morph targets directly
("arkit" mode), so a realistic head would show the recorded mouthing and the grammar brows with no code change.
(Ready Player Me, the usual alternative, shut down on 31 Jan 2026.)

Downloaded to `C:\signdata\avatar_build\dl` (kept out of the repo): Blender 4.2.3 portable, VRM Add-on for Blender
4.10.5, `Female_Adult_01_facial.fbx` and its textures.

Steps:
1. Unzip `blender.zip` to `C:\signdata\avatar_build\blender`.
2. Inspect: `blender.exe -b --factory-startup -P research/avatar/inspect_fbx.py -- ...\Female_Adult_01_facial.fbx`
   (lists bones, shape keys and materials: check the ARKit shape-key names and that the rest pose is a T-pose).
3. Convert: `blender.exe -b --factory-startup -P research/avatar/rocketbox_to_vrm.py -- <fbx> <out.vrm> <addon zip>`.
4. Put the .vrm in `signbridge/server/signs/avatars/` and choose it in the avatar picker; open the console and check
   `sbAvatars[0].faceRig.mode === "arkit"`.
5. Render a few signs with `tools/render_sign.mjs` and compare hand fidelity with `tools/eval/fidelity.py`.

Expected work after the first export: texture alpha for hair/eyelashes, T-pose correction if the bind pose is not one,
and the hand-solver's per-character calibration (`measureHands`).
