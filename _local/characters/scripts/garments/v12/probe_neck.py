import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
f = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.data.objects:
    if o.type == 'MESH':
        P = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
        print("OBJ", o.name, len(P), "zmax %.3f" % P[:, 2].max() if len(P) else "")
def loops(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    import v9lib as V
    out = []
    for lp in V.boundary_loops(bm):
        vs = [v.co.copy() for v in V.ordered_loop(lp)]
        out.append(np.array([v[:] for v in vs]))
    bm.free(); return out
for name in ("Cardigan", "Blouse", "FitBody"):
    o = bpy.data.objects.get(name)
    if not o: continue
    for L in loops(o):
        if L[:, 2].max() > 1.10:
            az = np.degrees(np.arctan2(L[:, 0], -(L[:, 1])))
            print(name, "loop n", len(L), "z %.3f..%.3f" % (L[:, 2].min(), L[:, 2].max()))
            for a in (180, 150, 120, 90, 60, -90, -150):
                i = np.argmin(np.abs(((az - a + 180) % 360) - 180))
                print("   az %4d  x %.3f y %.3f z %.3f  r %.3f" % (a, L[i, 0], L[i, 1], L[i, 2], math.hypot(L[i, 0], L[i, 1])))
o = bpy.data.objects.get("FitBody")
P = np.array([v.co[:] for v in o.data.vertices])
for z in np.arange(1.10, 1.24, 0.01):
    m = np.abs(P[:, 2] - z) < 0.004
    if m.sum(): print("fit z %.2f xmax %.3f ymin %.3f ymax %.3f  |x|<0.03 ymax %s" % (z, P[m, 0].max(), P[m, 1].min(), P[m, 1].max(), P[m & (np.abs(P[:,0])<0.03), 1].max() if (m & (np.abs(P[:,0])<0.03)).any() else None))
