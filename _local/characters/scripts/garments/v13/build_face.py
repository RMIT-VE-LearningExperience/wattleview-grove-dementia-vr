"""Build a stand-in for the UE Face mesh neck zone from the R3N vertex dump (no topology in the dump):
points (Blender metres, map x, -y, z, x0.01 - exact fit on the body dump, err 1e-7 m) -> neck zone h < 0.06
-> 2D Delaunay in (azimuth, t = h - (r - 0.04)) with wrap -> drop long triangles -> orient outward.
Writes garments/v13/face_neck.npz: V (n,3), T (m,3), seam (face seam vert ids from pairs_R3N, local ids), D (dist to seam).
blender -b --factory-startup -P build_face.py -- <blend with root armature>"""
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from mathutils.kdtree import KDTree
D = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/d"
OUT = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/garments/v13"
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=src)
arm = bpy.data.objects["root"]
UF = np.fromfile(os.path.join(D, "R3N_Face_X.f64")).reshape(-1, 3)
F = UF * np.array([1, -1, 1]) * 0.01
pairs = json.load(open(os.path.join(D, "pairs_R3N.json")))
O = np.array(arm.matrix_world @ arm.data.bones["neck_01"].head_local)
AX = np.array(((arm.matrix_world @ arm.data.bones["neck_02"].head_local) - Vector(O)).normalized())
EF = np.array([0, -1, 0]) - AX * AX[1] * -1; EF = EF / np.linalg.norm(EF); EX = np.array([1, 0, 0.])
q = F - O; h = q @ AX; rr = q - np.outer(h, AX); r = np.linalg.norm(rr, axis=1)
th = np.degrees(np.arctan2(rr @ EX, rr @ EF))
sel = np.nonzero((h < 0.06) & (r > 0.02))[0]
print("neck pts", len(sel))
loc = {g: i for i, g in enumerate(sel)}
t2 = h[sel] - (r[sel] - 0.04)
th2 = th[sel]
# wrap copies
P2 = []; idx = []
for i in range(len(sel)):
    P2.append((th2[i] / 100.0, t2[i] * 10)); idx.append(i)   # scale: 100 deg ~ 1 unit, 10 cm t ~ 1 unit
    if th2[i] > 140: P2.append(((th2[i] - 360) / 100.0, t2[i] * 10)); idx.append(i)
    if th2[i] < -140: P2.append(((th2[i] + 360) / 100.0, t2[i] * 10)); idx.append(i)
res = delaunay_2d_cdt([Vector(p) for p in P2], [], [], 0, 1e-9)
vco, edges, faces, orig_v = res[0], res[1], res[2], res[3]
V = F[sel]
T = []
seen = set()
for f in faces:
    ov = []
    for vi in f:
        o = orig_v[vi]
        ov.append(idx[o[0]] if o else None)
    if None in ov or len(set(ov)) < 3: continue
    cth = np.mean([vco[vi][0] for vi in f]) * 100
    if not (-180 <= cth < 180): continue
    a, b, c = ov
    L = max(np.linalg.norm(V[a] - V[b]), np.linalg.norm(V[b] - V[c]), np.linalg.norm(V[c] - V[a]))
    if L > 0.02: continue
    key = tuple(sorted(ov))
    if key in seen: continue
    seen.add(key)
    # orient outward: normal . (radial + 0.7 up) > 0
    n = np.cross(V[b] - V[a], V[c] - V[a]); cen = (V[a] + V[b] + V[c]) / 3
    qq = cen - O; rad = qq - AX * (qq @ AX); rad /= max(np.linalg.norm(rad), 1e-9)
    ref = rad + 0.7 * AX
    if n @ ref < 0: b, c = c, b
    T.append((a, b, c))
T = np.array(T)
seam = np.array([loc[g] for g in pairs["face"] if g in loc])
kd = KDTree(len(seam))
for j, i in enumerate(seam): kd.insert(Vector(V[i]), j)
kd.balance()
Dst = np.array([kd.find(Vector(p))[2] for p in V])
print("tris", len(T), "seam", len(seam), "of", len(pairs["face"]))
np.savez(os.path.join(OUT, "face_neck.npz"), V=V, T=T, seam=seam, D=Dst)
# quick mesh for a look
me = bpy.data.meshes.new("FaceNeck"); me.from_pydata(V.tolist(), [], T.tolist()); me.update()
ob = bpy.data.objects.new("FaceNeck", me); bpy.context.scene.collection.objects.link(ob)
import bmesh
bm = bmesh.new(); bm.from_mesh(me)
nb = sum(1 for e in bm.edges if e.is_boundary); nm = sum(1 for e in bm.edges if not e.is_manifold)
print("boundary edges", nb, "non-manifold", nm)
