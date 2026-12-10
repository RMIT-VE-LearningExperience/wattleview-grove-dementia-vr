"""v12 garments: post-operations on the v11 r16 result (v11_final_r16.blend).
blender -b --factory-startup -P post_v12.py -- --src <v11_final_r16.blend> [--export 1] [--render 1] [--tag x]
Stages: bust bridge + hang (cardigan, blouse follows), neckline pull-in, new shirt collar (stand + fall, 1.5 mm),
blouse placket + buttons, rib smoothing, sleeve ease + folds, trouser crotch smoothing, cardigan solidify 3 mm,
renders (rest + 2 test poses), export (same settings as r16)."""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C

A_ = C.args()
CHAR = C.CHAR
OUTD = os.path.join(CHAR, "garments", "v12")
REND = os.path.join(OUTD, "renders" + ("_" + A_["tag"] if "tag" in A_ else ""))
EXPD = os.path.join(OUTD, "export")
os.makedirs(REND, exist_ok=True); os.makedirs(EXPD, exist_ok=True)
SRC = A_.get("src", os.path.join(CHAR, "garments", "v11", "v11_final_r16.blend"))
fA = lambda k, d: float(A_.get(k, d))
NUM = {"src": SRC}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]; fit = bpy.data.objects["FitBody"]
bl = bpy.data.objects["Blouse"]; car = bpy.data.objects["Cardigan"]; tr = bpy.data.objects["Trousers"]
C.reset_pose(arm)
for o in list(bpy.data.objects):
    if o.name.startswith("FoundationProxy"):
        bpy.data.objects.remove(o)


def bh(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


def coords(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)


def set_coords(ob, X):
    ob.data.vertices.foreach_set("co", np.ascontiguousarray(X, dtype=np.float64).ravel()); ob.data.update()


def bvh_of(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); t = BVHTree.FromBMesh(bm); bm.free(); return t


def vmats(ob):
    n = len(ob.data.vertices); nm = len(ob.data.materials)
    M = np.zeros((n, nm), bool)
    for p in ob.data.polygons:
        M[list(p.vertices), p.material_index] = True
    return M


def clamp_out(X, tree, clr, mask=None, maxd=0.03):
    """push points that are closer than clr (or inside) to the surface out along its normal."""
    n = 0
    for i in (np.nonzero(mask)[0] if mask is not None else range(len(X))):
        loc, nr, fi, d = tree.find_nearest(Vector(X[i]), maxd)
        if loc is None:
            continue
        v = Vector(X[i]) - loc
        s = v.dot(nr)
        if s < clr:
            X[i] = np.array(loc + nr * clr); n += 1
    return n


fit_t = bvh_of(fit)
body_t = bvh_of(body)
t0 = time.time()

# ============================================================================ 1. bust bridge (cardigan + blouse)
XC = coords(car); MC = vmats(car)
isbtn = MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]
surf = ~isbtn
Pb = coords(body)
sl = Pb[(np.abs(Pb[:, 2] - 1.05) < 0.01) & (np.abs(Pb[:, 0]) < 0.12)]
YC = float((sl[:, 1].min() + sl[:, 1].max()) / 2)
NUM["bust_axis_y"] = YC


def cyl(X):
    dx = X[:, 0]; dy = X[:, 1] - YC
    return np.degrees(np.arctan2(dx, -dy)), np.hypot(dx, dy)


Z0, Z1, DZ = 0.75, 1.20, 0.01
AZS = np.arange(-90, 90.1, 3.0)
nz, na = int(round((Z1 - Z0) / DZ)) + 1, len(AZS)
azc, rc = cyl(XC)
zi = np.clip(np.round((XC[:, 2] - Z0) / DZ).astype(int), 0, nz - 1)
ai = np.clip(np.round((azc + 90) / 3.0).astype(int), 0, na - 1)
src = surf & (np.abs(azc) <= 72) & (XC[:, 2] >= Z0 - 0.005) & (XC[:, 2] <= Z1 + 0.005) & (np.abs(XC[:, 0]) < 0.17)
R0 = np.full((nz, na), np.nan)
for i in np.nonzero(src)[0]:
    if np.isnan(R0[zi[i], ai[i]]) or rc[i] > R0[zi[i], ai[i]]:
        R0[zi[i], ai[i]] = rc[i]
# fill missing bins per row by linear interpolation
for k in range(nz):
    ok = ~np.isnan(R0[k])
    if ok.sum() >= 2:
        R0[k] = np.interp(AZS, AZS[ok], R0[k][ok])
    elif k > 0:
        R0[k] = R0[k - 1]


def hull2(P):
    P = sorted(map(tuple, P))
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def ray_hull(H, az):
    d = np.array([math.sin(math.radians(az)), -math.cos(math.radians(az))])
    best = 0.0
    for j in range(len(H)):
        a = np.array(H[j]); b = np.array(H[(j + 1) % len(H)])
        e = b - a; M = np.array([[d[0], -e[0]], [d[1], -e[1]]])
        if abs(np.linalg.det(M)) < 1e-12: continue
        t, s = np.linalg.solve(M, a)
        if t > 0 and -1e-9 <= s <= 1 + 1e-9: best = max(best, t)
    return best


EASE = fA("bust_ease", 0.004)
HANG = fA("hang", 0.25)
RN = R0.copy()
use = np.abs(AZS) <= 72
for k in range(nz):
    P = np.c_[R0[k][use] * np.sin(np.radians(AZS[use])), -R0[k][use] * np.cos(np.radians(AZS[use]))]
    P = np.r_[P, [[0.0, 0.0]]]
    H = hull2(P)
    for j, a in enumerate(AZS):
        if abs(a) <= 72:
            RN[k, j] = max(R0[k, j], ray_hull(H, a))
RN += EASE
# hang below the apex
zs = Z0 + np.arange(nz) * DZ
for j in range(na):
    band = (zs >= 1.00) & (zs <= 1.15)
    kap = np.nonzero(band)[0][np.argmax(RN[band, j])]
    for k in range(kap - 1, -1, -1):
        RN[k, j] = max(RN[k, j], RN[k + 1, j] - HANG * DZ)


def blur(G, it):
    G = G.copy()
    for _ in range(it):
        P = np.pad(G, 1, mode="edge")
        G = (P[1:-1, 1:-1] * 4 + P[:-2, 1:-1] + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]) / 8
    return G


D = blur(RN - R0, int(fA("bust_blur", 8)))
D = np.maximum(D, 0)
# vertical fades: top (neck) and hem (blouse over the rib by ~1 cm)
ft = np.clip((1.19 - zs) / 0.05, 0, 1)
fh = 0.35 + 0.65 * np.clip((zs - 0.77) / 0.10, 0, 1)
D *= (ft * fh)[:, None]
NUM["bust_disp_max_cm"] = round(float(D.max()) * 100, 2)


def dsample(z, az):
    zf = np.clip((z - Z0) / DZ, 0, nz - 1.001); af = np.clip((az + 90) / 3.0, 0, na - 1.001)
    z0 = np.floor(zf).astype(int); a0 = np.floor(af).astype(int); tz = zf - z0; ta = af - a0
    return (D[z0, a0] * (1 - tz) * (1 - ta) + D[z0 + 1, a0] * tz * (1 - ta) + D[z0, a0 + 1] * (1 - tz) * ta
            + D[z0 + 1, a0 + 1] * tz * ta)


def wside(az, x):
    return np.clip((88 - np.abs(az)) / 25, 0, 1) * np.clip((0.19 - np.abs(x)) / 0.04, 0, 1)


def radial_move(X, d):
    dx = X[:, 0]; dy = X[:, 1] - YC; r = np.maximum(np.hypot(dx, dy), 1e-6)
    X[:, 0] += d * dx / r; X[:, 1] += d * dy / r


dC = dsample(XC[:, 2], azc) * wside(azc, XC[:, 0])
# buttons move rigidly with their island centre
bm = bmesh.new(); bm.from_mesh(car.data); bm.verts.ensure_lookup_table()
seen = set(); islands = []
for v in bm.verts:
    if not isbtn[v.index] or v.index in seen: continue
    st = [v]; isl = []
    seen.add(v.index)
    while st:
        u = st.pop(); isl.append(u.index)
        for e in u.link_edges:
            w = e.other_vert(u)
            if isbtn[w.index] and w.index not in seen:
                seen.add(w.index); st.append(w)
    islands.append(isl)
bm.free()
NUM["cardigan_buttons"] = len(islands)
for isl in islands:
    c = XC[isl].mean(0)
    a, _ = cyl(c[None]); dd = dsample(np.array([c[2]]), a) * wside(a, np.array([c[0]]))
    dx = c[0]; dy = c[1] - YC; r = math.hypot(dx, dy)
    XC[isl, 0] += dd[0] * dx / r; XC[isl, 1] += dd[0] * dy / r
radial_move(XC, np.where(isbtn, 0.0, dC))
set_coords(car, XC)

XB = coords(bl); MB = vmats(bl)
azb, rb = cyl(XB)
dB = dsample(XB[:, 2], azb) * wside(azb, XB[:, 0])
radial_move(XB, dB)
set_coords(bl, XB)
C.log("bust done", NUM["bust_disp_max_cm"])

# ============================================================================ neck frame
O = bh("neck_01"); AX = (bh("neck_02") - O).normalized()
EF = (Vector((0, -1, 0)) - AX * AX.dot(Vector((0, -1, 0)))).normalized(); EX = Vector((1, 0, 0))


def ndir(th):
    t = math.radians(th); return EF * math.cos(t) + EX * math.sin(t)


def npolar(p):
    q = Vector(p) - O; h = q.dot(AX); r = q - AX * h
    return h, r.length, math.degrees(math.atan2(r.dot(EX), r.dot(EF)))


def rneck(th, h):
    p = O + AX * h
    loc, n, i, d = fit_t.ray_cast(p, ndir(th), 0.3)
    return (loc - p).length if loc is not None else 0.06


# ============================================================================ 2. cardigan neckline pull-in
GAP = fA("collar_gap", 0.010)
CAR_OFF = fA("car_neck_off", GAP + 0.0045)
XC = coords(car)
bmc = bmesh.new(); bmc.from_mesh(car.data); bmc.verts.ensure_lookup_table()
bnd = [v.index for v in bmc.verts if v.is_boundary]
bmc.free()
nb = []
for i in bnd:
    h, r, th = npolar(XC[i])
    if -0.06 < h < 0.03 and r < 0.13 and abs(th) > 32:
        s = r - (rneck(th, h) + CAR_OFF)
        nb.append((i, th, s))
nb.sort(key=lambda t: t[1])
S = np.array([t[2] for t in nb])
for _ in range(6):
    S = np.r_[S[0], (S[:-2] + 2 * S[1:-1] + S[2:]) / 4, S[-1]]
S = np.maximum(S, 0)
w_th = np.array([np.clip((abs(t[1]) - 32) / 18, 0, 1) for t in nb])
S *= w_th
NUM["neck_pull_cm"] = [round(float(S.min()) * 100, 2), round(float(S.max()) * 100, 2)]
kd = KDTree(len(nb))
for j, t in enumerate(nb): kd.insert(Vector(XC[t[0]]), j)
kd.balance()
FALL = 0.05
moved = np.zeros(len(XC), bool)
for i in range(len(XC)):
    hits = kd.find_range(Vector(XC[i]), FALL)
    if not hits: continue
    ws = 0; ss = 0
    for co, j, d in hits:
        w = (1 - d / FALL) ** 2; ws += w; ss += w * S[j]
    co, j, d = kd.find(Vector(XC[i]))
    s = (ss / ws) * (1 - d / FALL) ** 2
    if s <= 1e-5: continue
    h, r, th = npolar(XC[i])
    dv = ndir(th)
    XC[i] -= np.array(dv) * s; moved[i] = True
n1 = clamp_out(XC, fit_t, 0.005, moved)
set_coords(car, XC)
C.log("neck pull-in", NUM["neck_pull_cm"], "clamped", n1)

# ============================================================================ 6. rib smoothing (before solidify)
bmc = bmesh.new(); bmc.from_mesh(car.data)
ribv = [v for v in bmc.verts if v.link_faces and all(f.material_index == 1 for f in v.link_faces)]
for _ in range(int(fA("rib_smooth", 6))):
    bmesh.ops.smooth_vert(bmc, verts=ribv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
# waist dents: smooth the knit body between the hem rib and the bust (not the front band / buttons)
wsv = [v for v in bmc.verts if v.link_faces and all(f.material_index == 0 for f in v.link_faces) and not v.is_boundary
       and fA("waist_z0", 0.84) < v.co.z < fA("waist_z1", 1.03) and abs(v.co.x) > 0.05 and abs(v.co.x) < 0.22]
for _ in range(int(fA("waist_smooth", 25))):
    bmesh.ops.smooth_vert(bmc, verts=wsv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=False)
bmc.to_mesh(car.data); bmc.free(); car.data.update()
# cardigan clearance vs the body before the collar is built (the collar then lies on the final knit surface)
XC = coords(car); MC = vmats(car)
clamp_out(XC, fit_t, 0.0045, ~(MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]))
set_coords(car, XC)
# blouse strip under the cardigan: stay inside it
car_t = bvh_of(car)
XB = coords(bl); MB = vmats(bl)
nbl = 0
for i in range(len(XB)):
    if not MB[i, 0] or MB[i, 1]: continue
    h, r, th = npolar(XB[i])
    if h < -0.09 or abs(th) < 30: continue
    loc, nr, fi, d = car_t.find_nearest(Vector(XB[i]), 0.015)
    if loc is None: continue
    v = Vector(XB[i]) - loc
    if v.length > 1e-6 and abs(v.normalized().dot(nr)) < 0.6: continue
    if v.dot(nr) > -0.002:
        XB[i] = np.array(loc - nr * 0.002); nbl += 1
clamp_out(XB, fit_t, 0.0015, MB[:, 0] & ~MB[:, 1])
set_coords(bl, XB)
NUM["blouse_pushed_under_neck"] = nbl

# ============================================================================ 3. new collar
# old collar verts -> weight source; then delete old collar faces
gnames = [g.name for g in bl.vertex_groups]


def vweights(ob, idx):
    out = []
    for i in idx:
        out.append([(ob.vertex_groups[g.group].name, g.weight) for g in ob.data.vertices[i].groups])
    return out


old_col = np.nonzero(MB[:, 1] & ~MB[:, 0])[0]
old_bl = np.nonzero(MB[:, 0])[0]
W_col = vweights(bl, old_col); W_bl = vweights(bl, old_bl)
kd_col = KDTree(len(old_col))
for j, i in enumerate(old_col): kd_col.insert(Vector(XB[i]), j)
kd_col.balance()
kd_bl = KDTree(len(old_bl))
for j, i in enumerate(old_bl): kd_bl.insert(Vector(XB[i]), j)
kd_bl.balance()
bmb = bmesh.new(); bmb.from_mesh(bl.data)
bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if f.material_index == 1], context='FACES')
bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
bmb.to_mesh(bl.data); bmb.free(); bl.data.update()
bl_t = bvh_of(bl)

TH0 = fA("collar_th0", 8.5)
HA = [(0, -0.006), (45, -0.004), (90, -0.006), (135, -0.016), (180, -0.022)]


def h_attach(at):
    return float(np.interp(at, [a for a, _ in HA], [h for _, h in HA]))


def sstep(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


cols = list(np.arange(TH0, 360 - TH0 + 1e-6, 2.0))
NS, NR, NF = 5, 5, 12
rows = NS + NR + NF + 1
G = np.zeros((len(cols), rows, 3))
gaps = []
for ci, th in enumerate(cols):
    at = th if th <= 180 else 360 - th
    sg = 1 if th <= 180 else -1
    ha = h_attach(at); hs = 0.020 + 0.005 * (at / 180)
    pts = []
    for k in range(NS + 1):
        h = ha + hs * k / NS
        pts.append((h, rneck(th, h) + GAP, th))
    gaps.append(GAP)
    ht, rt = pts[-1][0], pts[-1][1]
    R = 0.0028
    for k in range(1, NR + 1):
        ph = math.pi - math.pi * k / NR
        pts.append((ht + R * math.sin(ph) * 1.1, rt + R + R * math.cos(ph), th))
    leaf = 0.042 + 0.013 * sstep(1 - (at - TH0) / 35.0)
    alpha = math.radians(18 + 14 * (1 - at / 180) + 10 * sstep(1 - (at - TH0) / 40.0))
    dl = math.radians(11.0) * max(0.0, 1 - (at - TH0) / 28.0)
    h, r = ht, rt + 2 * R
    for k in range(1, NF + 1):
        u = k / NF
        a = alpha * (0.55 + 0.9 * u)
        h -= leaf / NF * math.cos(a); r += leaf / NF * math.sin(a)
        pts.append((h, r, th + sg * math.degrees(dl) * u))
    for k, (h, r, t) in enumerate(pts):
        G[ci, k] = np.array(O + AX * h + ndir(t) * r)
FALL0 = NS + 2  # first row that may move (after the roll top)


def smooth_grid(G, it, r0):
    for _ in range(it):
        P = G.copy()
        P[1:-1, r0:-1] = (G[:-2, r0:-1] + G[2:, r0:-1] + G[1:-1, r0 - 1:-2] + G[1:-1, r0 + 1:]) / 4 * 0.5 + G[1:-1, r0:-1] * 0.5
        P[1:-1, -1] = (G[:-2, -1] + G[2:, -1]) / 4 + G[1:-1, -1] * 0.5
        G = P
    return G


flat = lambda G: G.reshape(-1, 3)
CLR_C, CLR_B = fA("col_clr_c", 0.0035), fA("col_clr_b", 0.003)


def floor_r(h, th):
    p = O + AX * h; d = ndir(th); best = 0.0
    for tree, clr in ((car_t, CLR_C), (bl_t, CLR_B)):
        hit = tree.ray_cast(p, d, 0.25)
        if hit[0] is not None:
            best = max(best, hit[3] + clr)
    return best




def inside_push(p, clr_scale=1.0):
    """return p moved out of cardigan / blouse / body to the clearance (None if no change)."""
    q = Vector(p); moved = False
    for tree, clr in ((car_t, CLR_C), (bl_t, CLR_B), (fit_t, 0.005)):
        loc, nr, fi, d = tree.find_nearest(q, 0.03)
        if loc is None: continue
        v = q - loc
        if v.length > 1e-6 and abs(v.normalized().dot(nr)) < 0.5 and v.dot(nr) > 0: continue
        if v.dot(nr) < clr * clr_scale:
            q = loc + nr * clr * clr_scale; moved = True
    return q, moved


# walk each column down from the roll with fixed step length; the floor is a ray from the neck axis (cardigan,
# blouse): the leaf drapes on the knit and keeps its length
def floor_r(h, th):
    best = 0.0
    for dh, dt in ((0, 0), (0.004, 0), (-0.004, 0), (0, 1.5), (0, -1.5)):
        p = O + AX * (h + dh); d = ndir(th + dt)
        for tree, clr in ((car_t, CLR_C), (bl_t, CLR_B)):
            hit = tree.ray_cast(p, d, 0.25)
            if hit[0] is not None:
                best = max(best, hit[3] + clr)
    return best


def walk(G):
    for ci in range(len(cols)):
        for k in range(FALL0, rows):
            prev = Vector(G[ci, k - 1]); q = Vector(G[ci, k]); step = fA("_", 0) or None
            step = STEP[ci, k]
            for _ in range(5):
                h, r, th = npolar(q)
                f = floor_r(h, th)
                if r >= f - 1e-5: break
                q = O + AX * h + ndir(th) * f
                q = prev + (q - prev).normalized() * step
            G[ci, k] = np.array(q)
    return G


STEP = np.zeros((len(cols), rows))
STEP[:, 1:] = np.linalg.norm(np.diff(G, axis=1), axis=2)
G = walk(G)
for it in range(int(fA("col_iters", 3))):
    P = G.copy()
    P[1:-1, FALL0:] = (G[:-2, FALL0:] + G[2:, FALL0:]) * 0.25 + G[1:-1, FALL0:] * 0.5
    G = walk(P)
# final: floor only (no length rule) so nothing is left under the knit
for ci in range(len(cols)):
    for k in range(FALL0, rows):
        h, r, th = npolar(G[ci, k]); f = floor_r(h, th)
        if r < f: G[ci, k] = np.array(O + AX * h + ndir(th) * f)
# vertical lift: on the flat shoulder tops the radial floor gives almost no vertical clearance -> lift the fall
# so it is at least col_lift above the knit (ray from above), spread to the neighbours so there is no step
LIFT = fA("col_lift", 0.0055); UPZ = Vector((0, 0, 1))
for it in range(3):
    dz = np.zeros((len(cols), rows))
    for ci in range(len(cols)):
        for k in range(FALL0 + 1, rows):
            p = Vector(G[ci, k]); th = npolar(p)[2]
            if min(th % 360, 360 - th % 360) < 25: continue
            for tree in (car_t, bl_t):
                hit = tree.ray_cast(p + UPZ * 0.03, -UPZ, 0.06)
                if hit[0] is not None:
                    need = (hit[0] - p).dot(UPZ) + LIFT
                    if 0 < need < 0.02: dz[ci, k] = max(dz[ci, k], need)
    for s in range(3):
        d2 = dz.copy()
        d2[1:-1] = np.maximum(dz[1:-1], 0.5 * (dz[:-2] + dz[2:]))
        d2[:, 1:-1] = np.maximum(d2[:, 1:-1], 0.5 * (d2[:, :-2] + d2[:, 2:]))
        dz = d2
    G[:, :, 2] += dz
    NUM.setdefault("collar_lift_max_cm", []).append(round(float(dz.max()) * 100, 2))
# collar mesh (single sheet), then solidify 1.5 mm
verts = flat(G).tolist(); faces = []
for ci in range(len(cols) - 1):
    for k in range(rows - 1):
        a = ci * rows + k; faces.append((a, a + 1, a + rows + 1, a + rows))
col = C.new_obj("ColTmp", verts, faces)
uvl = col.data.uv_layers.new(name="UVMap")
# u round the collar (arc length at the stand base), v along the profile; 100 cm per UV unit (1 m = 1 unit)
U = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G[:, 0], axis=0), axis=1))]
V = np.c_[np.zeros(len(cols)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), axis=1)]
for p in col.data.polygons:
    for li in p.loop_indices:
        vi = col.data.loops[li].vertex_index; ci, k = divmod(vi, rows)
        uvl.data[li].uv = (U[ci], V[ci, k])
col.data.materials.append(bpy.data.materials["M_collar"])
# outward normals
col.data.update()
nrm = np.mean([(p.center - O).dot(p.normal) for p in col.data.polygons[:200]])
if nrm < 0:
    for p in col.data.polygons: p.flip()
md = col.modifiers.new("S", 'SOLIDIFY'); md.thickness = 0.0015; md.offset = -1.0; md.use_rim = True; md.use_even_offset = False
C.select_only(col); bpy.ops.object.modifier_apply(modifier="S")
pass  # bevel removed (spikes)
for p in col.data.polygons: p.use_smooth = True
NUM["collar_stand_cm"] = [2.0, 2.5]; NUM["collar_thick_mm"] = 1.5


def copy_weights(dst, src_kd, src_w):
    for g in gnames:
        if dst.vertex_groups.get(g) is None: dst.vertex_groups.new(name=g)
    for v in dst.data.vertices:
        co, j, d = src_kd.find(dst.matrix_world @ v.co)
        for g, w in src_w[j]:
            dst.vertex_groups[g].add([v.index], w, 'REPLACE')


copy_weights(col, kd_col, W_col)

# ============================================================================ 3b. placket + buttons
car_t = bvh_of(car)
zc_top = None
PL = []  # rows of (z, pts)
z = 1.205
pl_rows = []
while z > 0.93:
    o = Vector((0, -0.5, z))
    hb = bl_t.ray_cast(o, Vector((0, 1, 0)), 1.0); hc = car_t.ray_cast(o, Vector((0, 1, 0)), 1.0)
    if hb[0] is not None:
        covered = hc[0] is not None and hc[3] < hb[3] - 0.001
        pl_rows.append((z, covered))
    z -= 0.004
# keep the uncovered rows + 1.5 cm under the cardigan
zu = [z for z, c in pl_rows if not c]
NUM["placket_rows"] = len(zu)
pv, pf = [], []
if zu:
    zt, zb = max(zu), min(zu) - 0.015
    # top: stop under the collar points (stand base at the front)
    zt = min(zt, (O + AX * h_attach(0) + EF * rneck(0, h_attach(0))).z - 0.004)
    zs_p = np.arange(zt, zb, -0.004)
    xs = np.array([-0.0125, -0.0115, -0.009, 0.009, 0.0115, 0.0125])
    lift = np.array([0.0002, 0.0012, 0.0015, 0.0015, 0.0012, 0.0002])
    for zz in zs_p:
        for x, lf in zip(xs, lift):
            loc = bl_t.ray_cast(Vector((x, -0.5, zz)), Vector((0, 1, 0)), 1.0)[0]
            if loc is None: loc = Vector((x, -0.1, zz))
            pv.append((loc.x, loc.y - lf, loc.z))
    nx = len(xs)
    for r in range(len(zs_p) - 1):
        for c in range(nx - 1):
            a = r * nx + c; pf.append((a, a + nx, a + nx + 1, a + 1))
    plk = C.new_obj("Placket", pv, pf)
    uvp = plk.data.uv_layers.new(name="UVMap")
    for p in plk.data.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            vi = plk.data.loops[li].vertex_index; r, c = divmod(vi, nx)
            uvp.data[li].uv = (float(xs[c] + 0.0125), float(zs_p[0] - zs_p[r]))
    plk.data.materials.append(bpy.data.materials["M_blouse"])
    copy_weights(plk, kd_bl, W_bl)
    # buttons 1.1 cm, every 7 cm from 1.5 cm under the top, only where not covered
    mbtn = bpy.data.materials.get("M_btn_b") or C.flat_mat("M_btn_b", C.COL["bbutton"], 0.4)
    bz = []
    zz = zt - 0.015
    while zz > min(zu) - 0.002:
        bz.append(zz); zz -= 0.07
    bv, bf = [], []
    for zz in bz:
        loc = bl_t.ray_cast(Vector((0, -0.5, zz)), Vector((0, 1, 0)), 1.0)[0]
        c = Vector((0, loc.y - 0.0015, zz))
        base = len(bv); n = 16
        for ring, (rr, dy) in enumerate(((0.0055, 0.0), (0.0055, -0.0018), (0.0045, -0.0028))):
            for k in range(n):
                a = 2 * math.pi * k / n
                bv.append((c.x + rr * math.cos(a), c.y + dy, c.z + rr * math.sin(a)))
        bv.append((c.x, c.y - 0.003, c.z)); ctr = len(bv) - 1
        for ring in range(2):
            for k in range(n):
                a = base + ring * n + k; b = base + ring * n + (k + 1) % n
                bf.append((a, b, b + n, a + n))
        for k in range(n):
            bf.append((base + 2 * n + k, base + 2 * n + (k + 1) % n, ctr))
    btn = C.new_obj("BBtn", bv, bf)
    btn.data.uv_layers.new(name="UVMap")
    btn.data.materials.append(mbtn)
    for p in btn.data.polygons: p.use_smooth = True
    copy_weights(btn, kd_bl, W_bl)
    NUM["blouse_buttons"] = len(bz)
    parts = [col, plk, btn]
else:
    parts = [col]
for o in parts:
    o.parent = arm
C.select_only(bl)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = bl
bpy.ops.object.join()
NUM["blouse_slots"] = [m.name for m in bl.data.materials]
C.log("collar + placket", NUM.get("blouse_buttons"))


# ============================================================================ 5. sleeves: ease + folds
XC = coords(car); MC = vmats(car)
isbtn = MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]
UPE, FOE = fA("ua_add", 0.0085), fA("fa_add", 0.0012)
nsl = 0
for s, sg in (("l", 1), ("r", -1)):
    S0, E0, W0 = bh("upperarm_" + s), bh("lowerarm_" + s), bh("hand_" + s)
    # arm weight per vert (upperarm / lowerarm / hand groups): torso verts near the arm are not pushed
    gids = {g.index for g in car.vertex_groups if g.name.startswith(("upperarm", "lowerarm", "hand")) and g.name.endswith("_" + s)}
    AW = np.zeros(len(XC))
    for v in car.data.vertices:
        AW[v.index] = min(1.0, sum(g.weight for g in v.groups if g.group in gids))
    for i in range(len(XC)):
        if isbtn[i] or XC[i, 0] * sg < 0.12: continue
        p = Vector(XC[i])
        best = None
        for (a, b, seg) in ((S0, E0, 0), (E0, W0, 1)):
            ab = b - a; t = (p - a).dot(ab) / ab.length_squared
            if -0.05 <= t <= 1.02:
                q = a + ab * min(max(t, 0), 1); d = (p - q).length
                if best is None or d < best[0]: best = (d, seg, t, q, ab)
        if best is None or best[0] > 0.11: continue
        d, seg, t, q, ab = best
        rv = p - q
        if rv.length < 1e-6: continue
        rn_ = rv.normalized()
        if seg == 0:
            add = UPE * sstep((t - 0.02) / 0.2)
            sax = t * ab.length
        else:
            add = FOE + (UPE - FOE) * (1 - sstep(t / 0.25))
            w = sstep((t - 0.78) / 0.19)   # close on the wrist (cuff ease ~2 cm)
            add = add * (1 - w) + w * fA("wr_add", -0.005)
            sax = (E0 - S0).length + t * ab.length
        # folds: inner elbow (front side of the arm) and stacking above the cuff
        L1 = (E0 - S0).length; L2 = (W0 - E0).length
        fr = max(0.0, rn_.dot(Vector((0, -1, 0))))
        de = sax - L1
        add += 0.0035 * math.cos(2 * math.pi * de / 0.028) * math.exp(-(de / 0.045) ** 2) * fr ** 2
        dc = (L1 + L2) - sax
        add += 0.0016 * math.cos(2 * math.pi * dc / 0.022) * math.exp(-((dc - 0.06) / 0.03) ** 2)
        XC[i] += np.array(rn_ * add * sstep((AW[i] - 0.2) / 0.6)); nsl += 1
set_coords(car, XC)
NUM["sleeve_verts"] = nsl
NUM["sleeve_add_cm"] = {"upper_radius": UPE * 100, "fore_radius": FOE * 100}

# ============================================================================ 7. trousers: smooth crotch / upper thigh
XT = coords(tr)
cz = min(bh("thigh_l").z, bh("thigh_r").z) - 0.06
NUM["crotch_z"] = round(cz, 3)
bmt = bmesh.new(); bmt.from_mesh(tr.data); bmt.verts.ensure_lookup_table()
tv = [v for v in bmt.verts if (cz - 0.16) < v.co.z < (cz + 0.07) and abs(v.co.x) < 0.14 and not v.is_boundary
      and all(f.material_index == 0 for f in v.link_faces)]
tv_idx = [v.index for v in tv]
for _ in range(int(fA("tr_smooth", 12))):
    bmesh.ops.smooth_vert(bmt, verts=tv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmt.to_mesh(tr.data); bmt.free(); tr.data.update()
XT = coords(tr); mtv = np.zeros(len(XT), bool); mtv[tv_idx] = True
NUM["trouser_smoothed"] = int(mtv.sum()); NUM["trouser_clamped"] = clamp_out(XT, fit_t, 0.004, mtv)
set_coords(tr, XT)

# ============================================================================ final cardigan clearance vs body + blouse layering
XC = coords(car); MC = vmats(car)
NUM["car_clamped_body"] = clamp_out(XC, fit_t, 0.0045, ~(MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]))
set_coords(car, XC)
car_t = bvh_of(car)
# blouse body (not collar/placket/buttons) stays under the cardigan where it is covered (radial from the bust axis)
XB = coords(bl); MB = vmats(bl)
nu = 0
for i in np.nonzero(MB[:, 0] & ~MB[:, 1] & ~MB[:, 2])[0]:
    p = Vector(XB[i])
    loc, nr, fi, d = car_t.find_nearest(p, 0.012)
    if loc is None: continue
    v = p - loc
    if v.length > 1e-6 and abs(v.normalized().dot(nr)) < 0.6: continue
    dpush = 0.0025
    if v.dot(nr) > -dpush:
        XB[i] = np.array(loc - nr * dpush); nu += 1
set_coords(bl, XB)
NUM["blouse_pushed_under"] = nu

# ============================================================================ 4. cardigan thickness 3 mm (inward), buttons excluded
bmc = bmesh.new(); bmc.from_mesh(car.data)
nrm = np.mean([(f.calc_center_median() - Vector((0, YC, f.calc_center_median().z))).dot(f.normal)
               for f in bmc.faces if f.material_index == 0 and abs(f.calc_center_median().x) < 0.12][:500])
bmc.free()
NUM["car_normals_out"] = bool(nrm > 0)
# split the buttons off (own object), solidify the knit + rib, join the buttons back (slot order kept)
C.select_only(car)
bpy.ops.object.duplicate()
btc = bpy.context.active_object
bmc = bmesh.new(); bmc.from_mesh(btc.data)
bmesh.ops.delete(bmc, geom=[f for f in bmc.faces if f.material_index != 2], context='FACES')
bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if not v.link_faces], context='VERTS')
bmc.to_mesh(btc.data); bmc.free()
bmc = bmesh.new(); bmc.from_mesh(car.data)
bmesh.ops.delete(bmc, geom=[f for f in bmc.faces if f.material_index == 2], context='FACES')
bmesh.ops.delete(bmc, geom=[v for v in bmc.verts if not v.link_faces], context='VERTS')
bmc.to_mesh(car.data); bmc.free()
md = car.modifiers.new("S", 'SOLIDIFY'); md.thickness = fA("car_thick", 0.003); md.offset = -1.0 if nrm > 0 else 1.0
md.use_rim = True; md.use_even_offset = False; md.material_offset_rim = 0
C.select_only(car)
while car.modifiers[0].name != "S":
    bpy.ops.object.modifier_move_up(modifier="S")
bpy.ops.object.modifier_apply(modifier="S")
pass  # bevel removed (spikes)
C.select_only(car); btc.select_set(True); bpy.context.view_layer.objects.active = car
bpy.ops.object.join()
for p in car.data.polygons: p.use_smooth = True
C.log("solidify done")

# blouse body vs the solid cardigan: covered blouse verts stay 1.5 mm behind the inner knit surface
car_t2 = bvh_of(car)
def fix_blouse():
    XB = coords(bl); MB = vmats(bl)
    nfix = 0
    for i in np.nonzero(MB[:, 0] & ~MB[:, 1] & ~MB[:, 2])[0]:
        p = Vector(XB[i])
        if p.z < 0.7: continue
        dxy = Vector((p.x, p.y - YC, 0.0))
        if abs(p.x) > 0.13:
            continue
        if dxy.length < 1e-6: continue
        dout = dxy.normalized()
        hit = car_t2.ray_cast(p + dout * 0.0001, dout, 0.02)
        if hit[0] is not None:
            if dout.dot(hit[1]) < 0:   # inner surface ahead: blouse is behind the knit
                if hit[3] < 0.0015:
                    XB[i] = np.array(p - dout * (0.0015 - hit[3])); nfix += 1
                continue
            # outer surface ahead: blouse is inside the knit -> move behind the inner surface
            hin = car_t2.ray_cast(p - dout * 0.0001, -dout, 0.02)
            if hin[0] is not None:
                XB[i] = np.array(hin[0] - dout * 0.0015); nfix += 1
            continue
        hin = car_t2.ray_cast(p - dout * 0.0001, -dout, 0.008)
        if hin[0] is not None and (-dout).dot(hin[1]) < 0:   # blouse in front of the knit -> behind it
            h2 = car_t2.ray_cast(hin[0] - dout * 0.0002, -dout, 0.02)
            tgt = (h2[0] if h2[0] is not None else hin[0] - dout * fA("car_thick", 0.003)) - dout * 0.0015
            XB[i] = np.array(tgt); nfix += 1
    # front pass: a blouse vert in front of the band (ray back along +y hits the outer knit face) -> behind the band
    YB = Vector((0, 1, 0))
    for i in np.nonzero(MB[:, 0] & ~MB[:, 1] & ~MB[:, 2])[0]:
        p = Vector(XB[i])
        if p.z < 0.75 or abs(p.x) > 0.13 or p.y > YC: continue
        hit = car_t2.ray_cast(p + YB * 0.0001, YB, 0.015)
        if hit[0] is None or YB.dot(hit[1]) > 0: continue
        h2 = car_t2.ray_cast(hit[0] + YB * 0.0002, YB, 0.015)
        tgt = (h2[0] if h2[0] is not None else hit[0] + YB * fA("car_thick", 0.003)) + YB * 0.0015
        XB[i] = np.array(tgt); nfix += 1
    set_coords(bl, XB)
    return nfix, XB, MB


nfix, XB, MB = fix_blouse()
# smooth the moved zone (V edges) and fix again, so the blouse is not crumpled at the band edge
bmb = bmesh.new(); bmb.from_mesh(bl.data); bmb.verts.ensure_lookup_table()
sv = [v for v in bmb.verts if all(f.material_index == 0 for f in v.link_faces) and v.co.z > 0.85 and abs(v.co.x) < 0.10
      and v.co.y < -0.05 and not v.is_boundary]
for _ in range(int(fA("bl_v_smooth", 4))):
    bmesh.ops.smooth_vert(bmb, verts=sv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bmb.to_mesh(bl.data); bmb.free(); bl.data.update()
nfix2, XB, MB = fix_blouse()
NUM["blouse_fixed_vs_solid"] = [nfix, nfix2]

# ============================================================================ numbers
for k, o in (("Trousers", tr), ("Blouse", bl), ("Cardigan", car)):
    NUM.setdefault("tris", {})[k] = C.tri_count(o)
    NUM.setdefault("slots", {})[k] = [m.name for m in o.data.materials]
    NUM.setdefault("vgroups", {})[k] = len(o.vertex_groups)
NUM["tris_total"] = sum(NUM["tris"].values())
# collar gap: stand inner-surface distance to the neck (FitBody)
XB = coords(bl); MB = vmats(bl)
cg = []
for i in np.nonzero(MB[:, 1])[0]:
    h, r, th = npolar(XB[i])
    loc, n, fi, d = fit_t.find_nearest(Vector(XB[i]), 0.05)
    if loc is not None: cg.append(d)
cg = np.array(cg)
NUM["collar_gap_cm"] = {"min": round(float(cg.min()) * 100, 2), "p10": round(float(np.percentile(cg, 10)) * 100, 2)}


# ease numbers
def girth2d(P):
    if len(P) < 3: return 0.0
    H = np.array(hull2(P)); return float(np.sum(np.linalg.norm(np.diff(np.r_[H, H[:1]], axis=0), axis=1)))


Pb = coords(body); XC = coords(car)
for nmz, z in (("bust", None), ):
    pass
bz_ = 1.06
gbody = girth2d(Pb[(np.abs(Pb[:, 2] - bz_) < 0.004) & (np.abs(Pb[:, 0]) < 0.17)][:, :2])
gcar = girth2d(XC[(np.abs(XC[:, 2] - bz_) < 0.004) & (np.abs(XC[:, 0]) < 0.19)][:, :2])
NUM["bust_girth_cm"] = {"body": round(gbody * 100, 1), "cardigan": round(gcar * 100, 1), "ease": round((gcar - gbody) * 100, 1)}


def arm_girth(X, s, frac):
    S0, E0 = bh("upperarm_" + s), bh("lowerarm_" + s)
    if frac > 1:
        S0, E0 = bh("lowerarm_" + s), bh("hand_" + s); frac -= 1
    ab = E0 - S0; c = S0 + ab * frac; u = ab.normalized()
    d = (X - np.array(c)) @ np.array(u)
    sel = X[np.abs(d) < 0.004]
    sel = sel[np.linalg.norm(sel - np.array(c), axis=1) < fA("girth_rmax", 0.075)]   # arm only, no torso verts
    if len(sel) < 3: return 0.0
    e1 = u.orthogonal().normalized(); e2 = u.cross(e1)
    P = np.c_[(sel - np.array(c)) @ np.array(e1), (sel - np.array(c)) @ np.array(e2)]
    return girth2d(P)


NUM["arm_girth_cm"] = {}
for nm, fr in (("upper", 0.5), ("fore", 1.5), ("wrist", 1.93)):
    gb = arm_girth(Pb, "l", fr); gc = arm_girth(XC, "l", fr)
    NUM["arm_girth_cm"][nm] = {"body": round(gb * 100, 1), "cardigan": round(gc * 100, 1), "ease": round((gc - gb) * 100, 1)}
NUM["time_s"] = round(time.time() - t0, 1)
C.log("NUM", json.dumps(NUM))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUTD, "v12_final%s.blend" % ("_" + A_["tag"] if "tag" in A_ else "")))

# ============================================================================ renders
if A_.get("render", "1") != "0":
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    sc = C.setup_render("EEVEE", 1200, 1.0)
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= fA("light_k", 0.3)
    body.hide_render = False; body.hide_viewport = False
    mats = {"Body": C.flat_mat("R_body", "#9a9590", 0.7), "FitBody": C.flat_mat("R_body", "#9a9590", 0.7)}
    colmap = {"M_blouse": "#ece2cf", "M_collar": "#ece2cf", "M_btn_b": "#f4efe6", "M_cardigan": "#b07a7e",
              "M_rib": "#b07a7e", "M_btn_c": "#7a5a60", "M_trousers": "#3a3a3d", "M_waistband": "#3a3a3d"}
    for m in bpy.data.materials:
        if m.name in colmap:
            C.flat_mat(m.name, colmap[m.name], 0.85 if "btn" not in m.name else 0.4)
    body.data.materials.clear(); body.data.materials.append(mats["Body"])
    fit.data.materials.clear(); fit.data.materials.append(mats["Body"])
    for o in (body, fit):
        for p in o.data.polygons: p.material_index = 0
    fit.hide_render = False
    # FitBody only above the body top (neck) to avoid double skin elsewhere
    bmf = bmesh.new(); bmf.from_mesh(fit.data)
    bmesh.ops.delete(bmf, geom=[v for v in bmf.verts if v.co.z < 1.19], context='VERTS')
    bmf.to_mesh(fit.data); bmf.free()

    def shot(name, az, el, center, ortho):
        cam = sc.camera
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)),
                    math.sin(math.radians(el))))
        cam.location = Vector(center) + d * 5.0
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = ortho; cam.data.clip_end = 20
        sc.render.resolution_x = sc.render.resolution_y = 1200
        sc.render.filepath = os.path.join(REND, name + ".png")
        bpy.ops.render.render(write_still=True)
        return sc.render.filepath

    SH = [("bust_front", 0, 0, (0, 0, 1.08), 0.42), ("bust_tq_right", -35, 0, (0, 0, 1.08), 0.45),
          ("side_right", -90, 0, (0, 0, 1.05), 0.55), ("back_nape", 180, 15, (0, 0, 1.15), 0.40),
          ("collar_close", 0, 5, (0, -0.02, 1.20), 0.35), ("above_front30", 0, 30, (0, 0, 1.17), 0.40),
          ("waist_up", 0, 0, (0, 0, 1.0), 0.70), ("full_front", 0, 0, (0, 0, 0.66), 1.40),
          ("collar_tq_left", 40, 10, (0, -0.01, 1.19), 0.32)]
    if A_.get("quick"):
        SH = [s for s in SH if s[0] in A_["quick"].split(",")]
    out = []
    for s in SH:
        out.append((shot(*s), s[0]))
    # pose tests
    if not A_.get("quick"):
        def pose_a():
            C.reset_pose(arm)
            for s_ in "lr":
                S_ = C.bone_head(arm, "upperarm_" + s_, True); E_ = C.bone_head(arm, "lowerarm_" + s_, True)
                d_ = (E_ - S_).normalized(); d_ = Matrix.Rotation(math.radians(-15), 3, 'X') @ d_
                C.aim(arm, "upperarm_" + s_, "lowerarm_" + s_, d_)
            for n_ in ("neck_01", "neck_02", "head"):
                C.twist(arm, n_, {"neck_01": "neck_02", "neck_02": "head", "head": "head"}[n_] if n_ != "head" else "neck_02", 0)
            pb = arm.pose.bones["head"]; pb.rotation_mode = 'QUATERNION'
            h_ = pb.head.copy(); R_ = Matrix.Rotation(math.radians(20), 4, Vector((0, 0, 1)))
            pb.matrix = Matrix.Translation(h_) @ R_ @ Matrix.Translation(-h_) @ pb.matrix
            pb = arm.pose.bones["neck_01"]
            h_ = pb.head.copy(); R_ = Matrix.Rotation(math.radians(8), 4, Vector((0, 0, 1)))
            pb.matrix = Matrix.Translation(h_) @ R_ @ Matrix.Translation(-h_) @ pb.matrix
            bpy.context.view_layer.update()

        def pose_b():
            C.set_pose(arm, "armsdown")
            for s_ in "r":
                E_ = C.bone_head(arm, "lowerarm_" + s_, True); W_ = C.bone_head(arm, "hand_" + s_, True)
                d_ = (W_ - E_).normalized(); d_ = Matrix.Rotation(math.radians(-30), 3, 'X') @ d_
                C.aim(arm, "lowerarm_" + s_, "hand_" + s_, d_)
            bpy.context.view_layer.update()
        for pn, pf_ in (("poseA_armsfwd_head20", pose_a), ("poseB_armsdown_fore30", pose_b)):
            pf_()
            for s in (("bust_front", 0, 0, (0, 0, 1.08), 0.45), ("collar_tq", -30, 10, (0, 0, 1.17), 0.36),
                      ("back_nape", 180, 15, (0, 0, 1.15), 0.42)):
                out.append((shot(pn + "_" + s[0], *s[1:]), pn + " " + s[0]))
        C.reset_pose(arm)
    NUM["renders"] = [o[0] for o in out]
    pass
json.dump(NUM, open(os.path.join(OUTD, "numbers%s.json" % ("_" + A_["tag"] if "tag" in A_ else "")), "w"), indent=1)

# ============================================================================ export
if A_.get("export", "0") == "1":
    bpy.ops.wm.open_mainfile(filepath=os.path.join(OUTD, "v12_final%s.blend" % ("_" + A_["tag"] if "tag" in A_ else "")))
    arm = bpy.data.objects["root"]
    for k in ("Trousers", "Blouse", "Cardigan"):
        C.export_fbx(arm, [bpy.data.objects[k]], os.path.join(EXPD, "MariaElder_%s_v12.fbx" % k))
    NUM["fbx_root_scales"] = {k: C.fbx_node_scales(os.path.join(EXPD, "MariaElder_%s_v12.fbx" % k)) for k in ("Trousers", "Blouse", "Cardigan")}
    json.dump(NUM, open(os.path.join(OUTD, "numbers%s.json" % ("_" + A_["tag"] if "tag" in A_ else "")), "w"), indent=1)
C.log("DONE")
