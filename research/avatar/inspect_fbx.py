"""Blender (background): import an FBX and print what it contains - armature bones, meshes, shape keys, materials.
    blender -b --factory-startup -P inspect_fbx.py -- <file.fbx>"""
import sys
import bpy

path = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=path)
for ob in bpy.data.objects:
    print("OBJECT", ob.type, ob.name, "dims", tuple(round(x, 3) for x in ob.dimensions))
    if ob.type == "ARMATURE":
        for b in ob.data.bones:
            print("  BONE", b.name, "parent", b.parent.name if b.parent else None,
                  "head", tuple(round(x, 3) for x in b.head_local), "tail", tuple(round(x, 3) for x in b.tail_local))
    if ob.type == "MESH":
        print("  verts", len(ob.data.vertices), "materials", [m.name for m in ob.data.materials if m])
        if ob.data.shape_keys:
            names = [k.name for k in ob.data.shape_keys.key_blocks]
            print("  SHAPEKEYS", len(names), names)
for m in bpy.data.materials:
    imgs = [n.image.name for n in (m.node_tree.nodes if m.node_tree else []) if n.type == "TEX_IMAGE" and n.image]
    print("MATERIAL", m.name, imgs)
