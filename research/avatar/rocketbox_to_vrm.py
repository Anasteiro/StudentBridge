"""Blender (background): Microsoft Rocketbox avatar (MIT) -> VRM 1.0 for SignBridge.
    blender -b --factory-startup -P rocketbox_to_vrm.py -- <avatar_facial.fbx> <out.vrm> <VRM_Addon_for_Blender.zip>

Rocketbox skeletons are 3ds Max Biped ("Bip01 L UpperArm"); each maps to one VRM humanoid bone below. The _facial.fbx
variants carry 52 ARKit-compatible blendshapes named AK_01_BrowDownLeft ... AK_52_TongueOut; this script strips the
AK_NN_ prefix so SignBridge's face.js detects all 52 targets ("arkit" mode), relinks Textures/*.tga, fixes alpha on
opacity materials, applies VRM's humanoid T-pose, and exports VRM 1.0.
"""
from pathlib import Path
import re
import sys
import tempfile

import addon_utils
import bpy


def enable_vrm_addon(addon_zip: str) -> None:
    for mod in ("VRM_Addon_for_Blender-release", "io_scene_vrm"):
        if addon_utils.check(mod)[1]:
            return
    bpy.ops.preferences.addon_install(filepath=addon_zip, overwrite=True)
    for mod in ("VRM_Addon_for_Blender-release", "io_scene_vrm"):
        try:
            bpy.ops.preferences.addon_enable(module=mod)
            return
        except Exception:
            continue
    raise RuntimeError("Could not enable VRM Blender add-on")


def fix_materials(fbx_path: Path) -> None:
    tex_dir = fbx_path.parent.parent / "Textures"
    png_dir = Path(tempfile.mkdtemp(prefix="rb_png_"))

    # First drop links to textures that are missing from Textures/ (e.g. *_specular.tga).
    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        nt = mat.node_tree
        for link in list(nt.links):
            if link.from_node.type == "TEX_IMAGE":
                img = link.from_node.image
                fname = Path(bpy.path.abspath(img.filepath) or img.filepath or img.name).name if img else ""
                if not img or not (tex_dir / fname).is_file():
                    nt.links.remove(link)

    converted = {}
    for img in list(bpy.data.images):
        name = Path(bpy.path.abspath(img.filepath) or img.filepath or img.name).name
        cand = tex_dir / name
        if cand.is_file():
            if cand not in converted:
                img.filepath = str(cand)
                img.reload()
                if img.size[0] > 0:
                    _ = img.pixels[0]
                    # 1024x1024 PNG keeps face/clothes sharp on the signer panel while staying ~10 MB total.
                    if img.size[0] > 1024 and "head" not in cand.stem and "opacity" not in cand.stem:
                        img.scale(1024, 1024)
                    png_path = png_dir / (cand.stem + ".png")
                    img.filepath_raw = str(png_path)
                    img.file_format = "PNG"
                    img.save()
                    converted[cand] = png_path
            if cand in converted:
                img.filepath = str(converted[cand])
                img.reload()
                img.pack()

    for mat in bpy.data.materials:
        if not mat.use_nodes or not mat.node_tree:
            continue
        nt = mat.node_tree
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if not bsdf:
            continue

        for n in nt.nodes:
            if n.type == "NORMAL_MAP" and "Strength" in n.inputs:
                n.inputs["Strength"].default_value = 0.35

        if "opacity" in mat.name.lower():
            mat.blend_method = "CLIP"
            mat.alpha_threshold = 0.45
            mat.use_backface_culling = False
            color_tex = next(
                (l.from_node for l in nt.links if l.to_node == bsdf and l.to_socket.name == "Base Color" and l.from_node.type == "TEX_IMAGE"),
                None,
            )
            for link in list(nt.links):
                if link.to_node == bsdf and link.to_socket.name == "Alpha":
                    nt.links.remove(link)
            if color_tex:
                nt.links.new(color_tex.outputs["Alpha"], bsdf.inputs["Alpha"])
        else:
            mat.blend_method = "OPAQUE"
            if "Roughness" in bsdf.inputs:
                bsdf.inputs["Roughness"].default_value = 0.72
            if "Specular IOR Level" in bsdf.inputs:
                bsdf.inputs["Specular IOR Level"].default_value = 0.15
            # Soft fill via subtle self-lit emission from the albedo map so chin/eye shadows stay readable.
            color_tex = next(
                (l.from_node for l in nt.links if l.to_node == bsdf and l.to_socket.name == "Base Color" and l.from_node.type == "TEX_IMAGE"),
                None,
            )
            if color_tex and "Emission Color" in bsdf.inputs and "Emission Strength" in bsdf.inputs:
                nt.links.new(color_tex.outputs["Color"], bsdf.inputs["Emission Color"])
                bsdf.inputs["Emission Strength"].default_value = 0.14


def strip_arkit_prefixes() -> int:
    renamed = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.data.shape_keys:
            continue
        keys = ob.data.shape_keys.key_blocks
        existing = {k.name for k in keys}
        keep = {"Basis"}
        for k in list(keys):
            m = re.fullmatch(r"AK_\d+_([A-Za-z0-9]+)", k.name)
            if m:
                new_name = m.group(1)
                if new_name not in existing:
                    k.name = new_name
                    existing.add(new_name)
                    keep.add(new_name)
                    renamed += 1
        # Prune unused viseme / AU / HB / SR shape keys so the VRM stays compact and fast to load.
        for k in list(keys):
            if k.name not in keep:
                ob.shape_key_remove(k)
    return renamed


fbx, out, addon = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
enable_vrm_addon(addon)
bpy.ops.import_scene.fbx(filepath=fbx)

fix_materials(Path(fbx))
arkit_renamed = strip_arkit_prefixes()

arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
bpy.context.view_layer.objects.active = arm
# 3ds Max Biped parents Thigh under Spine and Clavicle under Neck; VRM 1.0 requires UpperLeg under Hips and
# Shoulder under UpperChest/Chest. Reparent with use_connect=False so vertex weights and rest locations stay intact.
bpy.ops.object.mode_set(mode="EDIT")
eb = arm.data.edit_bones
for child, parent in (("Bip01 L Thigh", "Bip01 Pelvis"), ("Bip01 R Thigh", "Bip01 Pelvis"),
                      ("Bip01 L Clavicle", "Bip01 Spine2"), ("Bip01 R Clavicle", "Bip01 Spine2")):
    if child in eb and parent in eb:
        eb[child].use_connect = False
        eb[child].parent = eb[parent]
bpy.ops.object.mode_set(mode="OBJECT")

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
ext.vrm1.meta.vrm_name = Path(out).stem
ext.vrm1.meta.authors.add().value = "Microsoft Rocketbox (MIT)"
human = ext.vrm1.humanoid.human_bones
human.update_all_bone_name_candidates(bpy.context, arm.data.name)
missing = []
for vrm_name, biped in BIPED.items():
    name = f"Bip01 {biped}"
    if name not in bones:
        missing.append(name)
        continue
    getattr(human, vrm_name).node.bone_name = name
print("MAPPED", len(BIPED) - len(missing), "MISSING", missing, "ARKIT_RENAMED", arkit_renamed,
      "VALID", human.bones_are_correctly_assigned(), human.error_messages())

bpy.ops.vrm.make_estimated_humanoid_t_pose(armature_object_name=arm.name)
bpy.ops.vrm.apply_humanoid_t_pose(armature_object_name=arm.name)

meshes = [o for o in bpy.data.objects if o.type == "MESH" and o.data.shape_keys]
for o in meshes:
    print("SHAPEKEYS", o.name, len(o.data.shape_keys.key_blocks))

Path(out).parent.mkdir(parents=True, exist_ok=True)
res = bpy.ops.export_scene.vrm(filepath=out, armature_object_name=arm.name, ignore_warning=True)
if res != {"FINISHED"}:
    raise RuntimeError(f"VRM export failed: {res} errors={human.error_messages()}")
print("WROTE", out)
