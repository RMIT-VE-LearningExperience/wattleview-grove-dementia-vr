import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import v8common as C
bpy.ops.wm.open_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
C.reset_pose(arm)
dg = bpy.context.evaluated_depsgraph_get()
def tree(name):
    ob = bpy.data.objects[name].evaluated_get(dg)
    return BVHTree.FromObject(ob, dg)
cg, bd = tree("Maria_Cardigan_v8"), tree("FitBody")
for x in (0.04, 0.08, 0.11):
    print("x", x)
    for z in np.arange(1.10, 0.74, -0.015):
        h1 = cg.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
        h2 = bd.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
        print("  z %.1f card y %s body y %s" % (z * 100, None if h1[0] is None else round(h1[0].y * 100, 2),
                                                None if h2[0] is None else round(h2[0].y * 100, 2)))
