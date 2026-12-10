"""probe the neck zone of a garment blend: body seam, FitBody, collar, cardigan, blouse per azimuth (neck frame)."""
import bpy, sys, bmesh, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=src)
arm = bpy.data.objects["root"]
print("OBJS", [(o.name, o.type, len(o.data.vertices) if o.type == 'MESH' else 0, [m.name for m in o.data.materials] if o.type == 'MESH' else None) for o in bpy.data.objects])
def bh(n): return arm.matrix_world @ arm.data.bones[n].head_local
for n in ("spine_05", "neck_01", "neck_02", "head", "clavicle_l"):
    print("BONE", n, [round(c, 4) for c in bh(n)])
O = bh("neck_01"); AX = (bh("neck_02") - O).normalized()
EF = (Vector((0, -1, 0)) - AX * AX.dot(Vector((0, -1, 0)))).normalized(); EX = Vector((1, 0, 0))
print("AX", AX, "EF", EF)
def npolar(p):
    q = Vector(p) - O; h = q.dot(AX); r = q - AX * h
    return h, r.length, math.degrees(math.atan2(r.dot(EX), r.dot(EF))) % 360
def mesh_np(o):
    a = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
body = bpy.data.objects["Body"]; fit = bpy.data.objects["FitBody"]
bm = bmesh.new(); bm.from_mesh(body.data)
seam = [npolar(v.co) for v in bm.verts if v.is_boundary and v.co.z > 1.1]
print("BODY seam n", len(seam))
fbm = bmesh.new(); fbm.from_mesh(fit.data); ft = BVHTree.FromBMesh(fbm)
bt = BVHTree.FromBMesh(bm)
def ndir(th):
    t = math.radians(th); return EF * math.cos(t) + EX * math.sin(t)
def per_az(lst, th, w=5):
    s = [x for x in lst if min(abs(x[2] - th), 360 - abs(x[2] - th)) < w]
    return s
bl = bpy.data.objects["Blouse"]; car = bpy.data.objects["Cardigan"]
XB = mesh_np(bl); XC = mesh_np(car)
MB = np.zeros(len(XB), int) - 1
for p in bl.data.polygons:
    for v in p.vertices: MB[v] = p.material_index
PB = [npolar(x) for x in XB]; PC = [npolar(x) for x in XC]
col = [p for p, m in zip(PB, MB) if m == 1]
blb = [p for p, m in zip(PB, MB) if m == 0 and -0.12 < p[0] < 0.05 and p[1] < 0.14]
crd = [p for p in PC if -0.12 < p[0] < 0.05 and p[1] < 0.14]
print("th | seam h r | fit r@seam | body r h-2 | collar hmin hmax rmin | card hmax r@hmax | blouse hmax")
for th in range(0, 360, 10):
    s = per_az(seam, th)
    sh = np.mean([x[0] for x in s]) if s else float('nan'); sr = np.mean([x[1] for x in s]) if s else float('nan')
    def rc(tree, h):
        p = O + AX * h; hit = tree.ray_cast(p, ndir(th), 0.3); return hit[3] if hit[0] is not None else float('nan')
    c = per_az(col, th, 2); cb = per_az(crd, th, 3); bb = per_az(blb, th, 3)
    ch = (min(x[0] for x in c), max(x[0] for x in c), min(x[1] for x in c)) if c else (np.nan,) * 3
    cm = max(cb, key=lambda x: x[0]) if cb else (np.nan, np.nan, 0)
    bm_ = max(x[0] for x in bb) if bb else np.nan
    print("%3d | %6.3f %5.3f | %5.3f | %5.3f | %6.3f %6.3f %5.3f | %6.3f %5.3f | %6.3f" % (
        th, sh, sr, rc(ft, sh if sh == sh else 0), rc(bt, -0.02), ch[0], ch[1], ch[2], cm[0], cm[1], bm_))
# FitBody extents
F = mesh_np(fit); print("FIT z range", F[:, 2].min(), F[:, 2].max(), "n", len(F))
Bz = mesh_np(body); print("BODY z max", Bz[:, 2].max())
