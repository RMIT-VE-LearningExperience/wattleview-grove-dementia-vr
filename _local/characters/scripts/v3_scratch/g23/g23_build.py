# G23: blouse v20 from v16. Collar island ONLY (connected component of M_collar). All other verts stay at v16.
# 1) angle remap about the neck_01 vertical axis (collar island only, weight 1) -> closes the neckline.
# 2) push-out vs face (neck) + body in the true pose (rest, f0, f150, f240), mapped to rest by inverse LBS,
#    displacement field smoothed spatially over the island (rest kd-tree, Gaussian) -> no flap, wing moves with stand.
import bpy, sys, os, json, math, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g23")
import g23lib as L

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PHI_EDGE_TO = float(A[0]) if len(A) > 0 else 0.4
CLR = float(A[1]) if len(A) > 1 else 0.004
RAD = float(A[2]) if len(A) > 2 else 0.012
NIT = int(A[3]) if len(A) > 3 else 14
FR = [None, 0, 150, 240]
arm, O, D = L.setup()
bl = O["blouse"]; V0 = D["blouse"]["V"].copy(); n = len(V0)
LOG = {"args": [PHI_EDGE_TO, CLR, RAD, NIT]}

bm = bmesh.new(); bm.from_mesh(bl.data); bm.verts.ensure_lookup_table()
lab = -np.ones(n, int); k = 0
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = k
    while st:
        a = st.pop()
        for e in a.link_edges:
            o = e.other_vert(a)
            if lab[o.index] < 0: lab[o.index] = k; st.append(o)
    k += 1
mi = np.zeros(n, int)
for p in bl.data.polygons:
    for vi in p.vertices: mi[vi] = p.material_index
cl_id = np.argmax(np.bincount(lab[mi == 1], minlength=k))
isl = lab == cl_id
c_ = np.array(arm.data.bones["neck_01"].head_local)
PLH = float(A[4]) if len(A) > 4 else 0.015
ZB = c_[2] - 0.05
sizes = np.bincount(lab)
plid = [i for i in range(k) if sizes[i] > 300 and i != cl_id and (mi[lab == i] == 0).all() and np.abs(V0[lab == i, 0]).max() < 0.03]
pl = (lab == plid[0]) & (V0[:, 2] > ZB)
LOG["placket_top_verts"] = int(pl.sum())
colm = isl.copy()
isl = isl | pl
idx = np.nonzero(isl)[0]
LOG["island_verts"] = int(isl.sum())
E = np.array([(e.verts[0].index, e.verts[1].index) for e in bm.edges])

c = np.array(arm.data.bones["neck_01"].head_local)
th = np.degrees(np.arctan2(V0[:, 0] - c[0], -(V0[:, 1] - c[1])))
z = V0[:, 2]
cf = colm & (np.abs(z - (c[2] - 0.02)) < 0.025) & (np.abs(th) < 60)
eL = th[cf & (th > 0)].min(); eR = -th[cf & (th < 0)].max()
LOG["edge_deg_L_R"] = [float(eL), float(eR)]


def remap(t, e, e2):
    a = np.abs(t); s = np.sign(t)
    return s * np.where(a >= e, e2 + (a - e) * (180 - e2) / (180 - e), a * e2 / e)


thn = th.copy()
for side, e in ((1, eL), (-1, eR)):
    s = (np.sign(th) == side)
    thn[s] = remap(th[s], e, PHI_EDGE_TO)
ang = np.radians(thn - th)
u = V0[:, 0] - c[0]; w = -(V0[:, 1] - c[1])
u2 = u * np.cos(ang) + w * np.sin(ang); w2 = -u * np.sin(ang) + w * np.cos(ang)
V1 = V0.copy()
V1[colm, 0] = c[0] + u2[colm]; V1[colm, 1] = c[1] - w2[colm]
zt = V0[pl, 2].max(); tt = np.clip((V0[pl, 2] - ZB) / (zt - ZB), 0, 1); tt = tt * tt * (3 - 2 * tt)
from mathutils.bvhtree import BVHTree
tb0 = L.bvh(D["face"]["V"], D["face"]["T"]); tb1 = L.bvh(D["body"]["V"], D["body"]["T"])
for j, i in enumerate(np.nonzero(pl)[0]):
    off = None
    for t in (tb0, tb1):
        loc, nr, fi, d = t.find_nearest(Vector(V0[i]), 0.05)
        if loc is not None and (off is None or d < off[0]): off = (d, (Vector(V0[i]) - loc).dot(nr))
    q = V0[i] + np.array([0, 0, PLH * tt[j]])
    best = None
    for t in (tb0, tb1):
        loc, nr, fi, d = t.find_nearest(Vector(q), 0.05)
        if loc is not None and (best is None or d < best[0]): best = (d, np.array(loc[:]), np.array(nr[:]))
    if best is not None and off is not None:
        qq = best[1] + best[2] * max(off[1], CLR)
        V1[i] = V0[i] + tt[j] * (qq - V0[i]) if tt[j] < 1 else qq
LOG["remap_max_cm"] = float(np.linalg.norm(V1 - V0, axis=1).max() * 100)

# spatial smoothing operator over the island (rest positions)
kd = KDTree(len(idx))
for j, i in enumerate(idx): kd.insert(Vector(V0[i]), j)
kd.balance()
rows, cols, ws = [], [], []
for j, i in enumerate(idx):
    for co, jj, d in kd.find_range(Vector(V0[i]), RAD):
        if lab[idx[jj]] != lab[i]: continue
        rows.append(j); cols.append(jj); ws.append(math.exp(-(d / (RAD * 0.5)) ** 2))
rows = np.array(rows); cols = np.array(cols); ws = np.array(ws)
wsum = np.bincount(rows, weights=ws, minlength=len(idx))


def smooth(F):
    out = np.zeros_like(F)
    for d in range(3):
        out[:, d] = np.bincount(rows, weights=ws * F[cols, d], minlength=len(idx)) / wsum
    return out


Wb = D["blouse"]["W"]
_, Wm, names = L.lbs(V0, Wb, L.skin_mats(None))
TR = {}
for fr in FR:
    X = L.pose_all(D, fr, tags=("body", "face"))
    TR[fr] = (L.bvh(X["body"], D["body"]["T"]), L.bvh(X["face"], D["face"]["T"]))


def sd(tree, p, maxd=0.03):
    loc, nr, fi, d = tree.find_nearest(Vector(p), maxd)
    if loc is None: return None
    return (Vector(p) - loc).dot(nr), np.array(nr[:])


Dp = np.zeros((len(idx), 3))
Vr = V1.copy()
for it in range(NIT):
    corr = np.zeros((len(idx), 3)); hit = 0
    for fr in FR:
        S = L.skin_mats(fr); Vr[idx] = V1[idx] + Dp
        X = L.lbs(Vr, Wb, S)[0]; Am = L.lbs_mats(Wm, names, S)
        tb, tf = TR[fr]
        for j, i in enumerate(idx):
            best = None
            for t in (tf, tb):
                r = sd(t, X[i])
                if r is not None and (best is None or r[0] < best[0]): best = r
            if best is None or best[0] >= CLR: continue
            dp = (CLR - best[0]) * best[1]
            dr = np.linalg.solve(Am[i, :3, :3], dp)
            if np.linalg.norm(dr) > np.linalg.norm(corr[j]): corr[j] = dr
            hit += 1
    print("PUSH", it, hit, np.linalg.norm(corr, axis=1).max() * 100, flush=True)
    LOG.setdefault("push", []).append([it, hit, float(np.linalg.norm(corr, axis=1).max() * 100)])
    if hit == 0: break
    # overshoot a little so the smoothed field still clears, then smooth the whole field
    Dp = smooth(smooth(Dp + 1.6 * corr))
Vr[idx] = V1[idx] + Dp
V2 = Vr
mv = np.linalg.norm(V2 - V0, axis=1) * 100
LOG["move_max_cm"] = float(mv.max()); LOG["move_outside_island_max_cm"] = float(mv[~isl].max())
L0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1); L2 = np.linalg.norm(V2[E[:, 0]] - V2[E[:, 1]], axis=1)
r = L2 / np.maximum(L0, 1e-9)
LOG["edge_ratio_min_max_p01_p99"] = [float(r.min()), float(r.max()), float(np.percentile(r, 1)), float(np.percentile(r, 99))]
LOG["edges_ratio_out_0.8_1.25"] = int(((r < 0.8) | (r > 1.25)).sum())
np.save(L.G23 + "v20_blouse_rest.npy", V2); np.save(L.G23 + "island.npy", isl)
json.dump(LOG, open(L.G23 + "build_log.json", "w"), indent=1)
print("LOG", json.dumps(LOG))
print("BUILD DONE")
