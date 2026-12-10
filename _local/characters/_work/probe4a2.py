import bpy, bmesh, os, math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
GDIR = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\garments\Maria"
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))
arm = bpy.data.objects["root"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car = bpy.data.objects["Maria_Cardigan"]; tro = bpy.data.objects["Maria_Trousers"]; blo = bpy.data.objects["Maria_Blouse"]
bm = bmesh.new(); bm.from_mesh(body.data)
be = [e for e in bm.edges if e.is_boundary and min(v.co.z for v in e.verts) > 1.1]
pts = sorted({(round(v.co.x, 3), round(v.co.y, 3), round(v.co.z, 3)) for e in be for v in e.verts}, key=lambda p: math.atan2(p[0], p[1]))
print("NECKLOOP n", len(pts))
for p in pts[::max(1, len(pts) // 36)]:
    print("NL", p, "ang", round(math.degrees(math.atan2(p[0], p[1]))))
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
print("bones", {n: tuple(round(c, 3) for c in arm.matrix_world @ arm.data.bones[n].head_local) for n in ("spine_05", "neck_01", "neck_02", "head", "clavicle_l")})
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
def tree(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
for nm, rots in (("A", []), ("R", ROUND)):
    pose(rots); tc, tb, tt = tree(car), tree(body), tree(tro)
    for z in [x / 200 for x in range(150, 250, 4)]:
        # cardigan edge: scan x outward from 0, first x where the front ray hits the cardigan before the body
        res = []
        for sgn in (-1, 1):
            edge = None
            for k in range(0, 40):
                x = sgn * k * 0.0025
                hc = tc.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
                hb = tb.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
                if hc[0] is not None and hc[0].y < 0 and (hb[0] is None or hc[3] < hb[3]):
                    edge = x; break
            res.append(edge)
        info = []
        for x in (0.0, 0.04, 0.06, 0.08):
            hc = tc.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
            hb = tb.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
            ht = tt.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 2)
            info.append("x%.2f b%s c%s t%s" % (x, None if hb[0] is None else round(hb[0].y, 3), None if hc[0] is None else round(hc[0].y, 3), None if ht[0] is None else round(ht[0].y, 3)))
        print(nm, "z%.3f edges" % z, res, " | ".join(info))
