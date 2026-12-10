# G18 measure: v17 vs v18 cardigan. Zero-move check on back/sleeves, front clearance and pokes per pose, rest self-crossing.
import bpy, sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
P = G.P; EX = P + "export/garments/"; SC = P + "scripts/v3_scratch/g17/"
sel = np.load(SC + "v18_sel.npy") if np.load(SC + "v18_sel.npy").dtype != bool else np.where(np.load(SC + "v18_sel.npy"))[0]
R = {"n_sel": int(len(sel))}


def pose_to(arm, pose):
    if pose == "rest":
        G.C.reset_pose(arm)
    else:
        G.set_named_pose(arm, "test2")
        if pose != "test2":
            dd = (-1.0 if pose[4] == "m" else 1.0) * float(pose[5:])
            for n, f in (("spine_03", 10 / 30), ("spine_04", 12 / 30), ("spine_05", 8 / 30)):
                G.rot_bone_world(arm, n, (1, 0, 0), dd * f)
    bpy.context.view_layer.update()


def run(tag, blend):
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    G.C.reset_pose(arm); bpy.context.view_layer.update()
    V0 = np.array([v.co[:] for v in o.data.vertices])
    H0 = (V0[:, 2] + 0.05525) * 100
    core = (H0[sel] > 86) & (H0[sel] < 114) & (np.abs(V0[sel, 0]) < 0.16)
    out = {}
    for pose in ("rest", "test2", "flexm4", "flexp4", "flexp8"):
        pose_to(arm, pose)
        CV, CT = G.arrays(o, posed=True)
        r = {}
        for k in ("Body", "Blouse"):
            tr = G.bvh(*G.arrays(bpy.data.objects[k], posed=True))
            d, _, _ = G.signed_dist(tr, CV[sel], 0.05)
            ok = ~np.isnan(d) & (d > -0.03)
            r[k] = {"poke": int((d[ok] < 0).sum()), "lt_0p2cm": int((d[ok] < 0.002).sum()), "min_cm": round(float(d[ok].min()) * 100, 2)}
            c = ok & core
            r[k + "_core"] = {"poke": int((d[c] < 0).sum()), "lt_0p2cm": int((d[c] < 0.002).sum()), "min_cm": round(float(d[c].min()) * 100, 2),
                              "poke_h": np.round(H0[sel][c & (d < 0)], 0).astype(int).tolist()[:12]}
        if pose in ("rest", "test2"):
            S = set(sel.tolist()); fr = [i for i, t in enumerate(CT) if all(x in S for x in t)]
            T = [tuple(CT[i]) for i in fr]
            t = BVHTree.FromPolygons([tuple(p) for p in CV], T, all_triangles=True)
            n = 0
            for a, b in t.overlap(t):
                if a < b and not (set(T[a]) & set(T[b])):
                    n += 1
            r["self_cross_tris"] = n
        out[pose] = r
    G.C.reset_pose(arm)
    return V0, out


V16, R["v17"] = run("v17", EX + "v17/v17_work.blend")
V17, R["v18"] = run("v18", EX + "v18/v18_work.blend")
o = bpy.data.objects["Cardigan"]
D = np.linalg.norm(V17 - V16, axis=1) * 100
mask = np.zeros(len(V16), bool); mask[sel] = True
gi = {g.index: g.name for g in o.vertex_groups}
armw = np.zeros(len(V16))
for v in o.data.vertices:
    for g in v.groups:
        if gi[g.group].startswith(("upperarm", "lowerarm", "hand")):
            armw[v.index] += g.weight
back = V16[:, 1] > 0.0
R["move"] = {"max_cm": round(float(D.max()), 2), "mean_sel_cm": round(float(D[mask].mean()), 3), "n_gt_1mm": int((D > 0.1).sum()),
             "max_outside_sel_cm": float(D[~mask].max()), "back_y_gt0_max_cm": float(D[back].max()),
             "sleeve_armw_gt0p15_max_cm": float(D[armw > 0.15].max()), "n_back": int(back.sum()), "n_sleeve": int((armw > 0.15).sum())}
json.dump(R, open(SC + "measure18.json", "w"), indent=1)
print("G18M", json.dumps({k: R[k] for k in ("move",)}))
for t in ("v17", "v18"):
    for ps in R[t]:
        print("G18M", t, ps, json.dumps({k: R[t][ps][k] for k in R[t][ps] if k.endswith("core") or k == "self_cross_tris"}))
