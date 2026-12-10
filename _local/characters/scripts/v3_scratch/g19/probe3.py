import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g19")
import g17lib as G, g19lib as L
EX = G.P + "export/garments/"
w = np.load(SC + "g17/v17_w.npy"); S = set(np.where(w > 0)[0].tolist())
pose = sys.argv[-1]
def pairs(blend):
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    if pose == "rest": G.C.reset_pose(arm)
    else: L.set_ue_pose(arm, int(pose[1:]))
    bpy.context.view_layer.update()
    CV, CT = G.arrays(o, posed=True)
    me = o.data; me.calc_loop_triangles(); MI = np.array([t.material_index for t in me.loop_triangles])
    fr = [i for i, t in enumerate(CT) if all(x in S for x in t)]
    T = [tuple(CT[i]) for i in fr]
    t = BVHTree.FromPolygons([tuple(p) for p in CV], T, all_triangles=True)
    P = set()
    for a, b in t.overlap(t):
        if a < b and not (set(T[a]) & set(T[b])):
            P.add((tuple(sorted(T[a])), tuple(sorted(T[b]))))
    mi = {tuple(sorted(CT[i])): MI[i] for i in fr}
    return P, mi, CV
P17, mi, _ = pairs(EX + "v17/v17_work.blend")
P19, _, CV = pairs(EX + "v19/v19_work.blend")
new = P19 - P17; gone = P17 - P19
print("P3", pose, "v17", len(P17), "v19", len(P19), "new", len(new), "gone", len(gone))
from collections import Counter
print("P3 new mats", Counter((mi[a], mi[b]) for a, b in new).most_common(6))
H = [round((CV[list(a)][:, 2].mean() + 0.05525) * 100) for a, b in new]
X = [round(CV[list(a)][:, 0].mean() * 100) for a, b in new]
print("P3 new h", Counter(H).most_common(12)); print("P3 new x", Counter(X).most_common(12))
