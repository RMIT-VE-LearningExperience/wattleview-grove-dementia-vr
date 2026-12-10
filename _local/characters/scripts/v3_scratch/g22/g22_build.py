# G22 build: cardigan v21 from v17. SHAPE ONLY (weights/topology/UVs unchanged).
# Per REST column (rest x bins, each side of the placket), t = rest height between belly row Hb and bust apex row Ha.
# Posed f150 target = cubic Hermite between the posed apex-row point and posed belly-row point of that column,
# tangents from the posed cloth just above the apex and just below the belly; vertices placed by rest arc fraction
# (even compression). Clearance push (core-axis sign), light smooth of displacement, exact f150 inverse per vertex.
# args after --: [--x0 10] [--x1 16] [--cl 0.3] [--failfast 1] [--ts 1.0]
import bpy, sys, os, json, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
SC = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/"
sys.path.insert(0, SC + "g17"); sys.path.insert(0, SC + "g22")
import g17lib as G
import g22lib as L
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
CL = float(OPT.get("cl", "0.3")) / 100.0 + 0.0005
TS = float(OPT.get("ts", "1.0"))
SD = SC + "g17/"; GD = SC + "g22/"
OUTD = G.P + "export/garments/v21/"
LOG = {}
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]; o = bpy.data.objects["Cardigan"]
bl = bpy.data.objects["Blouse"]; bo = bpy.data.objects["Body"]
C.reset_pose(arm); bpy.context.view_layer.update()
SOLE = -0.05525
hh = lambda z: (z - SOLE) * 100.0
V0 = np.array([v.co[:] for v in o.data.vertices]); nV = len(V0)
H0 = hh(V0[:, 2]); XR = V0[:, 0] * 100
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
    return d, u


o.data.calc_loop_triangles()
TRI = np.array([t.vertices[:] for t in o.data.loop_triangles], dtype=np.int64)


def xpairs(X, vmask):
    S = set(np.where(vmask)[0].tolist()); T = [tuple(int(x) for x in t) for t in TRI if all(x in S for x in t)]
    t = BVHTree.FromPolygons([tuple(p) for p in X], T, all_triangles=True)
    return {(min(T[i], T[j]), max(T[i], T[j])) for i, j in t.overlap(t) if i < j and not (set(T[i]) & set(T[j]))}


# topological side of each panel vertex: multi-source BFS over panel edges from |x|>4 cm seeds
from collections import deque
SIDE = np.zeros(nV, int); nbrs = [[] for _ in range(nV)]
for i_, j_ in E:
    if pan[i_] and pan[j_]:
        nbrs[i_].append(j_); nbrs[j_].append(i_)
dq = deque()
for i_ in np.where(pan & (np.abs(XR) > 4))[0]:
    SIDE[i_] = int(np.sign(XR[i_])); dq.append(i_)
while dq:
    i_ = dq.popleft()
    for j_ in nbrs[i_]:
        if SIDE[j_] == 0:
            SIDE[j_] = SIDE[i_]; dq.append(j_)
LOG["side_mismatch_n"] = int((pan & (SIDE != 0) & (SIDE != np.sign(XR))).sum())
# ---------- posed f150 ----------
F = 150
L.set_ue_pose(arm, F); bpy.context.view_layer.update()
Mv = skin_mats()
P = np.einsum("vij,vj->vi", Mv, np.c_[V0, np.ones(nV)])[:, :3]
pf = -P[:, 1]
# ---------- rest columns ----------
HG = np.arange(76.0, 130.01, 0.5)
XC = np.concatenate([np.arange(-18.0, -0.49, 0.5), np.arange(0.5, 18.01, 0.5)])
nC = len(XC)
PROF = np.full((nC, len(HG), 3), np.nan); RPROF = np.full((nC, len(HG), 3), np.nan)
for c, xc in enumerate(XC):
    m = pan & (np.abs(XR - xc) < 0.6) & (SIDE == np.sign(xc))
    idv = np.where(m)[0]
    if len(idv) < 10:
        continue
    for k, hg in enumerate(HG):
        g = np.exp(-0.5 * ((H0[idv] - hg) / 0.6) ** 2) * np.exp(-0.5 * ((XR[idv] - xc) / 0.4) ** 2)
        if g.sum() > 0.3:
            PROF[c, k] = (g[:, None] * P[idv]).sum(0) / g.sum(); RPROF[c, k] = (g[:, None] * V0[idv]).sum(0) / g.sum()
# fill gaps along h
for c in range(nC):
    for Q in (PROF, RPROF):
        ok = ~np.isnan(Q[c, :, 0])
        if ok.sum() > 5:
            for d in range(3):
                Q[c, :, d] = np.interp(HG, HG[ok], Q[c, ok, d])
valid = ~np.isnan(PROF[:, 0, 0])
# apex / belly rest rows: posed forward-depth maxima of the column profile
ib = (HG >= 80) & (HG <= 97); ia = (HG >= 106) & (HG <= 126)
Hb = np.full(nC, np.nan); Ha = np.full(nC, np.nan)
for c in np.where(valid)[0]:
    dpt = -PROF[c, :, 1]
    Hb[c] = HG[ib][np.argmax(dpt[ib])]; Ha[c] = HG[ia][np.argmax(dpt[ia])]
for side in (-1, 1):
    s = valid & (np.sign(XC) == side)
    for Q in (Ha, Hb):
        Q[s] = gsm1(Q[s], 3.0)
LOG["cols_x_Hb_Ha"] = [[float(XC[c]), round(float(Hb[c]), 1), round(float(Ha[c]), 1)] for c in range(0, nC, 4) if valid[c]]


def pint(Q, c, h):
    return np.array([np.interp(h, HG, Q[c, :, d]) for d in range(3)]).T


# per column curve + arc-length maps
NS = 201; us = np.linspace(0, 1, NS)
CUR = np.full((nC, NS, 3), np.nan); CAR = np.full((nC, NS), np.nan); RAR = np.full((nC, NS), np.nan); comp = []
for c in np.where(valid)[0]:
    hb_, ha_ = Hb[c], Ha[c]; Lh = ha_ - hb_
    PB, PA = pint(PROF, c, hb_), pint(PROF, c, ha_)
    mB = (pint(PROF, c, hb_) - pint(PROF, c, hb_ - 2.0)) / 2.0 * Lh * TS
    mA = (pint(PROF, c, ha_ + 2.0) - pint(PROF, c, ha_)) / 2.0 * Lh * TS
    h00 = 2 * us ** 3 - 3 * us ** 2 + 1; h10 = us ** 3 - 2 * us ** 2 + us; h01 = -2 * us ** 3 + 3 * us ** 2; h11 = us ** 3 - us ** 2
    cu = h00[:, None] * PB + h10[:, None] * mB + h01[:, None] * PA + h11[:, None] * mA
    CUR[c] = cu
    ca = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cu, axis=0), axis=1))]; CAR[c] = ca / ca[-1]
    rp = pint(RPROF, c, hb_ + us * Lh)
    ra = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rp, axis=0), axis=1))]; RAR[c] = ra / ra[-1]
    pp = pint(PROF, c, hb_ + us * Lh)
    pa_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pp, axis=0), axis=1))]
    comp.append([float(XC[c]), 100 * (ca[-1] / ra[-1] - 1), 100 * (ca[-1] / pa_[-1] - 1)])
comp = np.array(comp)
LOG["curve_vs_rest_len_pct_min_mean_max"] = [round(float(comp[:, 1].min()), 1), round(float(comp[:, 1].mean()), 1), round(float(comp[:, 1].max()), 1)]
LOG["curve_vs_posed_len_pct_min_mean_max"] = [round(float(comp[:, 2].min()), 1), round(float(comp[:, 2].mean()), 1), round(float(comp[:, 2].max()), 1)]

# ---------- per vertex displacement ----------
D = np.zeros((nV, 3)); fac = np.zeros(nV)
cand = np.where(pan & (np.abs(XR) < 18))[0]
for v in cand:
    xv = XR[v]; sd = SIDE[v]
    cs = np.where(valid & (np.sign(XC) == sd))[0]
    j = np.searchsorted(XC[cs], xv)
    if j <= 0 or j >= len(cs):
        continue
    c0, c1 = cs[j - 1], cs[j]; al = (xv - XC[c0]) / (XC[c1] - XC[c0])
    acc = np.zeros(3); ok = True; tv = 0
    for c, wt in ((c0, 1 - al), (c1, al)):
        Lh = Ha[c] - Hb[c]; t = (H0[v] - Hb[c]) / Lh
        if t < 0 or t > 1:
            ok = False; break
        tv += wt * t
        s = np.interp(t, us, RAR[c])                 # rest arc fraction
        u = np.interp(s, CAR[c], us)                 # same fraction along the new curve
        tgt = np.array([np.interp(u, us, CUR[c, :, d]) for d in range(3)])
        acc += wt * (tgt - pint(PROF, c, np.array([H0[v]]))[0])
    if ok:
        D[v] = acc; fac[v] = 1.0
# lateral tapers in rest space
pl = np.where(car)[0]; kd = KDTree(len(pl))
for k_, i_ in enumerate(pl):
    kd.insert(Vector(V0[i_]), k_)
kd.balance()
dpl = np.array([kd.find(Vector(V0[i_]))[2] for i_ in range(nV)]) * 100
tap = (sstep(float(OPT.get("p0", "0.3")), float(OPT.get("p1", "2.5")), dpl) if OPT.get("plk", "1") != "1" else 1.0) * (1 - sstep(float(OPT.get("x0", "10")), float(OPT.get("x1", "16")), np.abs(XR)))
D *= (tap * w)[:, None]
band = fac > 0
for _ in range(6):
    D[pan] += 0.5 * lap(D, pan)[pan]
if OPT.get("plk") == "2":
    D *= sstep(float(OPT.get("p0", "0.3")), float(OPT.get("p1", "2.5")), dpl)[:, None]
# placket follows; buttons rigid
cidx = np.where(car)[0]
if OPT.get("plk", "1") == "1":
    # placket and both overlapping centre layers take the mean D of nearby panel verts (rest space, both sides)
    src_ = np.where(pan & (np.abs(XR) < 6))[0]; kd3 = KDTree(len(src_))
    for k_, i_ in enumerate(src_):
        kd3.insert(Vector(V0[i_]), k_)
    kd3.balance()
    tgtv = np.where((w > 0) & ((car) | (np.abs(XR) < 2.5)))[0]
    Dn = D.copy()
    for i_ in tgtv:
        nn = kd3.find_range(Vector(V0[i_]), 0.02)
        if nn:
            g = np.array([np.exp(-0.5 * (d_ / 0.008) ** 2) for _, _, d_ in nn]); ii = src_[[k for _, k, _ in nn]]
            Dn[i_] = (g[:, None] * D[ii]).sum(0) / g.sum()
    D = Dn
    allw = w > 0
    for _ in range(10):
        D[allw] += 0.5 * lap(D, allw)[allw]
elif OPT.get("plk") == "2":
    D[car] = 0.0
else:
    for _ in range(80):
        D[cidx] += 0.8 * lap(D, np.ones(nV, bool))[cidx]
for isl in ISL:
    D[isl] = D[isl].mean(0)
dm = np.linalg.norm(D, axis=1) * 100
LOG["n_band"] = int(band.sum()); LOG["herm_move_cm_max_mean"] = [round(float(dm.max()), 2), round(float(dm[dm > 1e-3].mean()), 2)]
LOG["band_rest_h_range"] = [round(float(H0[band].min()), 1), round(float(H0[band].max()), 1)]
# fail-fast self-crossing count in the band region
reg = (w > 0) & (H0 > 80) & (H0 < 130) & (np.abs(XR) < 18)
X17 = xpairs(P, reg); Xh = xpairs(P + D, reg)
LOG["ff_selfx_region_v17_vs_herm"] = [len(X17), len(Xh), len(Xh - X17)]
bandv = set(np.where(band | (dm > 0.05))[0].tolist())
inb = lambda S_: {pq for pq in S_ if (set(pq[0]) & bandv) and (set(pq[1]) & bandv)}
from collections import Counter
nb_ = Xh - X17
LOG["ff_selfx_band_v17_vs_herm_new"] = [len(inb(X17)), len(inb(Xh)), len(inb(nb_))]
LOG["ff_new_h"] = Counter(int(round(H0[list(pq[0])].mean())) for pq in nb_).most_common(8)
LOG["ff_new_x"] = Counter(int(round(XR[list(pq[0])].mean())) for pq in nb_).most_common(8)
nv_ = [v_ for pq in nb_ for t_ in pq for v_ in t_]
LOG["ff_new_vert_mix"] = {"pan": int(pan[nv_].sum()), "car": int(car[nv_].sum()), "rib_other": int((rib & ~car)[nv_].sum()), "moved": int((dm[nv_] > 0.01).sum()), "n": len(nv_), "dpl_med": round(float(np.median(dpl[nv_])), 2)}
print("G22FF", json.dumps(LOG))
if OPT.get("ffonly") == "1":
    raise SystemExit
if OPT.get("failfast", "1") == "1" and len(Xh) >= 0.8 * len(X17):
    LOG["failfast_stop"] = True
# ---------- clearance ----------
BLV, BLT = G.arrays(bl, posed=True); BOV, BOT = G.arrays(bo, posed=True)
trees = [G.bvh(BLV, BLT), G.bvh(BOV, BOT)]; ax = axis_fn(BOV)
mov = np.where((w > 0) & (dm > 1e-4))[0]


def push(Dx, rounds):
    Pm = P + Dx
    for rnd in range(rounds):
        for tr in trees:
            d, u = axis_sd(tr, Pm[mov], ax)
            bad = ~np.isnan(d) & (d < CL) & (d > -0.03)
            Pm[mov[bad]] += u[bad] * (CL - d[bad])[:, None]
    return Pm - P


D1 = push(D, 3)
LOG["push_cm_max"] = round(float(np.linalg.norm(D1 - D, axis=1).max()) * 100, 2)
mm = np.zeros(nV, bool); mm[mov] = True
for _ in range(3):
    D1[mov] += 0.3 * lap(D1, mm | pan)[mov]
D1 = push(D1, 2)
for isl in ISL:
    D1[isl] = D1[isl].mean(0)
mind = []
for tr in trees:
    d, _ = axis_sd(tr, (P + D1)[mov], ax); mind.append(round(float(np.nanmin(d)) * 100, 3))
LOG["min_clear_cm_blouse_body_moved"] = mind
Xp = xpairs(P + D1, reg); LOG["selfx_region_after_push"] = len(Xp)
# ---------- exact inverse at f150 ----------
TGT = P + D1
R1 = V0.copy()
Minv = np.linalg.inv(Mv[mov])
R1[mov] = np.einsum("vij,vj->vi", Minv, np.c_[TGT[mov], np.ones(len(mov))])[:, :3]
Dr = R1 - V0
for isl in ISL:
    Dr[isl] = Dr[isl].mean(0)
R1 = V0 + Dr
Pp = np.einsum("vij,vj->vi", Mv, np.c_[R1, np.ones(nV)])[:, :3]
LOG["resid_f150_cm_max"] = round(float(np.linalg.norm(Pp - TGT, axis=1).max()) * 100, 4)
mv = np.linalg.norm(Dr, axis=1) * 100
LOG["rest_move_cm_max_mean"] = [round(float(mv.max()), 2), round(float(mv[mov].mean()), 2)]
RX17 = xpairs(V0, w > 0); RX = xpairs(R1, w > 0)
LOG["rest_selfx_front_v17_v21_new"] = [len(RX17), len(RX), len(RX - RX17)]
o.data.vertices.foreach_set("co", R1.astype(np.float32).ravel()); o.data.update()
np.save(GD + "v21_sel.npy", mov)
C.reset_pose(arm); bpy.context.view_layer.update()
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v21_work.blend", copy=True)
for fn in os.listdir(OUTD):
    if fn.endswith(".blend1"):
        os.remove(OUTD + fn)
json.dump(LOG, open(GD + "g22_build_log.json", "w"), indent=1, default=str)
print("G22LOG", json.dumps(LOG))
print("G22 DONE")
