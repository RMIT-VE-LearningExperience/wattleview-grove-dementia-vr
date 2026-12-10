import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, json
from mathutils import Vector
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
cd = bpy.data.objects["Maria_Cardigan_v8"]
me = cd.data
raw = np.array([v.co[:] for v in me.vertices]) @ np.array(cd.matrix_world.to_3x3()).T + np.array(cd.matrix_world.translation)
C.set_pose(arm, "rest")
co, tri = C.world_mesh(cd)
hem = 0.756
for name, X in (("raw", raw), ("posed_rest", co)):
    m = (np.abs(X[:, 0]) < 0.2)
    low = X[m & (X[:, 2] < hem - 0.004)]
    print(name, "verts below hem-0.4cm (|x|<20):", len(low), "min z", np.round(low[:, 2].min() * 100, 1) if len(low) else None)
    if len(low):
        print(" sample", np.round(low[np.argsort(low[:, 2])[:8]] * 100, 1).tolist())
d = np.linalg.norm(co - raw, axis=1)
print("rest pose vs raw displacement: max %.2f cm p95 %.2f cm" % (d.max() * 100, np.percentile(d, 95) * 100))
# fine profile
tc = C.bvh_np(co, tri)
for x in (0.05, 0.09, 0.12, 0.15, 0.17):
    row = []
    for z in np.arange(0.90, 1.02, 0.004):
        hc = tc.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        row.append("%.1f" % (hc[0].y * 100) if hc[0] else "-")
    print("x", x, " ".join(row))
