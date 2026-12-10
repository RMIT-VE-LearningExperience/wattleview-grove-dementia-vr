# G16 build: v16 garment shapes from v14_final.blend (cardigan v14, trousers v13) + the v15 blouse coordinates.
# Rest-pose vertex moves + local weight smoothing only: topology, UVs, slots, vertex groups (bone names) unchanged.
# args after --: [--export 1] [--tag X] [--dome 1.5]
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g16")
import g16lib as G
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
EXPORT = OPT.get("export", "0") == "1"
TAG = OPT.get("tag", "")
SRC = G.P + "garments/v14/v14_final.blend"
OUTD = G.P + "export/garments/v16/"
SD = G.P + "scripts/v3_scratch/g16/"
os.makedirs(OUTD, exist_ok=True)
LOG = {}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["root"]
C.reset_pose(arm)
OB = {k: bpy.data.objects[n] for k, n in (("body", "Body"), ("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers"))}
for o in OB.values():
    o.hide_viewport = False; o.hide_set(False)
    assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6), o.name
bpy.context.view_layer.update()
BV, BT = G.arrays(OB["body"])
SOLE = BV[:, 2].min()
zw = lambda h: SOLE + h / 100.0
hh = lambda z: (z - SOLE) * 100.0
btree = G.bvh(BV, BT)


def getV(o):
    return np.array([v.co[:] for v in o.data.vertices])


def setV(o, V):
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
    o.data.update()


def mats_idx(o, names):
    return {i for i, m in enumerate(o.data.materials) if m and m.name in names}


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smooth2(D, M, sig=2.0, wrap1=False):
    k = np.arange(-int(3 * sig), int(3 * sig) + 1); g = np.exp(-0.5 * (k / sig) ** 2)
    Dz = np.where(M, D, 0.0); W = M.astype(float)
    for ax in (0, 1):
        md = "wrap" if (wrap1 and ax == 1) else "constant"
        f = lambda r: np.convolve(np.pad(r, len(k) // 2, mode=md) if md == "wrap" else r, g, mode="same")[len(k) // 2:-(len(k) // 2)] if md == "wrap" else np.convolve(r, g, mode="same")
        Dz = np.apply_along_axis(f, ax, Dz); W = np.apply_along_axis(f, ax, W)
    return np.where(W > 1e-6, Dz / np.maximum(W, 1e-6), 0.0)


def upper_hull(x, f):
    ok = ~np.isnan(f)
    out = np.full_like(f, np.nan)
    if ok.sum() < 3:
        return out
    up = []
    for p in zip(x[ok], f[ok]):
        while len(up) >= 2 and (up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0]) >= 0:
            up.pop()
        up.append(p)
    hx, hf = np.array(up).T
    out[ok] = np.interp(x[ok], hx, hf)
    return out


def lap_disp(V, V0, nb, w, passes):
    """Laplacian smoothing of the displacement D = V - V0 on verts with weight w > 0."""
    D = V - V0
    sel = np.where(w > 0.01)[0]
    for _ in range(passes):
        Dn = D.copy()
        for i in sel:
            if nb[i]:
                Dn[i] = D[i] + 0.5 * w[i] * (D[nb[i]].mean(0) - D[i])
        D = Dn
    return V0 + D


def push_clear(V, idx, tree, clr, lo=-0.03):
    d, nrm, _ = G.signed_dist(tree, V[idx], 0.03)
    bad = ~np.isnan(d) & (d < clr) & (d > lo)
    V[idx[bad]] += nrm[bad] * (clr - d[bad])[:, None]
    return int(bad.sum())


# blouse = v15 (unchanged unless the armpit step moves it)
setV(OB["blouse"], np.load(SD + "v15_Blouse.npy"))
_V15C = np.load(SD + "v15_Cardigan.npy"); _PROBE = [5228, 17573, 13384, 1734, 5194]
def probe(tag):
    if OPT.get("probe", "0") == "1":
        Vq = getV(OB["cardigan"]); print("G16 PROBE", tag, np.round((Vq[_PROBE] - _V15C[_PROBE]) * 100, 2).tolist())
probe("start")

# ===================================================================== 1. cardigan front (as G15)
XS = np.arange(-0.17, 0.1701, 0.005)
ZS = np.arange(zw(78.0), zw(124.0), 0.005)
BM = G.front_map(btree, XS, ZS)


def front_target(Gm):
    f = -Gm.copy()
    H = hh(ZS)
    for i in range(len(ZS)):
        if 95.0 <= H[i] <= 116.0:
            m = np.abs(XS) <= 0.15
            r = f[i].copy(); r[~m] = np.nan
            u = upper_hull(XS, r)
            f[i] = np.where(m & ~np.isnan(u), np.maximum(f[i], u), f[i])
    for j in range(len(XS)):
        band = (H >= 100.0) & (H <= 112.0) & ~np.isnan(f[:, j])
        if band.sum() < 3:
            continue
        ia = np.where(band)[0][np.nanargmax(f[band, j])]
        for i in range(ia - 1, -1, -1):
            if H[i] < 84.0:
                break
            if not np.isnan(f[i, j]) and not np.isnan(f[i + 1, j]):
                f[i, j] = max(f[i, j], f[i + 1, j])
        col = f[:, j].copy()
        zm = (H >= H[ia]) & (H <= 117.0)
        u = upper_hull(H, np.where(zm, col, np.nan))
        f[:, j] = np.where(zm & ~np.isnan(u), np.maximum(col, u), col)
    return -f


def apply_front(o, skip_names, wz_lo, wz_hi, tag, clr=0.003):
    V = getV(o)
    _, Tm = G.arrays(o, skip_mats=mats_idx(o, skip_names))
    Gm = G.front_map(G.bvh(V, Tm), XS, ZS)
    Tg = front_target(Gm)
    M = ~np.isnan(Gm) & ~np.isnan(Tg)
    Ds = smooth2(np.clip(np.where(M, Tg - Gm, 0.0), -0.025, 0.0), M, 2.0)
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    H = hh(z)
    wz = sstep(wz_lo[0], wz_lo[1], H) * (1 - sstep(wz_hi[0], wz_hi[1], H))
    wx = 1 - sstep(0.11, 0.14, np.abs(x))
    bfy = G.bilinear(np.nan_to_num(BM, nan=0.0), XS, ZS, x, z)
    wf = 1 - sstep(0.03, 0.07, y - bfy)
    gfy = G.bilinear(np.nan_to_num(Gm, nan=-9.0), XS, ZS, x, z)
    wsurf = np.where(gfy < -5, 0.0, 1 - sstep(0.008, 0.02, y - gfy))
    dy = wz * wx * wf * wsurf * G.bilinear(Ds, XS, ZS, x, z)
    V[:, 1] += dy
    mv = np.where(np.abs(dy) > 1e-5)[0]
    n = push_clear(V, mv, btree, clr)
    setV(o, V)
    LOG[tag] = {"moved": int(len(mv)), "max_fwd_cm": round(float(-dy.min()) * 100, 2), "pushed": n}


apply_front(OB["cardigan"], {"M_btn_c", "M_rib"}, (84.0, 87.0), (113.5, 117.0), "cardigan_front")
print("G16 front", LOG["cardigan_front"]); probe("front")

o = OB["cardigan"]
nbC = G.neighbours(o)

# ===================================================================== 2. sleeve take-in: later start (no cap dent), smoothed displacement, no cap Laplacian
V = getV(o); Vs0 = V.copy()
wsl_all = np.zeros(len(V))
for s in "lr":
    a, b = G.bone_w(arm, "upperarm_" + s), G.bone_w(arm, "lowerarm_" + s)
    ax = (b - a); L = np.linalg.norm(ax); ax /= L
    rel = V - a
    t = rel @ ax / L
    radv = rel - np.outer(rel @ ax, ax)
    r = np.linalg.norm(radv, axis=1)
    sidev = np.sign(V[:, 0]) == (1 if s == "l" else -1)
    ms = G.vg_weight(o, [f"upperarm_bck_{s}", f"upperarm_fwd_{s}", f"upperarm_in_{s}", f"upperarm_out_{s}", "upperarm_twist",
                         f"upperarm_tricep_{s}", f"upperarm_bicep_{s}", "lowerarm_", f"clavicle_out_{s}"]) * sidev
    prof = sstep(-0.10, 0.28, t) * (1 - sstep(0.80, 1.20, t))
    delta = 0.0135 * prof * np.clip(ms, 0, 1) * (r < 0.12)
    sel = np.where(delta > 1e-5)[0]
    newr = r.copy()
    for i in sel:
        dirv = radv[i] / max(r[i], 1e-9)
        q = a + ax * (t[i] * L)
        loc, nn, fi, dist = btree.ray_cast(Vector(q), Vector(dirv), 0.2)
        floor = (dist + 0.005) if loc is not None else 0.0
        newr[i] = min(r[i], max(r[i] - delta[i], floor))
    V[sel] = (a + np.outer(t[sel] * L, ax)) + radv[sel] / r[sel, None] * newr[sel, None]
    wsl_all = np.maximum(wsl_all, (sstep(-0.35, -0.15, t) * (1 - sstep(1.1, 1.3, t)) * sidev * (r < 0.14)))
    LOG["sleeve_" + s] = {"moved": int(len(sel)), "max_in_cm": round(float((r - newr).max()) * 100, 2)}
V = lap_disp(V, Vs0, nbC, wsl_all, 8)
mv = np.where(np.linalg.norm(V - Vs0, axis=1) > 1e-5)[0]
LOG["sleeve_floor_push"] = push_clear(V, mv, btree, 0.005)
setV(o, V)
print("G16 sleeve", LOG["sleeve_l"], LOG["sleeve_r"]); probe("sleeve")

# ===================================================================== 2b. one smooth back field: L(theta) * (dome(h) + hull fill)
DOME = float(OPT.get("dome", "1.5")) / 100.0
V = getV(o); Vb0 = V.copy()
hb2 = np.arange(78, 140.1, 1.0)
ycen = []
for h in hb2:
    pts = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (np.abs(BV[:, 0]) < 0.03)]
    ycen.append((pts[:, 1].min() + pts[:, 1].max()) / 2 if len(pts) else np.nan)
ycen = np.array(ycen); ok = ~np.isnan(ycen)
ycen = np.interp(hb2, hb2[ok], ycen[ok])
XK = np.arange(-0.22, 0.2201, 0.005); ZK = np.arange(zw(78.0), zw(138.0), 0.005)
HK = hh(ZK)
_, Tm = G.arrays(o, skip_mats=mats_idx(o, {"M_btn_c"}))
BK0 = G.front_map(G.bvh(V, Tm), XK, ZK, y0=1.0, sign=-1.0)          # rear-most cloth y per (x, z)
MK = ~np.isnan(BK0)
X2, H2 = np.meshgrid(XK, HK)
YC2 = np.interp(H2, hb2, ycen)
TH = np.degrees(np.arctan2(np.abs(X2), np.where(MK, BK0, YC2) - YC2))
LA = np.where(MK & (TH < 85.0), 0.5 * (1 + np.cos(np.pi * np.clip(TH, 0, 85) / 85.0)), 0.0)
LA = smooth2(LA, MK, 2.0)
Ad = DOME * sstep(100.0, 116.0, H2) * (1 - sstep(119.0, 131.0, H2))
dome = LA * Ad
T1 = np.where(MK, BK0 + dome, np.nan)
FILL = np.zeros_like(BK0)
for j in range(len(XK)):
    zm = (HK >= 84.0) & (HK <= 124.0) & MK[:, j]
    u = upper_hull(HK, np.where(zm, T1[:, j], np.nan))
    FILL[:, j] = np.where(zm & ~np.isnan(u), np.clip(u - T1[:, j], 0, 0.03), 0.0)
FILL = smooth2(FILL, MK, 6.0) * LA * sstep(84.0, 92.0, H2) * (1 - sstep(118.0, 128.0, H2))
F = smooth2(dome + FILL, MK, 2.0)
x, y, z = V[:, 0], V[:, 1], V[:, 2]; H = hh(z)
ycv = np.interp(H, hb2, ycen)
wbk = sstep(0.0, 0.03, y - ycv)
dyb = wbk * G.bilinear(F, XK, ZK, x, z)
V[:, 1] += dyb
wpan = wbk * sstep(82.0, 86.0, H) * (1 - sstep(130.0, 134.0, H))
V = lap_disp(V, Vb0, nbC, wpan, 6)
setV(o, V)
LOG["back_field"] = {"dome_cm": DOME * 100, "max_cm": round(float((V - Vb0)[:, 1].max()) * 100, 2), "fill_max_cm": round(float(FILL.max()) * 100, 2),
                     "verts": int(((V - Vb0)[:, 1] > 1e-4).sum())}
np.save(SD + "back_field%s.npy" % TAG, F)
print("G16 back", LOG["back_field"]); probe("back")

# ===================================================================== 2c. armpit weight smoothing (cardigan), local, <= 4 influences
W0, gnC = G.weight_matrix(o)
PWR = float(OPT.get("pwr", "0.10")); PWP = int(OPT.get("pwp", "10"))
V = getV(o)
zone = np.zeros(len(V))
AX = {}
for s, sg in (("l", 1), ("r", -1)):
    AX[s] = G.bone_w(arm, "upperarm_" + s) + np.array([-sg * 0.025, 0.0, -0.075])
    zone = np.maximum(zone, 1 - sstep(PWR - 0.04, PWR, np.linalg.norm(V - AX[s], axis=1)))
Wc = W0.copy()
sel = np.where(zone > 0.01)[0]
for _ in range(PWP):
    Wn = Wc.copy()
    for i in sel:
        if nbC[i]:
            Wn[i] = Wc[i] + 0.5 * zone[i] * (Wc[nbC[i]].mean(0) - Wc[i])
    Wc = Wn
Wc = G.limit_norm(Wc, 4)
G.set_weights(o, Wc, sel)
LOG["armpit_weights"] = {"verts": int(len(sel)), "max_change": round(float(np.abs(Wc[sel] - W0[sel]).max()), 3)}
print("G16 pitW", LOG["armpit_weights"])

# ===================================================================== 3. trousers
o = OB["trousers"]
V = getV(o); V_tr0 = V.copy()
H = hh(V[:, 2])
side = np.sign(V[:, 0])
nbT = G.neighbours(o)


def body_center_y(h):
    pts = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (np.abs(BV[:, 0]) < 0.02)]
    return pts[:, 1].mean() if len(pts) else np.nan


# 3a seat ease (as G15)
hb = np.arange(60, 100.1, 1.0)
yc_tab = np.array([body_center_y(h) for h in hb]); yc_tab = np.where(np.isnan(yc_tab), np.nanmean(yc_tab), yc_tab)
ease_r = np.interp(H, [60, 66, 82, 88, 92.5], [0.0065, 0.0065, 0.0065, 0.0020, 0.0])
wseat = sstep(61, 67, H) * (1 - sstep(92.0, 94.0, H))
ycv = np.interp(H, hb, yc_tab)
rv = np.c_[V[:, 0], V[:, 1] - ycv]; rn = np.linalg.norm(rv, axis=1) + 1e-9
V[:, 0] += wseat * ease_r * rv[:, 0] / rn
V[:, 1] += wseat * ease_r * rv[:, 1] / rn
# 3b rear drape, wider smoothing across x (no column folds)
setV(o, V)
_, TT = G.arrays(o)
XB = np.arange(-0.22, 0.2201, 0.005); ZB = np.arange(zw(50.0), zw(84.0), 0.005)
BKM = G.front_map(G.bvh(V, TT), XB, ZB, y0=1.0, sign=-1.0)
Hb = hh(ZB); TB = BKM.copy()
i80 = int(np.argmin(np.abs(Hb - 80.5)))
for j in range(len(XB)):
    for i in range(i80 - 1, -1, -1):
        if not np.isnan(TB[i, j]) and not np.isnan(TB[i + 1, j]):
            TB[i, j] = max(TB[i, j], TB[i + 1, j] - 0.0035 * 0.5)
Mb = ~np.isnan(BKM)
DB = smooth2(np.where(Mb, TB - BKM, 0.0), Mb, 4.0)
bmap = G.front_map(btree, XB, ZB, y0=1.0, sign=-1.0)
wb = sstep(50, 60, H) * (1 - sstep(79.0, 82.0, H))
rear_body = G.bilinear(np.nan_to_num(bmap, nan=0.0), XB, ZB, V[:, 0], V[:, 2])
wback = sstep(-0.06, -0.02, V[:, 1] - rear_body)
V[:, 1] += wb * wback * np.clip(G.bilinear(DB, XB, ZB, V[:, 0], V[:, 2]), 0, 0.05)
LOG["rear_drape_max_cm"] = round(float(np.nanmax(DB)) * 100, 2)
setV(o, V)
# 3c legs: smooth target radius field R(h, theta) about a straight centre line; ellipse girth table blended into the current shape in R
_, TT = G.arrays(o)
ttree = G.bvh(V, TT)
gt_h = [4.0, 31.2, 41.7, 55.8, 62.0, 70.0]
gt_g = [45.0, 47.0, 50.0, 60.0, 63.0, 66.0]
DTH = 0.5
TH = np.arange(4.0, 74.01, DTH)
DA = 5.0
ANG = np.radians(np.arange(0, 360, DA))


def ell_per(a, b):
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))


legLOG = {}
LSIG = float(OPT.get("lsig", "24")); DMAX = float(OPT.get("dmax", "0.05")); WE0 = float(OPT.get("we0", "60"))
for s, sg in (("l", 1), ("r", -1)):
    cx = []; cy = []
    for h in TH:
        sl = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (sg * BV[:, 0] > 0.005) & (sg * BV[:, 0] < 0.2)]
        sl = sl[np.abs(sl[:, 1] - np.median(sl[:, 1])) < 0.12] if len(sl) else sl
        if len(sl) < 4:
            cx.append(np.nan); cy.append(np.nan); continue
        cx.append((sl[:, 0].min() + sl[:, 0].max()) / 2); cy.append((sl[:, 1].min() + sl[:, 1].max()) / 2)
    cx = np.array(cx); cy = np.array(cy)
    fm = ~np.isnan(cx) & (TH >= 10) & (TH <= 60)
    px = np.polyfit(TH[fm], cx[fm], 1); py = np.polyfit(TH[fm], cy[fm], 1)
    Re = np.zeros((len(TH), len(ANG))); Rf = np.zeros_like(Re); Rc = np.full_like(Re, np.nan)
    ctr = np.zeros((len(TH), 2))
    for i, h in enumerate(TH):
        g = np.interp(h, gt_h, gt_g) / 100.0
        a = g / ell_per(1.0, 1.10); b = 1.10 * a
        x0 = np.polyval(px, h); y0 = np.polyval(py, h)
        x0 = sg * max(sg * x0, (0.005 if h < 60 else 0.002) + a)
        ctr[i] = (x0, y0)
        for k, th in enumerate(ANG):
            dv = Vector((math.cos(th), math.sin(th), 0.0))
            Re[i, k] = 1.0 / math.sqrt((math.cos(th) / a) ** 2 + (math.sin(th) / b) ** 2)
            q = Vector((x0, y0, zw(h)))
            loc, nn, fi, dist = btree.ray_cast(q, dv, 0.2)
            Rf[i, k] = dist + 0.006 if loc is not None else 0.0
            loc, nn, fi, dist = ttree.ray_cast(q, dv, 0.25)
            if loc is not None:
                Rc[i, k] = dist
    Mk = ~np.isnan(Rc)
    Rcs = np.where(Mk, Rc, 0.0)
    wE = (1 - sstep(WE0, 72.0, TH))[:, None]
    Rt = wE * np.maximum(Re, Rf) + (1 - wE) * Rcs
    Rt = smooth2(Rt, Mk, 4.0, wrap1=True)              # 2 cm along h, 20 deg around
    Rt = np.maximum(Rt, Rf)
    D = smooth2(np.where(Mk, Rt - Rcs, 0.0), Mk, 2.0, wrap1=True)
    D = np.clip(D, -0.025, DMAX)                       # no far-side ray outlier moves (crotch / top)
    kh = np.arange(-24, 25); gk = np.exp(-0.5 * (kh / LSIG) ** 2)   # extra smoothing along h only (LSIG * 0.5 cm)
    Dp = np.pad(np.where(Mk, D, 0.0), ((24, 24), (0, 0)), mode="edge"); Wp = np.pad(Mk * 1.0, ((24, 24), (0, 0)), mode="edge")
    Dh = np.apply_along_axis(lambda r: np.convolve(r, gk, mode="same"), 0, Dp)[24:-24]
    Wh = np.apply_along_axis(lambda r: np.convolve(r, gk, mode="same"), 0, Wp)[24:-24]
    D = np.where(Wh > 1e-6, Dh / np.maximum(Wh, 1e-6), 0.0)
    D = np.maximum(D, np.where(Mk, Rf - Rcs, 0.0))                       # no far-side ray outlier moves (crotch / top)
    sel = np.where((side == sg) & (H < 74.0) & (H > 2.0))[0]
    hv = H[sel]
    cxv = np.interp(hv, TH, ctr[:, 0]); cyv = np.interp(hv, TH, ctr[:, 1])
    rvx = V[sel, 0] - cxv; rvy = V[sel, 1] - cyv
    th = np.mod(np.arctan2(rvy, rvx), 2 * math.pi)
    fz = np.clip((hv - TH[0]) / DTH, 0, len(TH) - 1.001); fa = th / math.radians(DA)
    i0 = fz.astype(int); a0 = fz - i0; k0 = fa.astype(int) % len(ANG); k1 = (k0 + 1) % len(ANG); b0 = fa - np.floor(fa)
    dd = (D[i0, k0] * (1 - a0) * (1 - b0) + D[i0 + 1, k0] * a0 * (1 - b0) + D[i0, k1] * (1 - a0) * b0 + D[i0 + 1, k1] * a0 * b0)
    s_w = 1 - sstep(68.0, 74.0, hv)
    rn = np.sqrt(rvx ** 2 + rvy ** 2) + 1e-9
    V[sel, 0] += s_w * dd * rvx / rn
    V[sel, 1] += s_w * dd * rvy / rn
    legLOG[s] = {"max_out_cm": round(float(np.max(D)) * 100, 2), "max_in_cm": round(float(np.min(D)) * 100, 2)}
LOG["legs"] = legLOG
print("G16 legs", legLOG)
# 3d displacement smoothing: hip-leg band and the back of the knee
Ht = hh(V_tr0[:, 2])
ws = np.maximum(sstep(48, 54, Ht) * (1 - sstep(74, 78, Ht)), 0.8 * sstep(30, 34, Ht) * (1 - sstep(50, 54, Ht)))
V = lap_disp(V, V_tr0, nbT, ws, 14)
mv = np.where(np.linalg.norm(V - V_tr0, axis=1) > 1e-5)[0]
LOG["trousers_pushed"] = push_clear(V, mv, btree, 0.003)
setV(o, V)

# ===================================================================== 4. armpit clearance solve (test pose 2): blouse, then cardigan; >= 0.9 cm in the zone
def zone_w(V):
    z = np.zeros(len(V))
    for s in "lr":
        z = np.maximum(z, 1 - sstep(0.07, 0.10, np.linalg.norm(V - AX[s], axis=1)))
    return z * sstep(100.0, 103.0, hh(V[:, 2]))       # armpit fold only: below h 100 the elbow meets the waist (pose contact)


def armpit_solve(o, target, iters, extra_trees=()):
    V0 = getV(o)
    zw_ = zone_w(V0)
    zi = np.where(zw_ > 0.01)[0]
    kd = KDTree(len(V0))
    for i, p in enumerate(V0):
        kd.insert(p, i)
    kd.balance()
    nb = G.neighbours(o)
    hist = []
    for it in range(iters):
        V = getV(o)
        G.set_named_pose(arm, "test2")
        PB, PT = G.arrays(OB["body"], posed=True)
        PV = G.arrays(o, posed=True)[0]
        d, _, _ = G.signed_dist(G.bvh(PB, PT), PV[zi], 0.05)
        C.reset_pose(arm); bpy.context.view_layer.update()
        d = np.nan_to_num(d, nan=1.0)
        hist.append(round(float(d.min()) * 100, 2))
        defc = np.clip(target - d, 0, 0.03) * zw_[zi]
        if defc.max() < 2e-4:
            break
        dr, nr, _ = G.signed_dist(btree, V[zi], 0.06)
        P = np.zeros_like(V)
        mag = np.zeros(len(V))
        for k in np.where(defc > 2e-4)[0]:
            i = zi[k]
            for (co, j, dist) in kd.find_range(V[i], 0.02):
                f = defc[k] * (1 - dist / 0.02) ** 2 * 1.0
                if f > mag[j]:
                    mag[j] = f; P[j] = nr[k] * f
        P = lap_disp(V0 + P, V0, nb, (mag > 0) * 1.0 + 0.0, 3) - V0
        V = V + P * 1.1
        setV(o, V)
    LOG["armpit_solve_" + o.name] = {"posed_min_cm_per_iter": hist, "max_move_cm": round(float(np.linalg.norm(getV(o) - V0, axis=1).max()) * 100, 2)}
    print("G16 pit", o.name, LOG["armpit_solve_" + o.name])


Vbl0 = getV(OB["blouse"])
PIT = OPT.get("pit", "b")
if PIT in ("1", "b"):
    armpit_solve(OB["blouse"], 0.009, 6)
if PIT == "1":
    armpit_solve(OB["cardigan"], 0.009, 6)
LOG["blouse_changed"] = bool(np.abs(getV(OB["blouse"]) - Vbl0).max() > 1e-6)
# cardigan over blouse >= 0.2 cm (rest), cardigan over body >= 0.3 (rest)
BLV, BLT = G.arrays(OB["blouse"], skip_mats=mats_idx(OB["blouse"], {"M_btn_b"}))
o = OB["cardigan"]; V = getV(o)
Hc = hh(V[:, 2])
idx = np.where((Hc > 84) & (Hc < 126) & (np.linalg.norm(V - _V15C, axis=1) > 5e-4))[0]   # only verts G16 moved (v15 passed G15's push)
Vc0 = V.copy()
LOG["card_over_blouse_push"] = push_clear(V, idx, G.bvh(BLV, BLT), 0.002, lo=-0.006)   # deeper = open-mesh sign error, not a crossing
wq = np.zeros(len(V)); wq[idx] = 1.0
V = lap_disp(V, Vc0, nbC, wq, 2)
LOG["card_over_blouse_max_cm"] = round(float(np.linalg.norm(V - Vc0, axis=1).max()) * 100, 2)
setV(o, V); probe("cob")

# ===================================================================== save + export
for o in OB.values():
    o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v16_work%s.blend" % TAG, copy=True)
json.dump(LOG, open(SD + "build_log%s.json" % TAG, "w"), indent=1, default=str)
if EXPORT:
    kinds = [("cardigan", "Cardigan"), ("trousers", "Trousers")] + ([("blouse", "Blouse")] if LOG["blouse_changed"] else [])
    for k, nm in kinds:
        C.export_fbx(arm, [OB[k]], OUTD + "MariaElder_%s_v16%s.fbx" % (nm, TAG))
    LOG["fbx_scales"] = {nm: C.fbx_node_scales(OUTD + "MariaElder_%s_v16%s.fbx" % (nm, TAG)) for _, nm in kinds}
    json.dump(LOG, open(SD + "build_log%s.json" % TAG, "w"), indent=1, default=str)
print("G16 DONE")
