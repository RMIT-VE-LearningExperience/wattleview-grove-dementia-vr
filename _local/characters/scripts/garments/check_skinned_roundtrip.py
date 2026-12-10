"""Scale / placement check: import export/MariaElder_body.fbx and each export/garments/*_skinned.fbx in a clean scene,
same default FBX import settings, and compare the garment's world bbox with the round 2 garment (.blend, world metres).
Run: blender -b -P check_skinned_roundtrip.py"""
import bpy, os
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))
EXP = os.path.join(CHAR, "export", "garments")


def bbox(o):
    dg = bpy.context.evaluated_depsgraph_get()
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    ps = [o.matrix_world @ v.co for v in m.vertices]
    e.to_mesh_clear()
    return [min(p[i] for p in ps) for i in range(3)], [max(p[i] for p in ps) for i in range(3)]


for base in ("Maria_Trousers", "Maria_Blouse", "Maria_Cardigan"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(CHAR, "export", "MariaElder_body.fbx"), use_anim=False)
    body = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(EXP, base + "_skinned.fbx"), use_anim=False)
    new = [o for o in bpy.data.objects if o not in before]
    g = next(o for o in new if o.type == 'MESH')
    ga = next((o for o in new if o.type == 'ARMATURE'), None)
    b0, b1 = bbox(g)
    with bpy.data.libraries.load(os.path.join(CHAR, "garments", "Maria", base + ".blend"), link=False) as (s, d):
        d.objects = [base]
    ref = d.objects[0]
    bpy.context.scene.collection.objects.link(ref)
    r0, r1 = bbox(ref)
    err = max(max(abs(a - b) for a, b in zip(b0, r0)), max(abs(a - b) for a, b in zip(b1, r1)))
    bb0, bb1 = bbox(body)
    print("[rt] %s import bbox min %s max %s | round2 min %s max %s | max err %.4f m | arm scale %s bones %d | body h %.3f"
          % (base, [round(x, 3) for x in b0], [round(x, 3) for x in b1], [round(x, 3) for x in r0],
             [round(x, 3) for x in r1], err, tuple(round(s, 4) for s in ga.scale) if ga else None,
             len(ga.data.bones) if ga else 0, bb1[2] - bb0[2]), flush=True)
