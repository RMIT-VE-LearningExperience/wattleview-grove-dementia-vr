"""Look at the body: renders (rest + armsdown), neck opening, trunk edge lengths. blender -b -P look_body.py -- <body.fbx> <outdir>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C
import bpy, bmesh
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
arm, body = C.load_body(a[0])
out = a[1]; os.makedirs(out, exist_ok=True)
L = C.landmarks(arm, body)
for k, v in L.items():
    if k != "P":
        print("L", k, [round(c * 100, 1) for c in v] if hasattr(v, "__len__") else round(v * 100, 1))
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
bnd = [e for e in bm.edges if e.is_boundary]
vs = {v for e in bnd for v in e.verts}
neck = [v.co for v in vs if v.co.z > 1.0]
print("neck boundary verts", len(neck))
for ang in range(0, 360, 30):
    import math
    best = None
    for p in neck:
        a_ = math.degrees(math.atan2(p.x, -p.y)) % 360
        if abs((a_ - ang + 180) % 360 - 180) < 12:
            if best is None or p.z < best.z:
                best = p
    if best: print("neck opening az %3d: z %.1f x %.1f y %.1f" % (ang, best.z * 100, best.x * 100, best.y * 100))
# trunk edge length
el = [e.calc_length() for e in bm.edges if 0.8 < (e.verts[0].co.z) < 1.15 and abs(e.verts[0].co.x) < 0.15]
el.sort(); print("trunk edge median %.2f cm p90 %.2f" % (el[len(el)//2] * 100, el[len(el)*9//10] * 100))
el = [e.calc_length() for e in bm.edges if 0.2 < (e.verts[0].co.z) < 0.7]
el.sort(); print("leg edge median %.2f cm" % (el[len(el)//2] * 100))
C.setup_render("WORKBENCH", 1000)
body.data.materials.clear(); body.data.materials.append(C.flat_mat("Skin", C.COL["body"]))
for pose in ("rest", "armsdown", "rforearm90"):
    info = C.set_pose(arm, pose); print("POSE", pose, info)
    for v in ("front", "left", "back"):
        C.shoot(os.path.join(out, "body_%s_%s.png" % (pose, v)), v, (0, 0, 0.62), 1.45, 1000, 0.6)
C.reset_pose(arm)
for v in ("front", "left", "tq"):
    C.shoot(os.path.join(out, "neck_%s.png" % v), v, (0, 0, 1.14), 0.4, 800, 1.0)
