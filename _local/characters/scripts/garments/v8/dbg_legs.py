import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
tr = bpy.data.objects["Maria_Trousers_v8"]
for pose in ("rest", "narrow"):
    C.set_pose(arm, pose)
    co, tri = C.world_mesh(tr)
    zc = 0.641
    cen = co[tri].mean(1)
    for sg in (1, -1):
        tx = co[tri][:, :, 0]
        sel = (cen[:, 0] * sg < 0) & (cen[:, 2] < zc - 0.01) & ~((tx.min(1) < 0) & (tx.max(1) > 0))
        idx = np.where(sel)[0]
        t = BVHTree.FromPolygons([tuple(map(float, p)) for p in co], [tuple(map(int, x)) for x in tri[sel]])
        pts = co[(np.sign(co[:, 0]) == sg) & (co[:, 2] < zc - 0.01)]
        n_bad = 0
        for p in pts:
            loc, n, i, d = t.find_nearest(Vector(p), 0.05)
            if loc is not None and (Vector(p) - loc).dot(n) < 0:
                n_bad += 1
                if n_bad <= 4:
                    fc = cen[idx[i]]
                    print(pose, sg, "p", np.round(np.array(p) * 100, 1), "loc", np.round(np.array(loc) * 100, 1),
                          "n", np.round(np.array(n), 2), "face c", np.round(fc * 100, 1), "d %.2f" % (d * 100))
        print(pose, sg, "bad", n_bad)
