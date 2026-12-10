# G19 measure: v17 vs v19 cardigan at rest and the true UE poses f0/f150/f240.
# poke = signed dist in (-3 cm, 0) to posed Body / Blouse (v16), on the front-mask verts (w>0). core = h 90-112, |x|<12 cm.
import bpy, sys, json, numpy as np
from mathutils.bvhtree import BVHTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g19")
import g17lib as G, g19lib as L
EX = G.P + "export/garments/"
w = np.load(SC + "g17/v17_w.npy"); idx = np.where(w > 0)[0]
R = {}


def run(blend):
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    G.C.reset_pose(arm); bpy.context.view_layer.update()
    V0 = np.array([v.co[:] for v in o.data.vertices]); H0 = (V0[:, 2] + 0.05525) * 100
    core = (H0[idx] > 90) & (H0[idx] < 112) & (np.abs(V0[idx, 0]) < 0.12)
    out = {}
    for pose in ("rest", "f0", "f150", "f240"):
        if pose == "rest":
            G.C.reset_pose(arm)
        else:
            L.set_ue_pose(arm, int(pose[1:]))
        bpy.context.view_layer.update()
        CV, CT = G.arrays(o, posed=True)
        r = {}
        for k in ("Body", "Blouse"):
            tr = G.bvh(*G.arrays(bpy.data.objects[k], posed=True))
            d, _, _ = G.signed_dist(tr, CV[idx], 0.05)
            ok = ~np.isnan(d) & (d > -0.03)
            c = ok & core
            r[k] = [int((d[ok] < 0).sum()), int((d[c] < 0).sum()), round(float(d[c].min()) * 100, 2), int((d[c] < 0.003).sum())]
        S = set(idx.tolist()); fr = [i for i, t in enumerate(CT) if all(x in S for x in t)]
        T = [tuple(CT[i]) for i in fr]
        t = BVHTree.FromPolygons([tuple(p) for p in CV], T, all_triangles=True)
        r["selfx"] = sum(1 for a, b in t.overlap(t) if a < b and not (set(T[a]) & set(T[b])))
        out[pose] = r
    return V0, out, o


V17, R["v17"], _ = run(EX + "v17/v17_work.blend")
V19, R["v19"], o = run(EX + "v19/v19_work.blend")
D = np.linalg.norm(V19 - V17, axis=1) * 100
gi = {g.index: g.name for g in o.vertex_groups}
armw = np.zeros(len(V17))
for v in o.data.vertices:
    for g in v.groups:
        if gi[g.group].startswith(("upperarm", "lowerarm", "hand")):
            armw[v.index] += g.weight
R["move"] = {"max_cm": round(float(D.max()), 3), "n_gt_1mm": int((D > 0.1).sum()),
             "back_y_gt0_max_cm": float(D[V17[:, 1] > 0].max()), "sleeve_max_cm": float(D[armw > 0.15].max())}
json.dump(R, open(SC + "g19/measure19.json", "w"), indent=1)
print("G19M legend: Body/Blouse = [poke all-front, poke core, min clear core cm, n core <0.3cm]")
print("G19M move", json.dumps(R["move"]))
for ps in ("rest", "f0", "f150", "f240"):
    print("G19M", ps, "v17", json.dumps(R["v17"][ps]), "| v19", json.dumps(R["v19"][ps]))
