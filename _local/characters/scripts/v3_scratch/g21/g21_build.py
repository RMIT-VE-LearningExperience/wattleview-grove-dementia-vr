# G21 build: cardigan v20 from v17. SHAPE ONLY (weights/topology unchanged).
# Per true pose f (0,150,240), posed space: front depth grid F(x,h) of the front panel; per column a cubic Hermite
# (zero slope at both ends) from the bust apex row down to the belly max row replaces the crease band.
# Clearance >= CL to blouse v16 and body, sign from the body core axis (not surface normals).
# Weighted inverse LBS (f150 priority) with the unchanged v17 weights.
# args after --: [--a150 3] [--x0 8] [--x1 14] [--cl 0.3]
import bpy, sys, os, json, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g21")
import g17lib as G
import g21lib as L
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
CL = float(OPT.get("cl", "0.3")) / 100.0 + 0.0005
SD = SC + "g17/"; GD = SC + "g21/"
OUTD = G.P + "export/garments/v20/"
LOG = {}
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
bl = bpy.data.objects["Blouse"]; bo = bpy.data.objects["Body"]
C.reset_pose(arm); bpy.context.view_layer.update()
SOLE = -0.05525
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
W, gn = G.weight_matrix(o); W = W.astype(np.float64)
Aw = np.array(arm.matrix_world); Ow = np.array(o.matrix_world)
X0 = np.abs(V0[:, 0]) * 100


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


def gsm1(y, s):
    r = np.arange(-3 * int(np.ceil(s)), 3 * int(np.ceil(s)) + 1); g = np.exp(-0.5 * (r / s) ** 2); g /= g.sum()
    yp = np.pad(y, len(r) // 2, mode="edge"); return np.convolve(yp, g, "valid")


def axis_fn(BOV):
    """body core axis: per 1 cm height, centre of the torso cross-section (|x|<15 cm)."""
    hb_ = hh(BOV[:, 2]); m = np.abs(BOV[:, 0]) < 0.15
    rows = np.arange(70, 135); cy = np.full(len(rows), np.nan)
    for i, r in enumerate(rows):
        s = m & (np.abs(hb_ - r) < 0.5)
        if s.sum() > 10:
            cy[i] = 0.5 * (BOV[s, 1].max() + BOV[s, 1].min())
    ok = ~np.isnan(cy); cy = np.interp(rows, rows[ok], cy[ok])
    return lambda h: np.interp(h, rows, cy)


def axis_sd(tr, pts, ax):
    """signed distance: closest point q; sign/value along the horizontal outward direction from the core axis."""
    h = hh(pts[:, 2]); c = np.c_[np.zeros(len(pts)), ax(h), pts[:, 2]]
    u = pts - c; u[:, 2] = 0; u /= np.maximum(np.linalg.norm(u, axis=1, keepdims=True), 1e-9)
    d = np.full(len(pts), np.nan)
    for i, p in enumerate(pts):
        q, n_, fi, dd = tr.find_nearest(Vector(p), 0.05)
        if q is not None:
            d[i] = float(np.dot(p - np.array(q[:]), u[i]))
    return d, u


o.data.calc_loop_triangles()
TRI = np.array([t.vertices[:] for t in o.data.loop_triangles], dtype=np.int64)
Sm = set(np.where(w > 0)[0].tolist()); TRm = [tuple(int(x) for x in t) for t in TRI if all(x in Sm for x in t)]


def xpairs(X):
    t = BVHTree.FromPolygons([tuple(p) for p in X], TRm, all_triangles=True)
    return {(i, j) for i, j in t.overlap(t) if i < j and not (set(TRm[i]) & set(TRm[j]))}


FR = [0, 150, 240]
AF = {0: 1.0, 150: float(OPT.get("a150", "3")), 240: 1.0}
XB = np.arange(-0.16, 0.1601, 0.005); ZB = np.arange(84.0, 120.01, 0.5)
MV, PF, TF = {}, {}, {}
for f in FR:
    S = L.set_ue_pose(arm, f); bpy.context.view_layer.update()
    Mv = skin_mats(); MV[f] = Mv
    P = np.einsum("vij,vj->vi", Mv, np.c_[V0, np.ones(nV)])[:, :3]; PF[f] = P
    BLV, BLT = G.arrays(bl, posed=True); BOV, BOT = G.arrays(bo, posed=True)
    trees = [G.bvh(BLV, BLT), G.bvh(BOV, BOT)]
    ax = axis_fn(BOV)
    ph = hh(P[:, 2]); px = P[:, 0]; pf = -P[:, 1]
    # depth grid (max front of the panel per bin)
    F = np.full((len(ZB), len(XB)), np.nan); GH = np.full((len(ZB), len(XB)), np.nan)
    src = np.where(pan)[0]
    ix = np.round((px[src] - XB[0]) / 0.005).astype(int); iz = np.round((ph[src] - ZB[0]) / 0.5).astype(int)
    ok = (ix >= 0) & (ix < len(XB)) & (iz >= 0) & (iz < len(ZB))
    for s_, i_, j_ in zip(src[ok], iz[ok], ix[ok]):
        if np.isnan(F[i_, j_]) or pf[s_] > F[i_, j_]:
            F[i_, j_] = pf[s_]; GH[i_, j_] = H0[s_]
    for j in range(len(XB)):
        k = ~np.isnan(F[:, j])
        if k.sum() > 3:
            F[:, j] = np.interp(ZB, ZB[k], F[k, j])
    for i in range(len(ZB)):
        k = ~np.isnan(F[i])
        if k.sum() > 3:
            F[i] = np.interp(XB, XB[k], F[i, k])
    Fs = np.array([gsm1(F[:, j], 1.0) for j in range(len(XB))]).T
    # per column apex (h 104-116) and belly max (h 88-101)
    ia = np.where((ZB >= 104) & (ZB <= 116))[0]; ib = np.where((ZB >= 88) & (ZB <= 101))[0]
    ha = ZB[ia][np.argmax(Fs[ia], 0)]; hb = ZB[ib][np.argmax(Fs[ib], 0)]
    ha = gsm1(ha, 3.0); hb = gsm1(hb, 3.0)
    fa = np.array([np.interp(ha[j], ZB, Fs[:, j]) for j in range(len(XB))])
    fb = np.array([np.interp(hb[j], ZB, Fs[:, j]) for j in range(len(XB))])
    # Hermite target per column
    T = Fs.copy(); BW = np.zeros_like(Fs)
    for j in range(len(XB)):
        s = np.clip((ZB - hb[j]) / max(ha[j] - hb[j], 1.0), 0, 1)
        T[:, j] = np.where((ZB >= hb[j]) & (ZB <= ha[j]), fb[j] + (fa[j] - fb[j]) * (3 * s * s - 2 * s ** 3), Fs[:, j])
        BW[:, j] = sstep(hb[j] - 1.5, hb[j] + 0.5, ZB) * (1 - sstep(ha[j] - 0.5, ha[j] + 1.5, ZB))
    if f == 150:
        LOG["cols_x_ha_hb_fa_fb"] = [[round(float(XB[j]) * 100, 1), round(float(ha[j]), 1), round(float(hb[j]), 1), round(float(fa[j]) * 100, 2), round(float(fb[j]) * 100, 2)] for j in range(0, len(XB), 4)]
        np.save(GD + "grid_f150.npy", np.stack([Fs, T, BW]))
    # vertex target (bilinear)
    gx = np.clip((px - XB[0]) / 0.005, 0, len(XB) - 1.001); gz = np.clip((ph - ZB[0]) / 0.5, 0, len(ZB) - 1.001)
    x0_, z0_ = gx.astype(int), gz.astype(int); tx, tz = gx - x0_, gz - z0_
    bil = lambda Q: Q[z0_, x0_] * (1 - tx) * (1 - tz) + Q[z0_, x0_ + 1] * tx * (1 - tz) + Q[z0_ + 1, x0_] * (1 - tx) * tz + Q[z0_ + 1, x0_ + 1] * tx * tz
    # rest-height parametrisation of the band (keeps the cloth order: no layer collapse)
    def colv(Q, hq, j):
        k = ~np.isnan(Q[:, j]); return float(np.interp(hq, ZB[k], Q[k, j])) if k.sum() > 2 else np.nan
    Ha = np.array([colv(GH, ha[j], j) for j in range(len(XB))]); Hb = np.array([colv(GH, hb[j], j) for j in range(len(XB))])
    for Q in (Ha, Hb):
        k = ~np.isnan(Q); Q[:] = np.interp(XB, XB[k], Q[k]); Q[:] = gsm1(Q, 2.0)
    xc = np.clip((px - XB[0]) / 0.005, 0, len(XB) - 1)
    hav, hbv = np.interp(xc, np.arange(len(XB)), ha), np.interp(xc, np.arange(len(XB)), hb)
    fav, fbv = np.interp(xc, np.arange(len(XB)), fa), np.interp(xc, np.arange(len(XB)), fb)
    Hav, Hbv = np.interp(xc, np.arange(len(XB)), Ha), np.interp(xc, np.arange(len(XB)), Hb)
    tt = (H0 - Hbv) / np.maximum(Hav - Hbv, 1.0)
    tc = np.clip(tt, 0, 1)
    hn = hbv + tc * (hav - hbv)
    fn = fbv + (fav - fbv) * (3 * tc * tc - 2 * tc ** 3)
    Bv = sstep(-0.12, 0.03, tt) * (1 - sstep(0.97, 1.12, tt))
    if f == 150:
        LOG["Ha_Hb_rest_cols"] = [[round(float(XB[j]) * 100), round(float(Ha[j]), 1), round(float(Hb[j]), 1)] for j in range(0, len(XB), 8)]
    pl = np.where(car)[0]; kd = KDTree(len(pl))
    for k_, i_ in enumerate(pl):
        kd.insert(Vector(P[i_]), k_)
    kd.balance()
    dpl = np.array([kd.find(Vector(P[i_]))[2] for i_ in range(nV)]) * 100
    fac = np.where(pan, w, 0.0) * Bv * sstep(float(OPT.get("pl0", "-1")), float(OPT.get("pl1", "0")), dpl) * (1 - sstep(float(OPT.get("x0", "10")), float(OPT.get("x1", "16")), X0))
    Dd = np.zeros((nV, 3))
    Dd[:, 1] = -fac * (fn - pf)                            # forward = -y
    Dd[:, 2] = fac * (hn - ph) / 100.0
    pm = pan.copy()
    for _ in range(int(OPT.get("dsm", "15"))):
        Dd[pan] += 0.5 * lap(Dd, pm)[pan]
    # clearance (core-axis sign) on the moved panel verts
    if f == 150:
        from collections import Counter
        X0p = xpairs(P)
        for tag, Q in (("hermite", P + Dd),):
            nw = xpairs(Q) - X0p
            LOG["posed_new_x_%s" % tag] = len(nw)
            hv = [int(round(hh(Q[list(TRm[i])][:, 2].mean()))) for i, j in nw]
            xv = [int(round(Q[list(TRm[i])][:, 0].mean() * 100)) for i, j in nw]
            LOG["posed_new_x_h"] = Counter(hv).most_common(10); LOG["posed_new_x_x"] = Counter(xv).most_common(10)
    pidx = np.where(pan & (np.linalg.norm(Dd, axis=1) > 1e-6))[0]
    Pm = P + Dd
    for rnd in range(4):
        for tr in trees:
            d, u = axis_sd(tr, Pm[pidx], ax)
            bad = ~np.isnan(d) & (d < CL) & (d > -0.03)
            Pm[pidx[bad]] += u[bad] * (CL - d[bad])[:, None]
    LOG["push_cm_max_f%d" % f] = round(float(np.linalg.norm(Pm - P - Dd, axis=1).max()) * 100, 2)
    Dd = Pm - P
    if f == 150:
        LOG["posed_new_x_pushed"] = len(xpairs(P + Dd) - X0p)
    cidx = np.where(car)[0]
    for _ in range(80):
        Dd[cidx] += 0.8 * lap(Dd, np.ones(nV, bool))[cidx]
    for isl in ISL:
        Dd[isl] = Dd[isl].mean(0)
    TF[f] = P + Dd
    dm = np.linalg.norm(Dd, axis=1) * 100
    LOG["target_move_cm_max_mean_f%d" % f] = [round(float(dm.max()), 3), round(float(dm[dm > 1e-4].mean()), 3)]

dmax = np.max([np.linalg.norm(TF[f] - PF[f], axis=1) for f in FR], axis=0)
sel = np.where(dmax > 1e-6)[0]
AtA = np.zeros((len(sel), 3, 3)); Atb = np.zeros((len(sel), 3))
for f in FR:
    Am = MV[f][sel, :3, :3]; t = MV[f][sel, :3, 3]
    AtA += AF[f] * np.einsum("vki,vkj->vij", Am, Am)
    Atb += AF[f] * np.einsum("vki,vk->vi", Am, TF[f][sel] - t)
R1 = V0.copy(); R1[sel] = np.linalg.solve(AtA, Atb[:, :, None])[:, :, 0]
Dr = R1 - V0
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
mv = np.linalg.norm(Dr, axis=1) * 100
LOG["n_sel"] = int(len(sel)); LOG["rest_move_cm_max_mean"] = [round(float(mv.max()), 3), round(float(mv[sel].mean()), 3)]
LOG["rest_move_outside_sel"] = float(np.delete(mv, sel).max())
for f in FR:
    Pp = np.einsum("vij,vj->vi", MV[f], np.c_[R1, np.ones(nV)])[:, :3]
    r = np.linalg.norm(Pp - TF[f], axis=1) * 100
    LOG["solve_resid_cm_f%d_max_p99" % f] = [round(float(r.max()), 3), round(float(np.percentile(r[sel], 99)), 3)]
o.data.vertices.foreach_set("co", R1.astype(np.float32).ravel()); o.data.update()
for p in o.data.polygons:
    p.use_smooth = True
np.save(GD + "v20_sel.npy", sel)
C.reset_pose(arm); bpy.context.view_layer.update()
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v20_work.blend", copy=True)
for fn in os.listdir(OUTD):
    if fn.endswith(".blend1"):
        os.remove(OUTD + fn)
json.dump(LOG, open(GD + "g21_build_log.json", "w"), indent=1, default=str)
print("G21LOG", json.dumps(LOG))
print("G21 DONE")
