"""Re-import MariaElder_Footwear_v14.fbx into a clean factory scene and check it.
blender -b --factory-startup -P verify_fbx.py -- --fbx <path> --nums <numbers.json>"""
import bpy, sys, json, os
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
A = dict(zip(argv[0::2], argv[1::2]))
FBX = A["--fbx"]; NUMS = A["--nums"]
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.import_scene.fbx(filepath=FBX)
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
R = {"fbx": FBX, "fbx_size_mb": round(os.path.getsize(FBX) / 1e6, 2)}
R["objects"] = [(o.name, o.type, [round(s, 4) for s in o.scale]) for o in bpy.data.objects]
arm = arms[0]
R["armature"] = arm.name; R["bones"] = len(arm.data.bones)
bones = set(b.name for b in arm.data.bones)
out = []
for m in meshes:
    me = m.data
    vg = [g.name for g in m.vertex_groups]
    used = set()
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 1e-4:
                used.add(m.vertex_groups[g.group].name)
    unw = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) < 0.99)
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    slot_tris = {}
    for p in me.polygons:
        k = me.materials[p.material_index].name if me.materials else "-"
        slot_tris[k] = slot_tris.get(k, 0) + len(p.vertices) - 2
    # lowest point in armature space, bind pose (cm). Mesh is child of the armature.
    M = arm.matrix_world.inverted() @ m.matrix_world
    co = np.array([(M @ v.co)[:] for v in me.vertices])
    i = int(np.argmin(co[:, 2]))
    mods = [(md.type, getattr(md, "object", None) and md.object.name) for md in m.modifiers]
    out.append({"name": m.name, "parent": m.parent.name if m.parent else None, "modifiers": mods,
                "slots": [s.name for s in me.materials], "slot_tris": slot_tris, "uv_layers": [u.name for u in me.uv_layers],
                "tris": tris, "verts": len(me.vertices), "vgroups": vg, "vgroups_missing_bone": [g for g in vg if g not in bones],
                "vgroups_used": sorted(used), "verts_weight_sum_lt_0.99": unw,
                "smooth_faces": sum(1 for p in me.polygons if p.use_smooth), "faces": len(me.polygons),
                "lowest_armature_space_units": [round(float(c), 4) for c in co[i]],
                "bbox_min": [round(float(c), 3) for c in co.min(0)], "bbox_max": [round(float(c), 3) for c in co.max(0)]})
R["meshes"] = out
# armature matrix_world scale tells the unit: 0.01 armature, 1.0 mesh in v13 convention
R["armature_scale"] = [round(s, 4) for s in arm.matrix_world.to_scale()]
# lowest sole point in armature space cm: armature space units are cm when the armature object carries 0.01
lo = out[0]["lowest_armature_space_units"]
R["lowest_sole_bind_armature_cm"] = lo
print("VERIFY", json.dumps(R, indent=1))
try:
    d = json.load(open(NUMS))
except Exception:
    d = {}
d["reimport_check"] = R
json.dump(d, open(NUMS, "w"), indent=1)
