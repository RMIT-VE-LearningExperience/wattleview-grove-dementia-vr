# G19 build: cardigan v19 from v17. REST SHAPE ONLY (weights, counts, order, UVs, groups unchanged).
# For each true UE pose f in (0,150,240): posed v17 -> outward-only membrane target with clearance >= CL to posed
# blouse v16 + body -> weighted multi-pose inverse LBS (f150 weight 2) on the moved verts only.
# args after --: [--export 1] [--nb 700] [--cl 0.3] [--a150 2]
import bpy, sys, os, json, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g19")
import g17lib as G
import g19lib as L
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
EXPORT = OPT.get("export", "0") == "1"
CL = float(OPT.get("cl", "0.3")) / 100.0 + 0.0005       # 0.05 cm margin over the gate value
SD = SC + "g17/"; GD = SC + "g19/"
OUTD = G.P + "export/garments/v19/"
LOG = {}
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
bl = bpy.data.objects["Blouse"]; bo = bpy.data.objects["Body"]
C.reset_pose(arm); bpy.context.view_layer.update()
BV0, _ = G.arrays(bo)
SOLE = BV0[:, 2].min()
hh = lambda z: (z - SOLE) * 100.0
V0 = np.array([v.co[:] for v in o.data.vertices]); nV = len(V0)
H0 = hh(V0[:, 2])
names = [m.name for m in o.data.materials]
iRIB, iBTN = names.index("M_rib"), names.index("M_btn_c")
vmat = np.zeros(nV, int)
for p in o.data.polygons:
    if p.material_index != 0:
        for vi in p.vertices:
            vmat[vi] = max(vmat[vi], p.material_index)
rib = vmat == iRIB; btn = vmat == iBTN
E = np.array([(e.vertices[0], e.vertices[1]) for e in o.data.edges]); a, b = E[:, 0], E[:, 1]
sstep = lambda a_, b_, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a_) / (b_ - a_), 0, 1))
w = np.load(SD + "v17_w.npy")
pan = (w > 0) & ~rib & ~btn
car = (w > 0) & (rib | btn) & (H0 >= 88)
nbm = ~btn & ~(rib & (H0 >= 88))
W, gn = G.weight_matrix(o); W = W.astype(np.float64)
Aw = np.array(arm.matrix_world); Ow = np.array(o.matrix_world)


def skin_mats():
    Mb = np.zeros((len(gn), 4, 4))
    for gi, n in enumerate(gn):
        pb = arm.pose.bones.get(n)
        Mb[gi] = (Aw @ np.array(pb.matrix) @ np.linalg.inv(np.array(pb.bone.matrix_local)) @ np.linalg.inv(Aw) @ Ow) if pb else np.eye(4)
    Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-8)
    return np.einsum("vg,gij->vij", Wn, Mb)


def lap(X, mask_nb):
    S = np.zeros_like(X); n = np.zeros(nV)
    ma, mb = mask_nb[b], mask_nb[a]
    np.add.at(S, a[ma], X[b[ma]]); np.add.at(n, a[ma], 1)
    np.add.at(S, b[mb], X[a[mb]]); np.add.at(n, b[mb], 1)
    return np.where(n[:, None] > 0, S / np.maximum(n, 1)[:, None] - X, 0.0)


# button islands
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen = np.zeros(nV, bool); ISL = []
for vi in np.where(btn & car)[0]:
    if seen[vi]:
        continue
    st = [vi]; isl = []; seen[vi] = True
    while st:
        v = st.pop(); isl.append(v)
        for e_ in bm.verts[v].link_edges:
            u = e_.other_vert(bm.verts[v]).index
            if not seen[u] and btn[u]:
                seen[u] = True; st.append(u)
    ISL.append(np.array(isl))
bm.free()


def clearance_push(Pm, idx, trees, D0s, N0):
    """push Pm[idx] out along the nearest-surface normal until signed dist >= CL. Only where v17 was not already
    inside (d0 >= -0.2 cm) and the surface normal agrees with the cloth outward normal (no push on mis-signed reads)."""
    npush = 0
    for tr, d0 in zip(trees, D0s):
        d, nrm, near = G.signed_dist(tr, Pm[idx], 0.03)
        agree = np.einsum("ij,ij->i", nrm, N0[idx]) > 0.3
        bad = ~np.isnan(d) & (d < CL) & (d0 >= -0.002) & agree
        Pm[idx[bad]] += nrm[bad] * np.minimum(CL - d[bad], 0.01)[:, None]
        npush += int(bad.sum())
    return npush


FR = [0, 150, 240]
AF = {0: 1.0, 150: float(OPT.get("a150", "2")), 240: 1.0}
MV, PF, TF = {}, {}, {}
NB = int(OPT.get("nb", "700")); LOW = -float(OPT.get("bump", "0.0")) / 100.0
for f in FR:
    S = L.set_ue_pose(arm, f); bpy.context.view_layer.update()
    LOG["pose_err_f%d" % f] = L.check_pose(arm, S)
    Mv = skin_mats(); MV[f] = Mv
    P, _ = G.arrays(o, posed=True)
    LOG["lbs_check_cm_f%d" % f] = round(float(np.abs(np.einsum("vij,vj->vi", Mv, np.c_[V0, np.ones(nV)])[:, :3] - P).max()) * 100, 5)
    PF[f] = P
    BLV, BLT = G.arrays(bl, posed=True); BOV, BOT = G.arrays(bo, posed=True)
    trees = [G.bvh(BLV, BLT), G.bvh(BOV, BOT)]
    dg = bpy.context.evaluated_depsgraph_get(); e_ = o.evaluated_get(dg); mm_ = e_.to_mesh()
    N0 = np.array([v.normal[:] for v in mm_.vertices]); e_.to_mesh_clear()
    N0 = N0 * np.where(N0[:, 1] > 0, -1.0, 1.0)[:, None]
    ph = hh(P[:, 2])
    pl = np.where(car)[0]; kd = KDTree(len(pl))
    for k_, i_ in enumerate(pl):
        kd.insert(Vector(P[i_]), k_)
    kd.balance()
    dpl = np.array([kd.find(Vector(P[i_]))[2] for i_ in range(nV)]) * 100
    fac = w * sstep(0.8, 2.5, dpl) * (1 - sstep(108.0, 114.0, ph)) * sstep(88.5, 94.0, H0) * (1 - sstep(float(OPT.get("x0", "9")), float(OPT.get("x1", "12.5")), np.abs(V0[:, 0]) * 100))
    pidx = np.where(pan & (fac > 0))[0]
    Pm = P.copy()
    D0s = []
    for ti, tr in enumerate(trees):
        d0, _, _ = G.signed_dist(tr, P[pidx], 0.03)
        LOG["init_lt_cl_f%d_t%d" % (f, ti)] = [int((d0 < CL).sum()), int((d0 < 0).sum()), round(float(np.nanmin(d0)) * 100, 2)]
        D0s.append(np.nan_to_num(d0, nan=1.0))
    for it in range(NB):
        Pm[pidx] += 0.5 * fac[pidx][:, None] * lap(Pm, nbm)[pidx]
        s_ = np.einsum("ij,ij->i", Pm[pidx] - P[pidx], N0[pidx])
        bad = s_ < LOW
        Pm[pidx[bad]] += N0[pidx[bad]] * (LOW - s_[bad])[:, None]
        if it % 100 == 99:
            clearance_push(Pm, pidx, trees, D0s, N0)
    LOG["push_last_f%d" % f] = clearance_push(Pm, pidx, trees, D0s, N0)
    Dd = Pm - P
    cidx = np.where(car)[0]
    for _ in range(80):
        Dd[cidx] += 0.8 * lap(Dd, np.ones(nV, bool))[cidx]
    for isl in ISL:
        Dd[isl] = Dd[isl].mean(0)
    TF[f] = P + Dd
    dm = np.linalg.norm(Dd, axis=1) * 100
    LOG["target_move_cm_max_f%d" % f] = round(float(dm.max()), 3)
    top = np.argsort(-dm)[:6]
    LOG["target_top_f%d_[cm,h0,x,y]" % f] = [[round(float(dm[t]), 2), round(float(H0[t]), 1), round(float(V0[t, 0]) * 100, 1), round(float(V0[t, 1]) * 100, 1)] for t in top]
    LOG["target_hist_f%d" % f] = np.histogram(dm[dm > 1e-4], bins=[0, 0.1, 0.3, 0.6, 1, 2, 5])[0].tolist()
    Pn = P.copy(); Pn[pidx] = P[pidx]
    for ti, tr in enumerate(trees):
        d1, _, _ = G.signed_dist(tr, (P + Dd)[pidx], 0.03)
        d1 = np.nan_to_num(d1, nan=1.0)
        LOG["final_f%d_t%d_[lt_cl,neg,new_neg]" % (f, ti)] = [int((d1 < CL - 1e-4).sum()), int((d1 < 0).sum()), int(((d1 < 0) & (D0s[ti] >= 0)).sum())]
    np.save(GD + "t_target_f%d.npy" % f, TF[f])

# ------------------------------------------------------------------ weighted multi-pose inverse LBS on moved verts
dmax = np.max([np.linalg.norm(TF[f] - PF[f], axis=1) for f in FR], axis=0)
sel = np.where(dmax > 1e-6)[0]
AtA = np.zeros((len(sel), 3, 3)); Atb = np.zeros((len(sel), 3))
for f in FR:
    Am = MV[f][sel, :3, :3]; t = MV[f][sel, :3, 3]
    AtA += AF[f] * np.einsum("vki,vkj->vij", Am, Am)
    Atb += AF[f] * np.einsum("vki,vk->vi", Am, TF[f][sel] - t)
R1 = V0.copy(); R1[sel] = np.linalg.solve(AtA, Atb[:, :, None])[:, :, 0]
Dr = R1 - V0
allm = np.ones(nV, bool)
for _ in range(int(OPT.get("dsm", "30"))):
    Dr[sel] += 0.5 * lap(Dr, allm)[sel]
    for isl in ISL:
        Dr[isl] = Dr[isl].mean(0)
from mathutils.bvhtree import BVHTree
o.data.calc_loop_triangles()
TRI = np.array([t.vertices[:] for t in o.data.loop_triangles], dtype=np.int64)
Sm = set(np.where(w > 0)[0].tolist()); TRm = [tuple(int(x) for x in t) for t in TRI if all(x in Sm for x in t)]


def xpairs(X):
    t = BVHTree.FromPolygons([tuple(p) for p in X], TRm, all_triangles=True)
    return {(i, j) for i, j in t.overlap(t) if i < j and not (set(TRm[i]) & set(TRm[j]))}


X17 = xpairs(V0)
for rnd in range(6):
    newp = xpairs(V0 + Dr) - X17
    LOG.setdefault("rest_new_x_rounds", []).append(len(newp))
    if not newp:
        break
    vs = sorted({v for i, j in newp for v in TRm[i] + TRm[j]})
    kd2 = KDTree(len(vs))
    for k_, v in enumerate(vs):
        kd2.insert(Vector(V0[v]), k_)
    kd2.balance()
    for i_ in sel:
        dd = kd2.find(Vector(V0[i_]))[2] * 100
        if dd < 2.0:
            Dr[i_] *= float(sstep(0.0, 2.0, np.array(dd)))
    for isl in ISL:
        Dr[isl] = Dr[isl].mean(0)
R1 = V0 + Dr
mv = np.linalg.norm(R1 - V0, axis=1) * 100
LOG["n_sel"] = int(len(sel))
LOG["rest_move_cm_max_mean"] = [round(float(mv.max()), 3), round(float(mv[sel].mean()), 3)]
LOG["rest_move_outside_sel"] = float(np.delete(mv, sel).max())
for f in FR:
    Pp = np.einsum("vij,vj->vi", MV[f], np.c_[R1, np.ones(nV)])[:, :3]
    r = np.linalg.norm(Pp - TF[f], axis=1) * 100
    LOG["solve_resid_cm_f%d_max_p99" % f] = [round(float(r.max()), 3), round(float(np.percentile(r[sel], 99)), 3)]
    tp = np.argsort(-r)[:5]
    LOG["resid_top_f%d_[cm,h0,x]" % f] = [[round(float(r[t]), 2), round(float(H0[t]), 1), round(float(V0[t, 0]) * 100, 1)] for t in tp]
o.data.vertices.foreach_set("co", R1.astype(np.float32).ravel()); o.data.update()
for p in o.data.polygons:
    p.use_smooth = True
np.save(GD + "v19_sel.npy", sel)
C.reset_pose(arm); bpy.context.view_layer.update()
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v19_work.blend", copy=True)
if EXPORT:
    C.export_fbx(arm, [o], OUTD + "MariaElder_Cardigan_v19.fbx")
for fn in os.listdir(OUTD):
    if fn.endswith(".blend1"):
        os.remove(OUTD + fn)
json.dump(LOG, open(GD + "g19_build_log.json", "w"), indent=1, default=str)
print("G19LOG", json.dumps(LOG))
print("G19 DONE")
