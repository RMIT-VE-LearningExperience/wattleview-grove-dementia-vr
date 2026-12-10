import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
C.set_pose(arm, "rest")
cd = bpy.data.objects["Maria_Cardigan_v8"]
body = bpy.data.objects["FitBody"]
tc = C.bvh_np(*C.world_mesh(cd)); tb = C.bvh_np(*C.world_mesh(body))
for x in (0.0, 0.05, 0.09, 0.12):
    row = []
    for z in np.arange(0.86, 1.10, 0.01):
        hc = tc.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        hb = tb.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        row.append("%d:%s/%s" % (round(z * 100), "%.1f" % (hc[0].y * 100) if hc[0] else "-", "%.1f" % (hb[0].y * 100) if hb[0] else "-"))
    print("x", x, " ".join(row))
