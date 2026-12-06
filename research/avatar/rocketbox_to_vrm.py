"""Blender (background): Microsoft Rocketbox avatar (MIT) -> VRM 1.0 for SignBridge. NOT YET RUN (see README.md).
    blender -b --factory-startup -P rocketbox_to_vrm.py -- <avatar_facial.fbx> <out.vrm> <VRM_Addon_for_Blender.zip>

Rocketbox skeletons are 3ds Max Biped ("Bip01 L UpperArm"); each maps to one VRM humanoid bone below. The _facial.fbx
variants carry blendshapes (since 6/2022 also ARKit-compatible ones); glTF/VRM export keeps shape keys as named morph
targets, and SignBridge's face.js switches to its "arkit" output when it finds >= 20 ARKit-named targets.
"""
import sys
import bpy

fbx, out, addon = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_install(filepath=addon, overwrite=True)
bpy.ops.preferences.addon_enable(module="io_scene_vrm")
bpy.ops.import_scene.fbx(filepath=fbx)

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bones = {b.name for b in arm.data.bones}
BIPED = {"hips": "Pelvis", "spine": "Spine", "chest": "Spine1", "upper_chest": "Spine2", "neck": "Neck", "head": "Head"}
for side, s in (("left", "L"), ("right", "R")):
    BIPED.update({f"{side}_shoulder": f"{s} Clavicle", f"{side}_upper_arm": f"{s} UpperArm",
                  f"{side}_lower_arm": f"{s} Forearm", f"{side}_hand": f"{s} Hand",
                  f"{side}_upper_leg": f"{s} Thigh", f"{side}_lower_leg": f"{s} Calf", f"{side}_foot": f"{s} Foot",
                  f"{side}_toes": f"{s} Toe0"})
    for n, finger in enumerate(["thumb", "index", "middle", "ring", "little"]):
        parts = ["metacarpal", "proximal", "distal"] if finger == "thumb" else ["proximal", "intermediate", "distal"]
        for k, part in enumerate(parts):
            BIPED[f"{side}_{finger}_{part}"] = f"{s} Finger{n}" + (str(k) if k else "")

ext = arm.data.vrm_addon_extension
ext.spec_version = "1.0"
human = ext.vrm1.humanoid.human_bones
missing = []
for vrm_name, biped in BIPED.items():
    name = f"Bip01 {biped}"
    if name not in bones:
        missing.append(name)
        continue
    getattr(human, vrm_name).node.bone_name = name
print("MAPPED", len(BIPED) - len(missing), "MISSING", missing)

meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys]
for o in meshes:
    print("SHAPEKEYS", o.name, len(o.data.shape_keys.key_blocks))
bpy.ops.export_scene.vrm(filepath=out)
print("WROTE", out)
