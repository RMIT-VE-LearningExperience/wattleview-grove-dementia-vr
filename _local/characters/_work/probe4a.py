import bpy, os, math, json
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
GDIR = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\garments\Maria"
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))
arm = bpy.data.objects["root"]
print("OBJS", [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else 0) for o in bpy.data.objects])
print("BONES", [b.name for b in arm.data.bones if b.name.startswith(("neck", "head", "spine", "clav", "pelvis"))])
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car = bpy.data.objects["Maria_Cardigan"]; tro = bpy.data.objects["Maria_Trousers"]; blo = bpy.data.objects["Maria_Blouse"]
for o in (body, car, tro, blo):
    print("MODS", o.name, [(m.type, m.name) for m in o.modifiers], o.matrix_world.to_translation(), [m.name for m in o.data.materials if m])
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
ROUND = [("spine_03", (1, 0, 0), 5), ("spine_04", (1, 0, 0), 5), ("spine_05", (1, 0, 0), 5),
         ("clavicle_l", (0, 1, 0), 5), ("clavicle_r", (0, 1, 0), -5),
         ("clavicle_l", (0, 0, 1), -6), ("clavicle_r", (0, 0, 1), 6),
         ("upperarm_l", (0, 1, 0), 20), ("upperarm_r", (0, 1, 0), -20)]
def pose(rots):
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)
    for b, ax, d in rots:
        pb = arm.pose.bones[b]; prev = pb.rotation_quaternion.copy(); rest = pb.bone.matrix_local.to_quaternion()
        pb.rotation_quaternion = rest.inverted() @ Quaternion(Vector(ax), math.radians(d)) @ rest @ prev
    bpy.context.view_layer.update()
def trees():
    dg = bpy.context.evaluated_depsgraph_get(); out = {}
    for o in (body, car, tro, blo):
        e = o.evaluated_get(dg); m = e.to_mesh()
        out[o.name] = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons])
        if o is body:
            zs = [(o.matrix_world @ v.co).z for v in m.vertices]; print("body z range", min(zs), max(zs))
        if o is car:
            zs = [(o.matrix_world @ v.co).z for v in m.vertices]; print("car z range", min(zs), max(zs))
        if o is tro:
            zs = [(o.matrix_world @ v.co).z for v in m.vertices]; print("tro z top", max(zs))
        if o is blo:
            zs = [(o.matrix_world @ v.co).z for v in m.vertices]; print("blo z range", min(zs), max(zs))
        e.to_mesh_clear()
    return out
for nm, rots in (("A", []), ("R", ROUND)):
    pose(rots); T = trees()
    print("POSE", nm, "neck_01", arm.matrix_world @ arm.pose.bones["neck_01"].head, "spine_05", arm.matrix_world @ arm.pose.bones["spine_05"].head)
    for z in [x / 100 for x in range(80, 128, 2)]:
        row = []
        for ix in range(-30, 31):
            x = ix * 0.005
            best = None
            for k, t in T.items():
                h = t.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
                if h[0] is not None and (best is None or h[3] - 1 < best[1]):
                    best = ({"BodyMesh_3.001":"b","Maria_Cardigan":"C","Maria_Trousers":"T","Maria_Blouse":"L"}[k], h[3] - 1, )
            row.append((best[0][0] if best else "-") )
        # front y of body, card, at x=0
        ys = {}
        for k, t in T.items():
            h = t.ray_cast(Vector((0, -1, z)), Vector((0, 1, 0)), 2); ys[k[6:9] if k.startswith("Maria") else "bod"] = round(h[0].y, 3) if h[0] else None
        print(nm, "z%.2f" % z, "".join(row), ys)


