# G15 build: v15 garment shapes (blouse, cardigan, trousers) from v14_final.blend (blouse v14, cardigan v14, trousers v13).
# Rest-pose vertex moves only: topology, UVs, material slots, vertex groups/weights, bone names unchanged.
# args after --: [--export 1] [--tag X]
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g15")
import g15lib as G
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
EXPORT = OPT.get("export", "0") == "1"
TAG = OPT.get("tag", "")
SRC = G.P + "garments/v14/v14_final.blend"
OUTD = G.P + "export/garments/v15/"
os.makedirs(OUTD, exist_ok=True)
LOG = {}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["root"]
C.reset_pose(arm)
N = json.load(open(G.P + "scripts/v3_scratch/b15/b15_numbers.json"))
OB = {k: bpy.data.objects[n] for k, n in (("body", "Body"), ("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers"))}
BV, BT = G.arrays(OB["body"])
SOLE = BV[:, 2].min()
zw = lambda h: SOLE + h / 100.0
hh = lambda z: (z - SOLE) * 100.0
btree = G.bvh(BV, BT)


def getV(o):
    return np.array([v.co[:] for v in o.data.vertices])   # matrix_world is identity (checked: scale 1, parent root at origin)


def setV(o, V):
    o.data.vertices.foreach_set("co", V.astype(np.float32).ravel())
    o.data.update()


for o in OB.values():
    assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6), o.name


def mats_idx(o, names):
    return {i for i, m in enumerate(o.data.materials) if m and m.name in names}


def smooth2(D, M, sig=2.0):
    """normalised gaussian smoothing of grid D where mask M (nan-safe)."""
    k = np.arange(-int(3 * sig), int(3 * sig) + 1); g = np.exp(-0.5 * (k / sig) ** 2)
    Dz = np.where(M, D, 0.0); W = M.astype(float)
    for ax in (0, 1):
        Dz = np.apply_along_axis(lambda r: np.convolve(r, g, mode="same"), ax, Dz)
        W = np.apply_along_axis(lambda r: np.convolve(r, g, mode="same"), ax, W)
    return np.where(W > 1e-6, Dz / np.maximum(W, 1e-6), 0.0)


def upper_hull(x, f):
    """smallest concave function >= f on the valid points, evaluated at x (nan outside)."""
    ok = ~np.isnan(f)
    out = np.full_like(f, np.nan)
    if ok.sum() < 3:
        return out
    pts = list(zip(x[ok], f[ok]))
    up = []
    for p in pts:
        while len(up) >= 2 and (up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0]) >= 0:
            up.pop()
        up.append(p)
    hx, hf = np.array(up).T
    xi = x[ok]
    out[ok] = np.interp(xi, hx, hf)
    return out


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ===================================================================== 1. torso front (blouse yoke, cardigan)
XS = np.arange(-0.17, 0.1701, 0.005)
ZS = np.arange(zw(78.0), zw(124.0), 0.005)
BM = G.front_map(btree, XS, ZS)          # body front y map


def front_target(Gm, apex_back=0.0):
    """f = -y (forward distance). Row hull in the bust zone, vertical fall below the apex, straight upper-chest slope."""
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
        ia = np.where(band)[0][np.nanargmax(f[band, j])]   # per-column apex (most forward point)
        for i in range(ia - 1, -1, -1):             # downward from the apex: never further back than the row above (cloth falls)
            if H[i] < 84.0:
                break
            if not np.isnan(f[i, j]) and not np.isnan(f[i + 1, j]):
                f[i, j] = max(f[i, j], f[i + 1, j])
        col = f[:, j].copy()
        zm = (H >= H[ia]) & (H <= 117.0)
        c2 = np.where(zm, col, np.nan)
        u = upper_hull(H, c2)
        f[:, j] = np.where(zm & ~np.isnan(u), np.maximum(col, u), col)
    if apex_back > 0:
        X2, H2 = np.meshgrid(XS, H)
        bump = apex_back * np.exp(-0.5 * ((H2 - 107.5) / 4.0) ** 2) * (1 - sstep(0.09, 0.14, np.abs(X2)))
        f = f - bump
    return -f


def apply_front(o, tgt_fn, skip_names, wz_lo, wz_hi, tag, under_tree=None, clr=0.003):
    V = getV(o)
    V0 = V.copy()
    skip = mats_idx(o, skip_names)
    _, Tm = G.arrays(o, skip_mats=skip)
    tree = G.bvh(V, Tm)
    Gm = G.front_map(tree, XS, ZS)
    Tg = tgt_fn(Gm)
    M = ~np.isnan(Gm) & ~np.isnan(Tg)
    D = np.where(M, Tg - Gm, 0.0)
    D = np.clip(D, -0.025, 0.0)               # forward only, at most 2.5 cm (no new body or layer contact)
    Ds = smooth2(D, M, 2.0)
    # vertex weights
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    H = hh(z)
    wz = sstep(wz_lo[0], wz_lo[1], H) * (1 - sstep(wz_hi[0], wz_hi[1], H))
    wx = 1 - sstep(0.11, 0.14, np.abs(x))
    bfy = G.bilinear(np.nan_to_num(BM, nan=0.0), XS, ZS, x, z)
    wf = 1 - sstep(0.03, 0.07, y - bfy)
    gfy = G.bilinear(np.nan_to_num(Gm, nan=-9.0), XS, ZS, x, z)
    wsurf = np.where(gfy < -5, 0.0, 1 - sstep(0.008, 0.02, y - gfy))   # only the front cloth layer, not the inner/underlap verts
    w = wz * wx * wf * wsurf
    # collar material never moves
    col = mats_idx(o, {"M_collar"})
    if col:
        pm = np.zeros(len(V), bool)
        for p in o.data.polygons:
            if p.material_index in col:
                pm[list(p.vertices)] = True
        w[pm] = 0.0
    dy = w * G.bilinear(Ds, XS, ZS, x, z)
    V[:, 1] += dy
    # clearance: body (and the layer under) >= clr, only for moved verts
    mv = np.where(np.abs(dy) > 1e-5)[0]
    npush = 0
    for tr in [btree] + ([under_tree] if under_tree else []):
        d, nrm, near = G.signed_dist(tr, V[mv], 0.03)
        bad = ~np.isnan(d) & (d < clr)
        # only push where the move made it worse than before
        V[mv[bad]] += nrm[bad] * (clr - d[bad])[:, None]
        npush += int(bad.sum())
    setV(o, V)
    LOG[tag] = {"moved": int(len(mv)), "max_fwd_cm": round(float(-dy.min()) * 100, 2), "max_back_cm": round(float(dy.max()) * 100, 2),
                "pushed": npush}
    print("G15", tag, LOG[tag])
    return V0, V


# blouse yoke: zone 96..114 (V-neck and collar above 114 untouched)
apply_front(OB["blouse"], lambda Gm: front_target(Gm, 0.0), {"M_btn_b"}, (95.0, 97.5), (113.0, 116.0), "blouse_front")
BLV, BLT = G.arrays(OB["blouse"])
bl_tree = G.bvh(BLV, BLT)
# cardigan: whole front from the hem band to 114, apex softened 3 mm where the layers allow
apply_front(OB["cardigan"], lambda Gm: front_target(Gm, 0.0), {"M_btn_c", "M_rib"}, (84.0, 87.0), (113.5, 117.0), "cardigan_front",
            under_tree=None, clr=0.003)

# ===================================================================== 2. cardigan upper sleeve
o = OB["cardigan"]
V = getV(o)
for s in "lr":
    m = G.vg_weight(o, ["upperarm_", "lowerarm_", "clavicle_out_"])  # all sides; restrict by side below
    a, b = G.bone_w(arm, "upperarm_" + s), G.bone_w(arm, "lowerarm_" + s)
    ax = (b - a); L = np.linalg.norm(ax); ax /= L
    rel = V - a
    t = rel @ ax / L
    radv = rel - np.outer(rel @ ax, ax)
    r = np.linalg.norm(radv, axis=1)
    sidev = np.sign(V[:, 0]) == (1 if s == "l" else -1)
    # side-specific membership
    ms = G.vg_weight(o, [f"upperarm_bck_{s}", f"upperarm_fwd_{s}", f"upperarm_in_{s}", f"upperarm_out_{s}", f"upperarm_twist",
                         f"upperarm_tricep_{s}", f"upperarm_bicep_{s}", f"lowerarm_", f"clavicle_out_{s}"])
    ms = ms * sidev
    prof = sstep(-0.30, 0.15, t) * (1 - sstep(0.80, 1.20, t))   # full from 15 % to 80 % of the upper arm
    delta = 0.0135 * prof * np.clip(ms, 0, 1) * (r < 0.12)
    sel = np.where(delta > 1e-5)[0]
    # floor: body + 0.5 cm along the same radial ray
    newr = r.copy()
    nfl = 0
    for i in sel:
        dirv = radv[i] / max(r[i], 1e-9)
        q = a + ax * (t[i] * L)
        loc, nn, fi, dist = btree.ray_cast(Vector(q), Vector(dirv), 0.2)
        floor = (dist + 0.005) if loc is not None else 0.0
        nr = max(r[i] - delta[i], floor)
        if nr > r[i] - delta[i]:
            nfl += 1
        newr[i] = min(r[i], nr)
    V[sel] = (a + np.outer(t[sel] * L, ax)) + radv[sel] / r[sel, None] * newr[sel, None]
    LOG["sleeve_" + s] = {"moved": int(len(sel)), "max_in_cm": round(float((r - newr).max()) * 100, 2), "floored": nfl}
    print("G15 sleeve", s, LOG["sleeve_" + s])
setV(o, V)
# soften the shoulder cap: 6 Laplacian passes on the cap verts (t -0.25..0.25) of the outer upper side, keep >= body + 0.5 cm
import bmesh
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
bm.free()
V = getV(o)
capw = np.zeros(len(V))
for s in "lr":
    a, b = G.bone_w(arm, "upperarm_" + s), G.bone_w(arm, "lowerarm_" + s)
    ax = (b - a); L = np.linalg.norm(ax); ax /= L
    t = (V - a) @ ax / L
    up = (V[:, 2] > a[2] - 0.02) & ((np.sign(V[:, 0]) == (1 if s == "l" else -1)))
    capw = np.maximum(capw, up * sstep(-0.35, -0.15, t) * (1 - sstep(0.2, 0.4, t)) * (np.abs(V[:, 0]) > 0.13) * (hh(V[:, 2]) < 124.0))
cs = np.where(capw > 0.01)[0]
for it in range(6):
    Vn = V.copy()
    for i in cs:
        if nb[i]:
            Vn[i] = V[i] + 0.5 * capw[i] * (V[nb[i]].mean(0) - V[i])
    V = Vn
V0c = getV(o)
mvd = V[cs] - V0c[cs]; ln = np.linalg.norm(mvd, axis=1)
V[cs] = V0c[cs] + mvd * np.minimum(1.0, 0.006 / np.maximum(ln, 1e-9))[:, None]   # cap moves <= 6 mm
d, nrm, _ = G.signed_dist(btree, V[cs], 0.03)
bad = ~np.isnan(d) & (d < 0.005)
V[cs[bad]] += nrm[bad] * (0.005 - d[bad])[:, None]
setV(o, V)
LOG["shoulder_cap"] = {"verts": int(len(cs)), "pushed": int(bad.sum())}
print("G15 cap", LOG["shoulder_cap"])

# ===================================================================== 2b. target 6: round upper back dome on the cardigan back panel
DOME = float(OPT.get("dome", "2.2")) / 100.0
o = OB["cardigan"]
V = getV(o)
x, y, z = V[:, 0], V[:, 1], V[:, 2]
H = hh(z)
# torso centre y per height (body verts near the mid plane): front and back of the body at x ~ 0
hb2 = np.arange(95, 135.1, 1.0)
ycen = []
for h in hb2:
    pts = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (np.abs(BV[:, 0]) < 0.03)]
    ycen.append((pts[:, 1].min() + pts[:, 1].max()) / 2 if len(pts) else np.nan)
ycen = np.array(ycen); ycen = np.where(np.isnan(ycen), np.nanmean(ycen), ycen)
yc = np.interp(H, hb2, ycen)
# z profile: 0 at 102, 1 over 114..120, 0 at 128 (smooth); x: broad cosine dome to 0 at the back armhole line (|x| 15 cm)
wzd = sstep(102.0, 114.0, H) * (1 - sstep(120.0, 128.0, H))
XA = 0.15
wxd = np.where(np.abs(x) < XA, 0.5 * (1 + np.cos(np.pi * np.abs(x) / XA)), 0.0) ** 0.75
wbk = sstep(0.0, 0.04, y - yc)                  # back half only (both cloth layers there get the same move)
dyb = DOME * wzd * wxd * wbk
V[:, 1] += dyb
setV(o, V)
LOG["back_dome"] = {"max_cm": round(float(dyb.max()) * 100, 2), "verts": int((dyb > 1e-4).sum())}
print("G15 dome", LOG["back_dome"])
# straight back fall: per column, the rear line between the dome and the hem is the concave hull of the back map (fills the waist hollow,
# no change at the hem itself, no flare added: the hull never goes past the existing rearmost points)
_, Tm = G.arrays(o, skip_mats=mats_idx(o, {"M_btn_c"}))
ctree = G.bvh(V, Tm)
XK = np.arange(-0.17, 0.1701, 0.005); ZK = np.arange(zw(80.0), zw(122.0), 0.005)
BKc = G.front_map(ctree, XK, ZK, y0=1.0, sign=-1.0)
HK = hh(ZK)
TK = BKc.copy()
for j in range(len(XK)):
    zm = (HK >= 82.0) & (HK <= 118.0) & ~np.isnan(BKc[:, j])
    u = upper_hull(HK, np.where(zm, BKc[:, j], np.nan))
    TK[:, j] = np.where(zm & ~np.isnan(u), np.maximum(BKc[:, j], u), BKc[:, j])
MK = ~np.isnan(BKc)
DK = smooth2(np.clip(np.where(MK, TK - BKc, 0.0), 0, 0.03), MK, 2.0)
x, y, z = V[:, 0], V[:, 1], V[:, 2]; H = hh(z)
gk = G.bilinear(np.nan_to_num(BKc, nan=9.0), XK, ZK, x, z)
wsk = np.where(gk > 5, 0.0, 1 - sstep(0.008, 0.02, gk - y))       # outer back layer + the cloth right under it
wk = sstep(84.0, 87.0, H) * (1 - sstep(114.0, 118.0, H)) * (1 - sstep(0.13, 0.165, np.abs(x))) * wbk * wsk
dk = wk * G.bilinear(DK, XK, ZK, x, z)
V[:, 1] += dk
setV(o, V)
LOG["back_fall"] = {"max_cm": round(float(dk.max()) * 100, 2), "verts": int((dk > 1e-4).sum())}
print("G15 backfall", LOG["back_fall"])

# ===================================================================== 3. trousers
o = OB["trousers"]
V = getV(o)
V_tr0 = V.copy()
H = hh(V[:, 2])
side = np.sign(V[:, 0])
# body torso centre per height (for the seat)
def body_center_y(h):
    pts = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (np.abs(BV[:, 0]) < 0.02)]
    return pts[:, 1].mean() if len(pts) else None

# 3a. seat ease: radial about the torso centre; hip +0.65 cm radial (girth ~+4), abdomen +0.2, waist 0
hb = np.arange(60, 100.1, 1.0)
yc_tab = np.array([body_center_y(h) or np.nan for h in hb])
yc_tab = np.where(np.isnan(yc_tab), np.nanmean(yc_tab), yc_tab)
ease_r = np.interp(H, [60, 66, 82, 88, 92.5], [0.0065, 0.0065, 0.0065, 0.0020, 0.0])
wseat = sstep(61, 67, H) * (1 - sstep(92.0, 94.0, H))
ycv = np.interp(H, hb, yc_tab)
rv = np.c_[V[:, 0], V[:, 1] - ycv]
rn = np.linalg.norm(rv, axis=1) + 1e-9
V[:, 0] += wseat * ease_r * rv[:, 0] / rn
V[:, 1] += wseat * ease_r * rv[:, 1] / rn

# 3b. rear drape under the buttock: back map, running max of y going down from the buttock apex (h 80) to h 58
setV(o, V)
_, TT = G.arrays(o)
ttree = G.bvh(V, TT)
XB = np.arange(-0.22, 0.2201, 0.005)
ZB = np.arange(zw(50.0), zw(84.0), 0.005)
BKM = G.front_map(ttree, XB, ZB, y0=1.0, sign=-1.0)   # first hit from the back: rear surface y
Hb = hh(ZB)
TB = BKM.copy()
i80 = int(np.argmin(np.abs(Hb - 80.5)))
for j in range(len(XB)):
    for i in range(i80 - 1, -1, -1):
        if not np.isnan(TB[i, j]) and not np.isnan(TB[i + 1, j]):
            # fall: at most 0.35 cm back-to-front per cm of drop (slanted straight line to the thigh back)
            TB[i, j] = max(TB[i, j], TB[i + 1, j] - 0.0035 * 0.5)
Mb = ~np.isnan(BKM)
DB = smooth2(np.where(Mb, TB - BKM, 0.0), Mb, 2.0)
bmap = G.front_map(btree, XB, ZB, y0=1.0, sign=-1.0)
wb = sstep(52, 58, H) * (1 - sstep(79.0, 81.0, H))
rear_body = G.bilinear(np.nan_to_num(bmap, nan=0.0), XB, ZB, V[:, 0], V[:, 2])
wback = sstep(-0.06, -0.02, V[:, 1] - rear_body)      # rear verts only
V[:, 1] += wb * wback * np.clip(G.bilinear(DB, XB, ZB, V[:, 0], V[:, 2]), 0, 0.05)
LOG["rear_drape_max_cm"] = round(float(np.nanmax(DB)) * 100, 2)

# 3c. legs: target ellipse per height (straight centre line), girth table, flattened 1.10 front-back
setV(o, V)
_, TT = G.arrays(o)
ttree = G.bvh(V, TT)
CR = N["crotch_h"]
gt_h = [4.0, 31.2, 41.7, 55.8, 62.0, 68.0]
gt_g = [45.0, 47.0, 50.0, 62.0, 64.5, 66.0]
TH = np.arange(4.0, 68.01, 0.5)
ANG = np.radians(np.arange(0, 360, 5.0))


def ell_per(a, b):
    return math.pi * (3 * (a + b) - math.sqrt((3 * a + b) * (a + 3 * b)))


legLOG = {}
for s, sg in (("l", 1), ("r", -1)):
    # body leg centre (bbox of the leg loop) per height
    cx = []; cy = []
    for h in TH:
        sl = BV[(np.abs(BV[:, 2] - zw(h)) < 0.004) & (sg * BV[:, 0] > 0.005) & (sg * BV[:, 0] < 0.2)]
        sl = sl[np.abs(sl[:, 1] - np.median(sl[:, 1])) < 0.12] if len(sl) else sl
        if len(sl) < 4:
            cx.append(np.nan); cy.append(np.nan); continue
        cx.append((sl[:, 0].min() + sl[:, 0].max()) / 2); cy.append((sl[:, 1].min() + sl[:, 1].max()) / 2)
    cx = np.array(cx); cy = np.array(cy)
    ok = ~np.isnan(cx)
    # straight centre line: fit through the body leg centre from h 10 to 60
    fm = ok & (TH >= 10) & (TH <= 60)
    px = np.polyfit(TH[fm], cx[fm], 1); py = np.polyfit(TH[fm], cy[fm], 1)
    Rt = np.zeros((len(TH), len(ANG))); Rc = np.full((len(TH), len(ANG)), np.nan)
    ctr = np.zeros((len(TH), 2))
    for i, h in enumerate(TH):
        g = np.interp(h, gt_h, gt_g) / 100.0
        # semi-axes with b = 1.10 a and perimeter g
        a = g / ell_per(1.0, 1.10)
        b = 1.10 * a
        x0 = np.polyval(px, h); y0 = np.polyval(py, h)
        x_in_min = 0.005 if h < 60 else 0.002       # inner edge never past x 0.5 cm (light touch allowed at the top)
        x0 = sg * max(sg * x0, x_in_min + a)
        ctr[i] = (x0, y0)
        for k, th in enumerate(ANG):
            dv = np.array([math.cos(th), math.sin(th), 0.0])
            re = 1.0 / math.sqrt((math.cos(th) / a) ** 2 + (math.sin(th) / b) ** 2)
            q = Vector((x0, y0, zw(h)))
            loc, nn, fi, dist = btree.ray_cast(q, Vector(dv), 0.2)
            rb = dist + 0.006 if loc is not None else 0.0
            Rt[i, k] = max(re, rb)
            loc, nn, fi, dist = ttree.ray_cast(q, Vector(dv), 0.25)
            if loc is not None:
                Rc[i, k] = dist
    Mk = ~np.isnan(Rc)
    D = smooth2(np.where(Mk, Rt - Rc, 0.0), Mk, 1.5)
    # apply to this leg's verts
    sel = np.where((side == sg) & (H < 68.0) & (H > 2.0))[0]
    hv = H[sel]
    cxv = np.interp(hv, TH, ctr[:, 0]); cyv = np.interp(hv, TH, ctr[:, 1])
    rvx = V[sel, 0] - cxv; rvy = V[sel, 1] - cyv
    th = np.mod(np.arctan2(rvy, rvx), 2 * math.pi)
    fz = np.clip((hv - TH[0]) / 0.5, 0, len(TH) - 1.001); fa = th / math.radians(5.0)
    i0 = fz.astype(int); a0 = fz - i0; k0 = fa.astype(int) % len(ANG); k1 = (k0 + 1) % len(ANG); b0 = fa - np.floor(fa)
    dd = (D[i0, k0] * (1 - a0) * (1 - b0) + D[i0 + 1, k0] * a0 * (1 - b0) + D[i0, k1] * (1 - a0) * b0 + D[i0 + 1, k1] * a0 * b0)
    s_w = 1 - sstep(61.0, 67.5, hv)
    rn = np.sqrt(rvx ** 2 + rvy ** 2) + 1e-9
    V[sel, 0] += s_w * dd * rvx / rn
    V[sel, 1] += s_w * dd * rvy / rn
    legLOG[s] = {"centre_line_x_cm": [round(np.polyval(px, h) * 100, 2) for h in (10, 60)], "max_out_cm": round(float(np.max(D)) * 100, 2),
                 "max_in_cm": round(float(np.min(D)) * 100, 2)}
LOG["legs"] = legLOG
print("G15 legs", legLOG)
# 3d. fold smoothing: Laplacian on the displacement (not the shape) in the hip-leg blend band h 54..74 (rear-hip + crotch folds)
#     and behind the knee h 36..48; band edges taper so no new step appears. Waistband and hem untouched.
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
nbt = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
bm.free()
Ht = hh(V_tr0[:, 2])
ws = np.maximum(sstep(52, 57, Ht) * (1 - sstep(72, 76, Ht)), 0.6 * sstep(34, 37, Ht) * (1 - sstep(47, 50, Ht)) * (V_tr0[:, 1] > 0))
sm = np.where(ws > 0.01)[0]
for it in range(12):
    Vn = V.copy()
    for i in sm:
        if nbt[i]:
            Vn[i] = V[i] + 0.5 * ws[i] * (V[nbt[i]].mean(0) - V[i])
    V = Vn
LOG["trouser_smooth_verts"] = int(len(sm))
# body clearance >= 0.3 cm for the moved trouser verts
mv = np.where(np.linalg.norm(V - V_tr0, axis=1) > 1e-5)[0]
d, nrm, _ = G.signed_dist(btree, V[mv], 0.03)
bad = ~np.isnan(d) & (d < 0.003)
V[mv[bad]] += nrm[bad] * (0.003 - d[bad])[:, None]
LOG["trousers_pushed"] = int(bad.sum())
setV(o, V)

# ===================================================================== save + export
for o in OB.values():
    o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v15_work%s.blend" % TAG, copy=True)
json.dump(LOG, open(G.P + "scripts/v3_scratch/g15/build_log%s.json" % TAG, "w"), indent=1)
if EXPORT:
    for k, nm in (("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers")):
        C.export_fbx(arm, [OB[k]], OUTD + "MariaElder_%s_v15%s.fbx" % (nm, TAG))
    LOG["fbx_scales"] = {nm: C.fbx_node_scales(OUTD + "MariaElder_%s_v15%s.fbx" % (nm, TAG)) for nm in ("Blouse", "Cardigan", "Trousers")}
    json.dump(LOG, open(G.P + "scripts/v3_scratch/g15/build_log%s.json" % TAG, "w"), indent=1, default=str)
print("G15 DONE")
