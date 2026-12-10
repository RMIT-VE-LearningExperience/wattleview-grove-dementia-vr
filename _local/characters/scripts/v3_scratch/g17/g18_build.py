# G18 build: cardigan v18 from v17. (1) front-panel skin weights smoothed (harmonic diffusion, falloff to sides/rib),
# (2) posed v3n bridge: per-column upper convex envelope + shallow bust valley, outward only, (3) inverse LBS with NEW weights.
# args after --: [--export 1] [--niter 2500] [--valley 0.6]
import bpy, sys, os, json, bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
EXPORT = OPT.get("export", "0") == "1"
SD = G.P + "scripts/v3_scratch/g17/"
OUTD = G.P + "export/garments/v18/"
LOG = {}
bpy.ops.wm.open_mainfile(filepath=G.P + "export/garments/v17/v17_work.blend")
arm = bpy.data.objects["root"]
o = bpy.data.objects["Cardigan"]
C.reset_pose(arm); bpy.context.view_layer.update()
BV0, _ = G.arrays(bpy.data.objects["Body"])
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
E = np.array([(e.vertices[0], e.vertices[1]) for e in o.data.edges])
sstep = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
w = np.load(SD + "v17_w.npy")                        # v17 front mask (smooth falloff to the sides, 0 on hem rib)
LOG["mask_n"] = int((w > 0).sum())

# ------------------------------------------------------------------ v3n posed shape of v17 (the target base)
G.set_named_pose(arm, "test2"); bpy.context.view_layer.update()
PV17, PT = G.arrays(o, posed=True)
Aw = np.array(arm.matrix_world); Ow = np.array(o.matrix_world)


def skin_mats(Wm, gn):
    Mb = np.zeros((len(gn), 4, 4))
    for gi, n in enumerate(gn):
        pb = arm.pose.bones.get(n)
        Mb[gi] = (Aw @ np.array(pb.matrix) @ np.linalg.inv(np.array(pb.bone.matrix_local)) @ np.linalg.inv(Aw) @ Ow) if pb else np.eye(4)
    Wn = Wm / np.maximum(Wm.sum(1, keepdims=True), 1e-8)
    return np.einsum("vg,gij->vij", Wn, Mb)


W, gn = G.weight_matrix(o)
W = W.astype(np.float64)
Mv_old = skin_mats(W, gn)
LOG["lbs_check_cm"] = round(float(np.abs(np.einsum("vij,vj->vi", Mv_old, np.c_[V0, np.ones(nV)])[:, :3] - PV17).max()) * 100, 4)
ninf = (W > 1e-6).sum(1)
LOG["max_influences_v17"] = int(ninf.max())
LIM = int(ninf.max())


def grad_stats(Wm, mask):
    a, b = E[:, 0], E[:, 1]
    m = mask[a] & mask[b]
    L = np.linalg.norm(V0[a[m]] - V0[b[m]], axis=1) * 100
    G_ = np.abs(Wm[a[m]] - Wm[b[m]]).max(1) / np.maximum(L, 0.05)
    k_ = L > 0.1
    G_ = G_[k_]
    mid = (H0[a[m]][k_] + H0[b[m]][k_]) / 2
    top = np.argsort(-G_)[:40]
    LOG.setdefault("grad_where", []).append([[round(float(G_[t]), 2), round(float(mid[t]), 1), round(float(V0[a[m]][k_][t, 0]) * 100, 1)] for t in top[:8]])
    LOG.setdefault("grad_h_hist", []).append(np.histogram(mid[G_ > 0.12], bins=[70, 86, 88, 91, 95, 100, 105, 110, 115, 125])[0].tolist())
    return [round(float(G_.max()), 3), round(float(np.percentile(G_, 99)), 3), round(float(np.percentile(G_, 95)), 3)]


panmask = (w > 0.5) & ~btn
LOG["wgrad_per_cm_v17_max_p99_p95"] = grad_stats(W, panmask)

# ------------------------------------------------------------------ (1) weights: harmonic diffusion on the front mask
ww = w * sstep(86.0, 91.0, H0)                       # blend to the hem rib (rib weights unchanged)
free = ww > 0
nbr = free.copy(); nbr[E[free[E[:, 0]], 1]] = True; nbr[E[free[E[:, 1]], 0]] = True
cols = np.where(W[nbr].max(0) > 1e-6)[0]
Wh = W[:, cols].copy()
deg = np.bincount(E.ravel(), minlength=nV).astype(float)
fi = np.where(free)[0]
a, b = E[:, 0], E[:, 1]
for it in range(int(OPT.get("niter", "2500"))):
    S = np.zeros_like(Wh)
    np.add.at(S, a, Wh[b]); np.add.at(S, b, Wh[a])
    Wh[fi] = 0.3 * Wh[fi] + 0.7 * S[fi] / deg[fi][:, None]
Wn = W.copy()
Wn[:, cols] = W[:, cols] + ww[:, None] * (Wh - W[:, cols])
# influence limit + prune + normalise (only on free rows)
for i in fi:
    r = Wn[i]
    r[r < 0.002] = 0.0
    nz = np.nonzero(r)[0]
    if len(nz) > LIM:
        r[nz[np.argsort(r[nz])[:-LIM]]] = 0.0
    Wn[i] = r / r.sum()
# buttons ride their placket: copy the weights of the nearest placket (non-button) vertex
from mathutils.kdtree import KDTree as _KD
_pk = np.where(rib & ~btn & (w > 0) & ((V0[:, 2] + 0.05525) * 100 >= 88))[0]
_kd = _KD(len(_pk))
for _k, _i in enumerate(_pk):
    _kd.insert(Vector(V0[_i]), _k)
_kd.balance()
_bf = np.where(btn & free)[0]
for _i in _bf:
    Wn[_i] = Wn[_pk[_kd.find(Vector(V0[_i]))[1]]]
LOG["btn_weights_copied"] = int(len(_bf))
LOG["max_influences_v18"] = int((Wn > 1e-6).sum(1).max())
LOG["wsum_minmax"] = [round(float(Wn[fi].sum(1).min()), 6), round(float(Wn[fi].sum(1).max()), 6)]
LOG["wgrad_per_cm_v18_max_p99_p95"] = grad_stats(Wn, panmask)
LOG["weight_change_outside_mask"] = float(np.abs(Wn[~free] - W[~free]).max())
groups_changed = [gn[c] for c in range(len(gn)) if np.abs(Wn[:, c] - W[:, c]).max() > 1e-4]
LOG["groups_changed"] = groups_changed

# ------------------------------------------------------------------ (2) bridge in pose space (v3n), outward only
pan = (w > 0) & ~rib & ~btn
car = (w > 0) & (rib | btn) & (H0 >= 88)
P = PV17
ph = hh(P[:, 2]); px = P[:, 0]; pf = -P[:, 1]
XB = np.arange(-0.17, 0.1701, 0.01); ZB = np.arange(80.0, 118.01, 0.5)
F = np.full((len(ZB), len(XB)), np.nan)
ribtop = rib & (H0 < 88) & (H0 > 84.5) & (w == 0) & (np.abs(V0[:, 0]) < 0.17)
src = np.where(pan | ribtop)[0]
ix = np.clip(np.round((px[src] - XB[0]) / 0.01).astype(int), 0, len(XB) - 1)
iz = np.round((ph[src] - ZB[0]) / 0.5).astype(int)
ok = (iz >= 0) & (iz < len(ZB))
for s_, i_, j_ in zip(src[ok], iz[ok], ix[ok]):
    if np.isnan(F[i_, j_]) or pf[s_] > F[i_, j_]:
        F[i_, j_] = pf[s_]


def upper_hull_fill(t, f):
    """return the upper convex envelope of points (t,f) evaluated at t (t sorted)."""
    hull = []
    for p in zip(t, f):
        while len(hull) >= 2 and (hull[-1][0] - hull[-2][0]) * (p[1] - hull[-2][1]) - (hull[-1][1] - hull[-2][1]) * (p[0] - hull[-2][0]) >= 0:
            hull.pop()
        hull.append(p)
    hx, hy = zip(*hull)
    return np.interp(t, hx, hy)


T = F.copy()
VAL = float(OPT.get("valley", "0.6")) / 100.0
# valley between the bust sides: per row, upper hull across x (|x|<0.14), allow VAL depth
for i, z in enumerate(ZB):
    wr = sstep(93.0, 98.0, z) * (1 - sstep(108.0, 113.0, z))
    if wr <= 0:
        continue
    js = np.where(~np.isnan(T[i]) & (np.abs(XB) < 0.14))[0]
    if len(js) < 3:
        continue
    hv = upper_hull_fill(XB[js], T[i, js])
    T[i, js] = np.maximum(T[i, js], T[i, js] + wr * (np.maximum(hv - VAL, T[i, js]) - T[i, js]))
# per column: upper convex envelope from the rib top up to the bust apex
LOG["apex"] = []
for j, x in enumerate(XB):
    iz_ = np.where(~np.isnan(T[:, j]))[0]
    if len(iz_) < 5 or abs(x) > 0.135:
        continue
    zc, fc = ZB[iz_], T[iz_, j]
    up = zc <= float(OPT.get("htop", "107"))
    zc2, fc2 = zc[up], fc[up]
    if len(zc2) < 5:
        continue
    ib = len(zc2) - 1
    seg = slice(0, ib + 1)
    hv = upper_hull_fill(zc2[seg], fc2[seg])
    T[iz_[up][seg], j] = np.maximum(fc2[seg], hv)
    if abs(x) > 0.05 and abs(x) < 0.07:
        LOG["apex"].append([round(float(x) * 100), round(float(zc2[ib]), 1)])
D = np.where(np.isnan(F), np.nan, T - F)
# smooth D (normalised convolution, separable gaussian, sigma 1 bin x, 2 bins z) and keep >= 0
def gsm(Dg, sx, sz):
    M = (~np.isnan(Dg)).astype(float); X = np.nan_to_num(Dg)
    def k(s):
        r = np.arange(-3 * int(np.ceil(s)), 3 * int(np.ceil(s)) + 1); g = np.exp(-0.5 * (r / s) ** 2); return g / g.sum()
    kx, kz = k(sx), k(sz)
    cx = lambda Z: np.apply_along_axis(lambda r: np.convolve(r, kx, "same"), 1, Z)
    cz = lambda Z: np.apply_along_axis(lambda r: np.convolve(r, kz, "same"), 0, Z)
    num = cz(cx(X)); den = cz(cx(M))
    return np.where(den > 1e-3, num / np.maximum(den, 1e-6), 0.0)
Ds = np.maximum(gsm(D, 1.2, 2.0), 0.0)
LOG["bridge_D_max_cm"] = round(float(np.nanmax(D)) * 100, 2); LOG["bridge_Ds_max_cm"] = round(float(Ds.max()) * 100, 2)
# vertex displacement (bilinear on grid), forward (-y), scaled by the front mask
gx = np.clip((px - XB[0]) / 0.01, 0, len(XB) - 1.001); gz = np.clip((ph - ZB[0]) / 0.5, 0, len(ZB) - 1.001)
x0_, z0_ = gx.astype(int), gz.astype(int); tx, tz = gx - x0_, gz - z0_
dv = (Ds[z0_, x0_] * (1 - tx) * (1 - tz) + Ds[z0_, x0_ + 1] * tx * (1 - tz) + Ds[z0_ + 1, x0_] * (1 - tx) * tz + Ds[z0_ + 1, x0_ + 1] * tx * tz)
inside = (ph >= ZB[0]) & (ph <= ZB[-1])
dv = np.where(pan & inside, dv * w, 0.0)
# B method: outward-only membrane (constrained Laplacian) in pose space. Hollows rise, convex parts stay.
from mathutils.kdtree import KDTree
pl = np.where(car)[0]
kd = KDTree(len(pl))
for k_, i_ in enumerate(pl):
    kd.insert(Vector(P[i_]), k_)
kd.balance()
dpl = np.array([kd.find(Vector(P[i_]))[2] for i_ in range(nV)]) * 100
fac = w * sstep(float(OPT.get("pl0", "0.8")), float(OPT.get("pl1", "2.5")), dpl) * (1 - sstep(108.0, 114.0, ph)) * sstep(float(OPT.get("h0", "88.5")), float(OPT.get("h1", "94.0")), H0)
dg = bpy.context.evaluated_depsgraph_get(); e_ = o.evaluated_get(dg); mm_ = e_.to_mesh()
N0 = np.array([v.normal[:] for v in mm_.vertices]); e_.to_mesh_clear()
LOG['n0_pos_y_frac_pan'] = float((N0[pan][:, 1] > 0).mean())
N0 = N0 * np.where(N0[:, 1] > 0, -1.0, 1.0)[:, None]
nbm = ~btn & ~(rib & (H0 >= 88))
def lap(X, mask_nb):
    S = np.zeros_like(X); n = np.zeros(nV)
    ma, mb = mask_nb[b], mask_nb[a]
    np.add.at(S, a[ma], X[b[ma]]); np.add.at(n, a[ma], 1)
    np.add.at(S, b[mb], X[a[mb]]); np.add.at(n, b[mb], 1)
    return np.where(n[:, None] > 0, S / np.maximum(n, 1)[:, None] - X, 0.0)
pidx = np.where(pan & (fac > 0))[0]
LOW = -float(OPT.get("bump", "0.15")) / 100.0
Pm = PV17.copy()
for it in range(int(OPT.get("nb", "700"))):
    Pm[pidx] += 0.5 * fac[pidx][:, None] * lap(Pm, nbm)[pidx]
    s_ = np.einsum("ij,ij->i", Pm[pidx] - PV17[pidx], N0[pidx])
    bad = s_ < LOW
    Pm[pidx[bad]] += N0[pidx[bad]] * (LOW - s_[bad])[:, None]
Dd = Pm - PV17
# carry placket + buttons (diffusion from the panel), buttons rigid
cidx = np.where(car)[0]
for _ in range(80):
    Dd[cidx] += 0.8 * lap(Dd, np.ones(nV, bool))[cidx]
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen = np.zeros(nV, bool)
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
    Dd[isl] = Dd[isl].mean(0)
bm.free()
P18 = PV17 + Dd
dm = np.linalg.norm(Dd, axis=1) * 100
LOG["bridge_move_posed_cm_max_mean"] = [round(float(dm.max()), 2), round(float(dm[dm > 1e-3].mean()), 3) if (dm > 1e-3).any() else 0]

# ------------------------------------------------------------------ (3) new weights -> object, inverse LBS with new weights
G.set_weights(o, Wn.astype(np.float32), fi)
W2, gn2 = G.weight_matrix(o)
assert gn2 == gn
LOG["weights_written_maxerr"] = float(np.abs(W2[fi] - Wn[fi]).max())
Mv_new = skin_mats(W2.astype(np.float64), gn)
sel = np.where(free | (dm > 1e-6))[0]
R1 = V0.copy()
R1[sel] = np.einsum("vij,vj->vi", np.linalg.inv(Mv_new[sel]), np.c_[P18[sel], np.ones(len(sel))])[:, :3]
mv = np.linalg.norm(R1 - V0, axis=1) * 100
LOG["rest_move_cm_max_mean"] = [round(float(mv.max()), 2), round(float(mv[mv > 1e-4].mean()), 3)]
LOG["rest_move_outside_sel"] = float(np.delete(mv, sel).max())
o.data.vertices.foreach_set("co", R1.astype(np.float32).ravel()); o.data.update()
C.reset_pose(arm); bpy.context.view_layer.update()
G.set_named_pose(arm, "test2"); bpy.context.view_layer.update()
PVc, _ = G.arrays(o, posed=True)
LOG["posed_check_cm"] = round(float(np.abs(PVc - P18).max()) * 100, 4)
for p in o.data.polygons:
    p.use_smooth = True
LOG["custom_normals"] = bool(o.data.has_custom_normals)
np.save(SD + "v18_sel.npy", sel); np.save(SD + "v18_free.npy", free)
C.reset_pose(arm); bpy.context.view_layer.update()
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v18_work.blend", copy=True)
if EXPORT:
    C.export_fbx(arm, [o], OUTD + "MariaElder_Cardigan_v18.fbx")
json.dump(LOG, open(SD + "g18_build_log.json", "w"), indent=1, default=str)
print("G18LOG", json.dumps(LOG))
print("G18 DONE")
