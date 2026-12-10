import bpy, os, math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
GDIR = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\garments\Maria"
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))
arm = bpy.data.objects["root"]
car = bpy.data.objects["Maria_Cardigan"]; blo = bpy.data.objects["Maria_Blouse"]
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
N0 = arm.data.bones["neck_01"].head_local.copy(); HD = arm.data.bones["head"].head_local.copy()
ax = (HD - N0).normalized()
def radial(p):
    t = (p - N0).dot(ax); c = N0 + ax * t; rv = p - c; return rv.length, math.degrees(math.atan2(rv.x, -rv.y)), t
# angle 0 = front (-y), 90 = left (+x), 180 = back
for ob in (car, blo):
    NBIN = 24; top = [None] * NBIN
    for v in ob.data.vertices:
        p = v.co
        if p.z < 1.10: continue
        r, a, t = radial(p)
        if r > 0.20: continue
        b = int(((a + 7.5) % 360) / 15)
        if top[b] is None or t > top[b][0]: top[b] = (t, r, p.z)
    print("TOP", ob.name, [(i * 15, None if x is None else (round(x[0], 3), round(x[1], 3), round(x[2], 3))) for i, x in enumerate(top)])
    # min radius per angle in t bands
    for tb in (-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06):
        mr = [None] * NBIN
        for v in ob.data.vertices:
            r, a, t = radial(v.co)
            if abs(t - tb) > 0.01 or r > 0.2: continue
            b = int(((a + 7.5) % 360) / 15)
            if mr[b] is None or r < mr[b]: mr[b] = r
        print("MINR", ob.name, "t%.2f" % tb, [None if x is None else round(x, 3) for x in mr])
# 3f blouse collar attribute / materials
print("BLO attrs", [a.name for a in blo.data.attributes])
