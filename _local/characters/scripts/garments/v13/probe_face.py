"""fit the UE body vertex dump (R3N_Body_X.f64, cm) onto the Blender Body mesh, apply the same map to the face dump,
write face points in Blender metres (face_pts.npy) and print the neck-zone profile per azimuth."""
import bpy, sys, os, math, json, itertools
import numpy as np
from mathutils import Vector
D = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/d"
OUT = r"C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/garments/v13"
src = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.open_mainfile(filepath=src)
body = bpy.data.objects["Body"]; arm = bpy.data.objects["root"]
dg = bpy.context.evaluated_depsgraph_get()
P = np.array([body.matrix_world @ v.co for v in body.data.vertices])
UB = np.fromfile(os.path.join(D, "R3N_Body_X.f64")).reshape(-1, 3)
UF = np.fromfile(os.path.join(D, "R3N_Face_X.f64")).reshape(-1, 3)
print("blender body", P.shape, "ue body", UB.shape, "face", UF.shape)
print("ue body range", UB.min(0), UB.max(0)); print("bl body range", P.min(0), P.max(0))
best = None
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        Q = UB[:, perm] * np.array(sg) * 0.01
        if len(Q) == len(P):
            e = np.abs(Q - P).mean()
            if best is None or e < best[0]: best = (e, perm, sg)
print("best direct", best)
best = best or (0.0, (0, 1, 2), (1, -1, 1))
e, perm, sg = best
Q = UB[:, perm] * np.array(sg) * 0.01
from mathutils.kdtree import KDTree
kd = KDTree(len(P))
for i, p in enumerate(P): kd.insert(Vector(p), i)
kd.balance()
err = np.array([kd.find(Vector(q))[2] for q in Q[::20]]); print("nearest err mean/max", err.mean(), err.max())
t = np.zeros(3)
F = UF[:, perm] * np.array(sg) * 0.01 + t
np.save(os.path.join(OUT, "face_pts.npy"), F)
json.dump({"perm": perm, "sign": sg, "shift": list(map(float, t)), "err_mean": float(e)}, open(os.path.join(OUT, "face_map.json"), "w"))
pairs = json.load(open(os.path.join(D, "pairs_R3N.json")))
print("pairs json", str(pairs)[:300])
O = arm.matrix_world @ arm.data.bones["neck_01"].head_local
AX = ((arm.matrix_world @ arm.data.bones["neck_02"].head_local) - O).normalized()
EF = (Vector((0, -1, 0)) - AX * AX.dot(Vector((0, -1, 0)))).normalized(); EX = Vector((1, 0, 0))
def pol(X):
    q = X - np.array(O); h = q @ np.array(AX); rr = q - np.outer(h, np.array(AX))
    return h, np.linalg.norm(rr, axis=1), np.degrees(np.arctan2(rr @ np.array(EX), rr @ np.array(EF))) % 360
hF, rF, tF = pol(F); hB, rB, tB = pol(P)
print("face h range", hF.min(), hF.max())
fit = bpy.data.objects["FitBody"]
import bmesh
from mathutils.bvhtree import BVHTree
bm = bmesh.new(); bm.from_mesh(fit.data); ft = BVHTree.FromBMesh(bm)
print("th | face hmin | face r at h bins (-0.04 .. 0.04 step 0.01) | fit r same bins")
for a in range(0, 360, 15):
    s = np.minimum(np.abs(tF - a), 360 - np.abs(tF - a)) < 4
    row = []; frow = []
    for hb in np.arange(-0.06, 0.045, 0.01):
        m = s & (np.abs(hF - hb) < 0.004)
        row.append("%5.3f" % rF[m].max() if m.any() else "  -  ")
        p = O + AX * hb; d = EF * math.cos(math.radians(a)) + EX * math.sin(math.radians(a))
        hit = ft.ray_cast(p, d, 0.3); frow.append("%5.3f" % hit[3] if hit[0] is not None else "  -  ")
    print("%3d | %6.3f | %s | %s" % (a, hF[s].min() if s.any() else np.nan, " ".join(row), " ".join(frow)))
