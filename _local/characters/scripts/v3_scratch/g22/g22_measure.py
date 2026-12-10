# G22 measure: v17 vs v21 at rest, f0, f150, f240.
# poke: signed distance with the sign from the body core axis (closest point on Blouse v16 / Body, outward = horizontal
# direction from the core axis), front-mask verts (w>0), core = rest h 90-112, |x|<12 cm.
# selfx: front-mask tri pairs and whole-mesh tri pairs.  profile: front ray depth at posed x = +-3,5,7,9 cm, h 96-112 step 1.
import bpy, sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g22")
import g17lib as G, g22lib as L
EX = G.P + "export/garments/"
w = np.load(SC + "g17/v17_w.npy"); idx = np.where(w > 0)[0]
SOLE = -0.05525
hh = lambda z: (z - SOLE) * 100.0


def axis_fn(BOV):
    hb_ = hh(BOV[:, 2]); m = np.abs(BOV[:, 0]) < 0.15
    rows = np.arange(70, 135); cy = np.full(len(rows), np.nan)
    for i, r in enumerate(rows):
        s = m & (np.abs(hb_ - r) < 0.5)
        if s.sum() > 10:
            cy[i] = 0.5 * (BOV[s, 1].max() + BOV[s, 1].min())
    ok = ~np.isnan(cy); cy = np.interp(rows, rows[ok], cy[ok])
    return lambda h: np.interp(h, rows, cy)


def axis_sd(tr, pts, ax):
    h = hh(pts[:, 2]); c = np.c_[np.zeros(len(pts)), ax(h), pts[:, 2]]
    u = pts - c; u[:, 2] = 0; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    d = np.full(len(pts), np.nan)
    for i, p in enumerate(pts):
        q, n_, fi, dd = tr.find_nearest(Vector(p), 0.05)
        if q is not None:
            d[i] = float(np.dot(p - np.array(q[:]), u[i]))
    return d


def selfx(CV, T):
    t = BVHTree.FromPolygons([tuple(p) for p in CV], T, all_triangles=True)
    return sum(1 for a, b in t.overlap(t) if a < b and not (set(T[a]) & set(T[b])))


def run(blend):
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
    G.C.reset_pose(arm); bpy.context.view_layer.update()
    V0 = np.array([v.co[:] for v in o.data.vertices]); H0 = hh(V0[:, 2])
    core = (H0[idx] > 90) & (H0[idx] < 112) & (np.abs(V0[idx, 0]) < 0.12)
    out = {}
    for pose in ("rest", "f0", "f150", "f240"):
        if pose == "rest":
            G.C.reset_pose(arm)
        else:
            L.set_ue_pose(arm, int(pose[1:]))
        bpy.context.view_layer.update()
        CV, CT = G.arrays(o, posed=True)
        BOV, BOT = G.arrays(bpy.data.objects["Body"], posed=True); ax = axis_fn(BOV)
        r = {}
        for k in ("Body", "Blouse"):
            tr = G.bvh(*G.arrays(bpy.data.objects[k], posed=True))
            d = axis_sd(tr, CV[idx], ax)
            ok = ~np.isnan(d) & (d > -0.03); c = ok & core
            r[k] = [int((d[ok] < 0).sum()), int((d[c] < 0).sum()), round(float(d[c].min()) * 100, 2)]
        S = set(idx.tolist()); T = [tuple(t) for t in CT if all(x in S for x in t)]
        r["selfx_front"] = selfx(CV, T); r["selfx_all"] = selfx(CV, [tuple(t) for t in CT])
        if pose != "rest":
            tc = BVHTree.FromPolygons([tuple(p) for p in CV], [tuple(t) for t in CT], all_triangles=True)
            prof = {}
            for x in (-9, -7, -5, -3, 3, 5, 7, 9):
                dep = []
                for h in range(96, 113):
                    hit = tc.ray_cast(Vector((x / 100, -1.0, SOLE + h / 100)), Vector((0, 1, 0)), 2.0)
                    dep.append(-hit[0][1] * 100 if hit[0] is not None else np.nan)
                dep = np.array(dep); d2 = np.abs(np.diff(dep, 2))
                prof[x] = round(float(np.nanmax(d2)), 3)
            r["prof_d2max"] = prof
        out[pose] = r
    return V0, out, o


R = {}
V17, R["v17"], _ = run(EX + "v17/v17_work.blend")
V21, R["v21"], o = run(EX + "v21/v21_work.blend")
D = np.linalg.norm(V21 - V17, axis=1) * 100
gi = {g.index: g.name for g in o.vertex_groups}
armw = np.zeros(len(V17))
for v in o.data.vertices:
    for g in v.groups:
        if gi[g.group].startswith(("upperarm", "lowerarm", "hand", "clavicle")):
            armw[v.index] += g.weight
R["move"] = {"max_cm": round(float(D.max()), 3), "n_gt_1mm": int((D > 0.1).sum()),
             "back_y_gt0_max_cm": round(float(D[V17[:, 1] > 0].max()), 3), "sleeve_max_cm": round(float(D[armw > 0.15].max()), 3),
             "outside_front_mask_max_cm": round(float(D[w <= 0].max()), 3)}
json.dump(R, open(SC + "g22/measure22.json", "w"), indent=1)
print("G22M legend: Body/Blouse = [poke all-front, poke core, min clear core cm] (core-axis sign)")
print("G22M move", json.dumps(R["move"]))
for ps in ("rest", "f0", "f150", "f240"):
    print("G22M", ps, "v17", json.dumps(R["v17"][ps]), "| v21", json.dumps(R["v21"][ps]))
