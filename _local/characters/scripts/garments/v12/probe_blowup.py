"""Probe: where is a draped garment far from (or inside) the fit body?  -- <blend> <object>"""
import sys, bpy
import numpy as np
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.open_mainfile(filepath=a[0])
fb = bpy.data.objects["FitBody"]
dg = bpy.context.evaluated_depsgraph_get()
T = BVHTree.FromObject(fb, dg)
ob = bpy.data.objects[a[1]]
far, inside = [], []
for v in ob.data.vertices:
    loc, n, i, d = T.find_nearest(v.co, 1.0)
    s = (v.co - loc).dot(n)
    if d > 0.05:
        far.append((round(d * 100, 1), [round(x * 100, 1) for x in v.co]))
    if s < -0.002:
        inside.append((round(-s * 100, 1), [round(x * 100, 1) for x in v.co]))
far.sort(reverse=True); inside.sort(reverse=True)
print("RES far>5cm", len(far), far[:12])
print("RES inside>2mm", len(inside), inside[:12])
z = np.array([v.co.z for v in ob.data.vertices])
print("RES z range", round(z.min() * 100, 1), round(z.max() * 100, 1))
