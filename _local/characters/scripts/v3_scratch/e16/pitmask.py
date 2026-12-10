# E16: body hide mask (body UV0) for the two armpit zones, from v16_work.blend body at rest.
# Black = hide (faces whose 3 verts lie in an armpit ball of radius R), white = keep.
# blender -b -P pitmask.py -- <out.png> <R_cm> <res>
import bpy, sys, numpy as np
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
a = sys.argv[sys.argv.index("--") + 1:]
OUT, R, RES = a[0], float(a[1]) / 100.0, int(a[2])
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v16/v16_work.blend")
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]
G.C.reset_pose(arm); bpy.context.view_layer.update()
BV, BT = G.arrays(body)
me = body.data
print("body verts", len(me.vertices), "polys", len(me.polygons), "uv", [u.name for u in me.uv_layers])
hid = np.zeros(len(BV), bool)
for s, sg in (("l", 1), ("r", -1)):
    Ap = G.bone_w(arm, "upperarm_" + s) + np.array([-sg * 0.025, 0, -0.075])
    n0 = hid.sum()
    # extra ball offsets "dx:dz,..." in cm; dx is lateral (away from the midline)
    for it in ["0:0"] + (a[3].split(",") if len(a) > 3 else []):
        dx, dz = (float(v) / 100.0 for v in (it.split(":") if ":" in it else ("0", it)))
        d = np.linalg.norm(BV - (Ap + np.array([sg * dx, 0, dz])), axis=1); hid |= d < R
    print("side", s, "Ap", (Ap * 100).round(1), "n", int(hid.sum() - n0))
print("hidden z range cm", (BV[hid][:, 2].min() * 100).round(1), (BV[hid][:, 2].max() * 100).round(1))
img = np.ones((RES, RES), np.float32)
uvl = me.uv_layers[0].data
me.calc_loop_triangles()
nt = 0; uvmin = np.array([9.0, 9.0]); uvmax = -uvmin
for t in me.loop_triangles:
    vs = list(t.vertices)
    if not hid[vs].all(): continue
    nt += 1
    P = np.array([uvl[l].uv[:] for l in t.loops]); uvmin = np.minimum(uvmin, P.min(0)); uvmax = np.maximum(uvmax, P.max(0))
    Q = P * RES  # pixel space, v up (blender) -> row = RES - v
    x0, y0 = np.floor(Q.min(0)).astype(int) - 1; x1, y1 = np.ceil(Q.max(0)).astype(int) + 1
    xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
    A, B, C = Q
    den = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
    if abs(den) < 1e-12: continue
    w1 = ((B[1] - C[1]) * (xs - C[0]) + (C[0] - B[0]) * (ys - C[1])) / den
    w2 = ((C[1] - A[1]) * (xs - C[0]) + (A[0] - C[0]) * (ys - C[1])) / den
    w3 = 1 - w1 - w2; m = (w1 >= -0.02) & (w2 >= -0.02) & (w3 >= -0.02)
    px = (xs[m] - 0.5).astype(int) % RES; py = (ys[m] - 0.5).astype(int) % RES
    img[py, px] = 0.0
print("tris hidden", nt, "uv range", uvmin.round(3), uvmax.round(3), "black px", int((img == 0).sum()))
im = bpy.data.images.new("pitmask", RES, RES, alpha=False)
px = np.zeros((RES, RES, 4), np.float32); px[..., 0] = px[..., 1] = px[..., 2] = img; px[..., 3] = 1
im.pixels.foreach_set(px.ravel())  # blender rows bottom-up = uv v
im.filepath_raw = OUT; im.file_format = "PNG"; im.save()
print("saved", OUT)
