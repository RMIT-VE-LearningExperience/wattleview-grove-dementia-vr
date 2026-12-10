"""Round 4a: new blouse built as clean geometry (no shell patch).
Front panel = regular quad grid over the cardigan opening (+ ~3.7 cm hidden margin), made from a smooth
offset height field of body / trousers / neck; collar = stand + fold + fall sheet from a curve around the
neck base, two points at the front; solidify (hem 2.4 mm turn, panel 0.6 mm, collar 1.4 mm).
Weights from the body (barycentric), export Maria_Blouse_skinned_4b.fbx, save _work/Maria_skinned_4a.blend.
Run: blender -b -P make_blouse_4a.py
"""
import bpy, bmesh, os, sys, math, time
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))
GDIR = os.path.join(CHAR, "garments", "Maria")
EXP = os.path.join(CHAR, "export", "garments")
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))
sc = bpy.context.scene


def log(*a):
    print("[4b]", *a, flush=True)


arm = bpy.data.objects["root"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car = bpy.data.objects["Maria_Cardigan"]
tro = bpy.data.objects["Maria_Trousers"]
bpy.data.objects.remove(bpy.data.objects["Maria_Blouse"], do_unlink=True)
for m in list(bpy.data.materials):
    if m.name in ("M_Maria_Blouse", "M_Blouse_Button"):
        m.name = m.name + "_3f"
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()


def wtree(o):
    m = o.matrix_world
    return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


tb, tt, tc = wtree(body), wtree(tro), wtree(car)
N0 = arm.data.bones["neck_01"].head_local.copy()
HD = arm.data.bones["head"].head_local.copy()
AX = (HD - N0).normalized()
XD = Vector((1, 0, 0))
FD = XD.cross(AX).normalized()            # front radial direction (-y, slightly down)
if FD.y > 0:
    FD = -FD
RN = 0.054                                # neck stand-in radius
TBASE = -(N0.z - (1.216 - 0.03)) / AX.z   # stand-in base


def dvec(phi):
    return XD * math.sin(phi) + FD * math.cos(phi)


def P(phi, t, r):
    return N0 + AX * t + dvec(phi) * r


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


HEM = 0.755
TH_MAX = 0.0024
TH_FAC = 0.25


def th_w(z):                       # solidify weight: 1 at the hem turn, 0 above
    return 1.0 - sstep(HEM + 0.012, HEM + 0.020, z)


def thick(z):
    return TH_MAX * (TH_FAC + (1 - TH_FAC) * th_w(z))


# ---- collar curve functions (phi in radians, 0 = centre front, pi = centre back) ----
D2R = math.pi / 180


def r_s(phi):
    return 0.057 + 0.003 * (1 + math.cos(phi)) / 2


def t_b(phi):
    return -0.030 + 0.045 * (1 - math.cos(phi)) / 2


def t_top(phi):
    return 0.0 + 0.072 * sstep(0.0, 70 * D2R, abs(phi))


def bump(a):
    return sstep(BA0 * D2R, BA1 * D2R, a) * (1 - sstep(BB0 * D2R, BB1 * D2R, a))


BA0, BA1, BB0, BB1 = [float(x) for x in os.environ.get("B4_BUMP", "38,62,112,138").split(",")]
SH_T, SH_R = float(os.environ.get("B4_DT", "0.008")), float(os.environ.get("B4_DR", "0.008"))


def t_e(phi):
    a = abs(phi)
    return SH_T * bump(a) + 0.038 + 0.006 * sstep(100 * D2R, 160 * D2R, a) - 0.060 * (1 - sstep(24 * D2R, 52 * D2R, a))


def r_e(phi):
    return 0.079 + 0.006 * (1 - sstep(40 * D2R, 100 * D2R, abs(phi))) - SH_R * bump(abs(phi))


PHI_PT = 30 * D2R

# ---- 1. height field --------------------------------------------------------------------------------
XS = np.arange(-0.11, 0.110001, 0.0025)
ZS = np.arange(0.72, 1.2560001, 0.004)
NZ, NX = len(ZS), len(XS)
S = np.full((NZ, NX), np.nan)
HID = np.zeros((NZ, NX), bool)
YCI = np.full((NZ, NX), np.nan)
DN = Vector((0, 1, 0))
for i, z in enumerate(ZS):
    for j, x in enumerate(XS):
        o = Vector((x, -1.0, z))
        cand = []
        hb = tb.ray_cast(o, DN, 2.0)
        if hb[0] is not None and hb[0].y < -0.012:
            cand.append(hb[0].y)
        ht = tt.ray_cast(o, DN, 2.0)
        if ht[0] is not None and ht[0].y < 0.0:
            cand.append(ht[0].y)
        if abs(x) < RN:
            w = math.sqrt(RN * RN - x * x)
            t = (z - N0.z - FD.z * w) / AX.z
            if t >= TBASE:
                cand.append(N0.y + AX.y * t + FD.y * w)
        s = min(cand) if cand else None
        if s is not None:
            S[i, j] = s
        hc = tc.ray_cast(o, DN, 2.0)
        if hc[0] is not None and hc[0].y < 0.0 and (s is None or hc[0].y < s + 0.003):
            HID[i, j] = True
            hi = tc.ray_cast(Vector((x, hc[0].y + 0.03, z)), Vector((0, -1, 0)), 0.04)
            YCI[i, j] = hi[0].y if hi[0] is not None else hc[0].y
# fill holes (above the body neck hole, outside the neck)
mask = np.isnan(S)
Sf = np.where(mask, np.nanmean(S), S)
for _ in range(600):
    P_ = np.pad(Sf, 1, mode='edge')
    avg = (P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]) / 4
    Sf = np.where(mask, avg, Sf)
S = Sf
C = np.array([0.0055 + thick(z) for z in ZS])[:, None]
H0 = -(S - C)                                   # outward height of the cloth floor
# rolling-ball envelope: smallest surface over the floor with a minimum bend radius (no lip, no crease)
ABALL = 1.0 / (2 * 0.035)
DZ, DXS = ZS[1] - ZS[0], XS[1] - XS[0]
Hp = np.pad(H0, 14, mode='edge')
H0e = H0.copy()
for di in range(-12, 13):
    for dj in range(-14, 15):
        sh = Hp[14 + di:14 + di + NZ, 14 + dj:14 + dj + NX]
        H0e = np.maximum(H0e, sh - ABALL * ((di * DZ) ** 2 + (dj * DXS) ** 2))
H0 = H0e
H = H0.copy()
# row bridge: upper concave hull in x
for i in range(NZ):
    pts = list(zip(XS, H[i]))
    hull = []
    for p in pts:
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) >= 0:
                hull.pop()
            else:
                break
        hull.append(p)
    hx = [p[0] for p in hull]; hy = [p[1] for p in hull]
    H[i] = np.maximum(H[i], np.interp(XS, hx, hy))
# vertical slope limit (cloth hangs from the bust, rides over the trouser top)
K = 0.40 * 0.004
for _ in range(2):
    for i in range(NZ - 2, -1, -1):
        H[i] = np.maximum(H[i], H[i + 1] - K)
    for i in range(1, NZ):
        H[i] = np.maximum(H[i], H[i - 1] - K)
HCAP = np.where(HID, -(YCI + 0.003), np.inf)
for _ in range(60):
    P_ = np.pad(H, 1, mode='edge')
    H = (P_[1:-1, 1:-1] * 2 + P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]) / 6
    H = np.maximum(H, H0)
    H = np.minimum(H, HCAP)
YF = -H
for xx in (0.0, 0.03):
    jj = int(round((xx - XS[0]) / DXS))
    log("x%.2f " % xx + " ".join("z%.3f:S%.3f/F%.3f/%s" % (ZS[i], S[i, jj], YF[i, jj], "H" if HID[i, jj] else "-")
                                  for i in range(NZ) if 0.94 <= ZS[i] <= 1.08 and i % 2 == 0))
# cardigan edge per row (first hidden cell from the centre, each side)
EDGE = np.zeros(NZ)
jc = NX // 2
for i in range(NZ):
    e = []
    for sg in (-1, 1):
        j = jc
        while 0 < j < NX - 1 and not HID[i, j]:
            j += sg
        e.append(abs(XS[j]))
    EDGE[i] = max(e)
log("edge half-width z0.76 %.4f z0.9 %.4f z1.1 %.4f z1.2 %.4f" % tuple(np.interp(z, ZS, EDGE) for z in (0.76, 0.9, 1.1, 1.2)))


def field(x, z):
    fi = (z - ZS[0]) / (ZS[1] - ZS[0]); fj = (x - XS[0]) / (XS[1] - XS[0])
    i0 = int(min(max(math.floor(fi), 0), NZ - 2)); j0 = int(min(max(math.floor(fj), 0), NX - 2))
    a = min(max(fi - i0, 0), 1); b = min(max(fj - j0, 0), 1)
    return ((1 - a) * ((1 - b) * YF[i0, j0] + b * YF[i0, j0 + 1]) + a * ((1 - b) * YF[i0 + 1, j0] + b * YF[i0 + 1, j0 + 1]))


# ---- 2. panel mesh ------------------------------------------------------------------------------------
XR = 0.05
PHI_R = math.asin(XR / r_s(0.6))


def ring_bottom(x):
    ph = math.asin(max(-0.999, min(0.999, x / 0.0595)))
    for _ in range(4):
        ph = math.asin(max(-0.999, min(0.999, x / r_s(ph))))
    return P(ph, t_b(ph), r_s(ph))


def z_top(x):
    ax_ = abs(x)
    if ax_ <= XR:
        return ring_bottom(x).z
    return ring_bottom(math.copysign(XR, x)).z - 0.5 * (ax_ - XR)


EDGE_S = np.convolve(np.pad(EDGE, 6, mode='edge'), np.ones(13) / 13, mode='valid')


def W(z):
    return min(0.104, float(np.interp(z, ZS, EDGE_S)) + 0.037)


NU = 56
ZTC = z_top(0.0)
NV = int(round((ZTC - HEM) / 0.004))
grid = []
uvm = []
for v in range(NV + 1):
    fv = v / NV
    zc = HEM + fv * (ZTC - HEM)
    row = []
    for u in range(NU + 1):
        fu = -1 + 2 * u / NU
        x = fu * W(zc)
        z = HEM + fv * (z_top(x) - HEM)
        row.append(Vector((x, field(x, z), z)))
    grid.append(row)
# blend the top rows onto the collar stand bottom
NB_ = 6
for u in range(NU + 1):
    x = grid[NV][u].x
    xc = max(-XR, min(XR, x))
    rb = ring_bottom(xc)
    d = rb - Vector((xc, field(xc, rb.z), rb.z))
    taper = max(0.0, 1 - (abs(x) - XR) / 0.02) if abs(x) > XR else 1.0
    for k in range(NB_ + 1):
        w = (1 - k / NB_) ** 2 * taper
        grid[NV - k][u] = grid[NV - k][u] + Vector((0, d.y * w, 0))
    if abs(x) <= XR:
        grid[NV][u] = rb.copy()
# per-vertex visibility pass: hidden verts behind the cardigan, visible verts over body / trousers
push_h = push_v = 0
for v in ([] if True else range(NV + 1)):     # per-vertex pass off: it made creases and a hole (4a v1)
    for u in range(NU + 1):
        p = grid[v][u]
        o = Vector((p.x, -1.0, p.z))
        hc = tc.ray_cast(o, DN, 2.0)
        cand = []
        hb = tb.ray_cast(o, DN, 2.0)
        if hb[0] is not None and hb[0].y < -0.012:
            cand.append(hb[0].y)
        ht = tt.ray_cast(o, DN, 2.0)
        if ht[0] is not None and ht[0].y < 0:
            cand.append(ht[0].y)
        s = min(cand) if cand else None
        covered = hc[0] is not None and hc[0].y < 0 and (s is None or hc[0].y < s + 0.003)
        if covered:
            if p.y < hc[0].y + 0.002:
                hi = tc.ray_cast(Vector((p.x, hc[0].y + 0.03, p.z)), Vector((0, -1, 0)), 0.04)
                yi = hi[0].y if hi[0] is not None else hc[0].y
                p.y = yi + 0.0025; push_h += 1
        elif s is not None and p.y > s - (0.005 + thick(p.z)):
            p.y = s - (0.005 + thick(p.z)); push_v += 1
log("panel %dx%d, pushed behind cardigan %d, pushed over body %d" % (NU + 1, NV + 1, push_h, push_v))
# placket: 0.8 mm raise |x| < 13.5 mm
for v in range(NV + 1):
    for u in range(NU + 1):
        p = grid[v][u]
        if p.z < ZTC - 0.012:
            p.y -= 0.0008 * (1 - sstep(0.0125, 0.0145, abs(p.x)))

bm = bmesh.new()
band = bm.faces.layers.float.new("band")
crow = bm.verts.layers.float.new("crow")
uvl = bm.loops.layers.uv.new("UVMap")
knl = bm.loops.layers.uv.new("KnitUV")
# panel UV (metres): arc length along rows from the centre column, along the centre column for v
cu = NU // 2
colv = [0.0]
for v in range(1, NV + 1):
    colv.append(colv[-1] + (grid[v][cu] - grid[v - 1][cu]).length)
PU = []
for v in range(NV + 1):
    r_ = [0.0] * (NU + 1)
    for u in range(cu + 1, NU + 1):
        r_[u] = r_[u - 1] + (grid[v][u] - grid[v][u - 1]).length
    for u in range(cu - 1, -1, -1):
        r_[u] = r_[u + 1] - (grid[v][u] - grid[v][u + 1]).length
    PU.append([(r_[u], colv[v] + (grid[v][u].z - grid[v][cu].z)) for u in range(NU + 1)])
pv = [[bm.verts.new(grid[v][u]) for u in range(NU + 1)] for v in range(NV + 1)]
pfaces = []
for v in range(NV):
    for u in range(NU):
        f = bm.faces.new((pv[v][u], pv[v][u + 1], pv[v + 1][u + 1], pv[v + 1][u]))
        f[band] = 2.0 if grid[v][u].z < HEM + 0.016 else 0.0
        pfaces.append((f, [(v, u), (v, u + 1), (v + 1, u + 1), (v + 1, u)]))
PANEL_V = set(x for r in pv for x in r)
# ---- 3. collar sheet ------------------------------------------------------------------------------------
pmw = bmesh.new()
for r in pv:
    pass
ptree = BVHTree.FromPolygons([p for r in grid for p in r],
                             [(v * (NU + 1) + u, v * (NU + 1) + u + 1, (v + 1) * (NU + 1) + u + 1, (v + 1) * (NU + 1) + u)
                              for v in range(NV) for u in range(NU)])
NST, NFO, NFA, NJ = 10, 6, 16, 56
FALL0 = NST + NFO            # first fall row index (k), rows 0..NST-1 stand, NST..FALL0-1 fold, then fall


def prof(phi, k):
    """(t, r) for row k at angle phi (before the push)"""
    rs, tb_, tt_ = r_s(phi), t_b(phi), t_top(phi)
    if k < NST:
        f = k / (NST - 1) if NST > 1 else 0
        return tb_ + (tt_ - tb_) * f, rs
    if k < FALL0:
        a = math.pi * (k - NST + 1) / (NFO + 1)
        return tt_ + 0.002 * math.sin(a), rs + 0.002 - 0.002 * math.cos(a)
    s = (k - FALL0 + 1) / NFA
    return tt_ - (tt_ - t_e(phi)) * s, rs + 0.004 + (r_e(phi) - rs - 0.004) * s ** 1.6


NK = FALL0 + NFA
halves = []
for sg in (1, -1):
    PH = np.zeros((NK, NJ + 1)); TT = np.zeros((NK, NJ + 1)); RR = np.zeros((NK, NJ + 1))
    for k in range(NK):
        if k < FALL0:
            ps = 0.0
        else:
            ps = PHI_PT * ((k - FALL0 + 1) / NFA)
        for j in range(NJ + 1):
            ph = sg * (ps + (math.pi - ps) * j / NJ)
            t, r = prof(ph, k)
            PH[k, j], TT[k, j], RR[k, j] = ph, t, r
    # push the fall out of the cardigan / panel (radial ray from outside, toward the neck axis)
    RMIN = RR.copy()
    for k in range(FALL0, NK):
        for j in range(NJ + 1):
            ph, t, r = PH[k, j], TT[k, j], RR[k, j]
            o = P(ph, t, r + 0.06); d = -dvec(ph)
            best = None
            for tr in (tc, ptree):
                h = tr.ray_cast(o, d, 0.06 + r - r_s(ph) - 0.004)
                if h[0] is not None and (best is None or h[3] < best):
                    best = h[3]
            if best is not None:
                RMIN[k, j] = max(r, r + 0.06 - best + 0.0035)
    # smooth push: dilate the push amount, then blur, so the fall rises as one smooth surface
    PU_ = RMIN - RR
    for _ in range(3):
        Q = np.pad(PU_, 1, mode='edge')
        PU_ = np.maximum.reduce([Q[1:-1, 1:-1], Q[:-2, 1:-1], Q[2:, 1:-1], Q[1:-1, :-2], Q[1:-1, 2:]])
    for _ in range(12):
        Q = np.pad(PU_, 1, mode='edge')
        PU_ = (Q[1:-1, 1:-1] * 2 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 6
    PU_[:FALL0] = 0.0
    RR = RR + np.maximum(PU_, 0.0)
    for _ in range(20):
        Q = np.pad(RR, 1, mode='edge')
        sm = (Q[1:-1, 1:-1] * 2 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 6
        RR[FALL0 + 1:] = np.maximum(sm[FALL0 + 1:], RMIN[FALL0 + 1:])
    RCAP = np.array([[r_e(PH[k, j]) + 0.014 for j in range(NJ + 1)] for k in range(NK)])
    RR = np.minimum(RR, RCAP)
    halves.append((sg, PH, TT, RR))
    log("collar half %+d: fall r range %.4f-%.4f, pushed cells %d" % (sg, RR[FALL0:].min(), RR[FALL0:].max(), int((RMIN > RR - 1e-9).sum())))
# ---- 4b: fall rows follow the cardigan / panel surface with a clearance along the sheet normal ----------
CLR = float(os.environ.get("B4_CLR", "-1"))
AXN = np.array(AX[:]); N0N = np.array(N0[:])
POSD = {}
for sg, PH, TT, RR in halves:
    A = np.array([[list(P(PH[k, j], TT[k, j], RR[k, j])) for j in range(NJ + 1)] for k in range(NK)])
    tot_push = 0
    for it in (range(6) if CLR > 0 else []):
        dj = np.gradient(A, axis=1); dk = np.gradient(A, axis=0)
        Nn = np.cross(dj, dk)
        Nn /= np.maximum(np.linalg.norm(Nn, axis=2, keepdims=True), 1e-9)
        rel = A - N0N
        rad = rel - (rel @ AXN)[..., None] * AXN
        sgn = np.sign(np.sum(Nn * rad, axis=2))
        sgn[sgn == 0] = 1
        Nn *= sgn[..., None]
        D = np.zeros((NK, NJ + 1))
        for k in range(FALL0 + 1, NK):
            for j in range(NJ + 1):
                p = Vector(A[k, j]); n = Vector(Nn[k, j])
                o = p + n * 0.03
                best = None
                for tr in (tc, ptree):
                    h = tr.ray_cast(o, -n, 0.03 + 0.015)
                    if h[0] is not None and h[3] > 0.012 and (best is None or h[3] < best):
                        best = h[3]
                if best is not None and best < 0.03 + CLR:
                    D[k, j] = min(0.03 + CLR - best, 0.004 if it else 0.018)
        tot_push = int((D > 1e-5).sum())
        if tot_push == 0:
            break
        Dm = D.copy()
        for _ in range(2):
            Q = np.pad(Dm, 1, mode='edge')
            Dm = np.maximum.reduce([Q[1:-1, 1:-1], Q[:-2, 1:-1], Q[2:, 1:-1], Q[1:-1, :-2], Q[1:-1, 2:]])
        for _ in range(6):
            Q = np.pad(Dm, 1, mode='edge')
            Dm = (Q[1:-1, 1:-1] * 2 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 6
        Dm = np.maximum(Dm, D)
        # ramp in from the fold so the fall root does not kink
        ramp = np.clip((np.arange(NK) - FALL0) / 3.0, 0, 1)[:, None]
        Dm *= ramp
        A = A + Nn * Dm[..., None]
        log("4b half %+d iter %d: pushed %d verts, max %.1f mm" % (sg, it, tot_push, D.max() * 1000))
    # light smooth of the fall rows (keeps the edge line clean), never back into the clearance
    for _ in (range(4) if CLR > 0 else []):
        Q = np.pad(A, ((1, 1), (1, 1), (0, 0)), mode='edge')
        sm = (Q[1:-1, 1:-1] * 4 + Q[:-2, 1:-1] + Q[2:, 1:-1] + Q[1:-1, :-2] + Q[1:-1, 2:]) / 8
        A[FALL0 + 2:, 1:NJ] = sm[FALL0 + 2:, 1:NJ]
    POSD[sg] = A
cverts = []
COL_V = set()
CUV = []
for sg, PH, TT, RR in halves:
    A = POSD[sg]
    g = [[bm.verts.new(Vector(A[k, j])) for j in range(NJ + 1)] for k in range(NK)]
    for k in range(NK):
        for j in range(NJ + 1):
            g[k][j][crow] = k / (NK - 1)
            COL_V.add(g[k][j])
    pos = [[Vector(A[k, j]) for j in range(NJ + 1)] for k in range(NK)]
    # UV (metres): along j at each row from the back centre (j = NJ), along k on the back column
    cvj = [[0.0] * (NJ + 1)]
    for k in range(1, NK):
        cvj.append([cvj[-1][j] + (pos[k][j] - pos[k - 1][j]).length for j in range(NJ + 1)])
    uvk = []
    for k in range(NK):
        rr = [0.0] * (NJ + 1)
        for j in range(NJ - 1, -1, -1):
            rr[j] = rr[j + 1] + (pos[k][j] - pos[k][j + 1]).length
        uvk.append([(rr[j] * sg, -cvj[k][j]) for j in range(NJ + 1)])
    for k in range(NK - 1):
        for j in range(NJ):
            q = [(k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j)]
            if sg < 0:
                q = q[::-1]
            f = bm.faces.new([g[a][b] for a, b in q])
            f[band] = 1.0
            CUV.append((f, [uvk[a][b] for a, b in q], sg))
# UV packing (one island per piece), UVMap = metres / S, KnitUV = metres
pu_all = [c for r in PU for c in r]
pminu, pmaxu = min(c[0] for c in pu_all), max(c[0] for c in pu_all)
pminv, pmaxv = min(c[1] for c in pu_all), max(c[1] for c in pu_all)
cb = {}
for f, uvs, sg in CUV:
    lo = cb.setdefault(sg, [1e9, -1e9, 1e9, -1e9])
    for a, b in uvs:
        lo[0] = min(lo[0], a); lo[1] = max(lo[1], a); lo[2] = min(lo[2], b); lo[3] = max(lo[3], b)
GAP = 0.02
pw_, ph_ = pmaxu - pminu, pmaxv - pminv
cw = max(cb[1][1] - cb[1][0], cb[-1][1] - cb[-1][0])
chh = [cb[1][3] - cb[1][2], cb[-1][3] - cb[-1][2]]
SQ = max(GAP + pw_ + GAP + cw + GAP, GAP + max(ph_, chh[0] + GAP + chh[1]) + GAP)
log("UV square %.3f m (panel %.3f x %.3f, collar half %.3f x %.3f)" % (SQ, pw_, ph_, cw, chh[0]))
for f, idx in pfaces:
    for loop, (v, u) in zip(f.loops, idx):
        a, b = PU[v][u]
        loop[knl].uv = (a, b)
        loop[uvl].uv = ((a - pminu + GAP) / SQ, (b - pminv + GAP) / SQ)
for f, uvs, sg in CUV:
    lo = cb[sg]
    oy = GAP if sg > 0 else GAP + chh[0] + GAP
    for loop, (a, b) in zip(f.loops, uvs):
        loop[knl].uv = (a + 1.0, b + 1.0)
        loop[uvl].uv = ((GAP + pw_ + GAP + a - lo[0]) / SQ, (oy + b - lo[2]) / SQ)
# weld the two collar halves at the centre front (stand + fold) and the centre back
cv_list = [v for v in bm.verts if v in COL_V]
bmesh.ops.remove_doubles(bm, verts=cv_list, dist=1e-6)
bm.normal_update()
me = bpy.data.meshes.new("Maria_Blouse")
bm.to_mesh(me); bm.free()
blo = bpy.data.objects.new("Maria_Blouse", me); sc.collection.objects.link(blo)
log("raw mesh verts %d faces %d" % (len(me.vertices), len(me.polygons)))
# thickness weights: panel = hem weight, collar = 0.583 (1.4 mm)
vgt = blo.vertex_groups.new(name="thick")
bandf = [a.value for a in me.attributes["band"].data]
colverts = set()
for p_ in me.polygons:
    if bandf[p_.index] == 1.0:
        colverts.update(p_.vertices)
for v in me.vertices:
    if v.index in colverts:
        w = (0.0014 / TH_MAX - TH_FAC) / (1 - TH_FAC)
    else:
        w = th_w(v.co.z)
    vgt.add([v.index], max(0.0, min(1.0, w)), 'REPLACE')
# panel solidify inward (normals point out of the body); collar centred: split the offsets by a 2-pass trick
# -> offset -1 for all, collar verts first moved out by half their thickness along the vertex normal
cn = {v.index: v.normal.copy() for v in me.vertices if v.index in colverts}
for i, n in cn.items():
    me.vertices[i].co += n * 0.0007
md = blo.modifiers.new("solid", 'SOLIDIFY')
md.thickness = TH_MAX; md.offset = -1.0; md.use_rim = True; md.use_even_offset = True
md.vertex_group = "thick"; md.thickness_vertex_group = TH_FAC; md.use_quality_normals = True
G.select_only(blo)
bpy.ops.object.modifier_apply(modifier="solid")
blo.vertex_groups.remove(blo.vertex_groups["thick"])
log("solidified verts %d faces %d" % (len(blo.data.vertices), len(blo.data.polygons)))
G.shade_smooth(blo)
blo.data.uv_layers.active = blo.data.uv_layers["UVMap"]
blo.data.uv_layers["UVMap"].active_render = True

# ---- 4. material + bake --------------------------------------------------------------------------------
CREAM, PINK = "#ecdfca", "#e6c9c3"
ZPL = ZTC - 0.012


def build(nb):
    u, v = nb.uv("KnitUV")
    x, y, z = nb.position()
    b = nb.attr("band")
    cr = nb.attr("crow")
    isc = nb.sub(1.0, nb.smooth(0.5, 0.6, nb.abs(nb.sub(b, 1.0))))
    ish = nb.sub(1.0, nb.smooth(0.5, 0.6, nb.abs(nb.sub(b, 2.0))))
    slub = nb.noise(u, v, 180.0, 2.0)
    sc_ = 46.0
    cmb = nb.n.new("ShaderNodeCombineXYZ")
    nb._in(cmb.inputs[0], nb.mul(u, sc_)); nb._in(cmb.inputs[1], nb.mul(v, sc_))
    vor = nb.n.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = '2D'
    nb.l.new(cmb.outputs[0], vor.inputs["Vector"])
    vor.inputs["Scale"].default_value = 1.0
    vor.inputs["Randomness"].default_value = 0.85
    sp = nb.n.new("ShaderNodeSeparateXYZ")
    nb.l.new(vor.outputs["Position"], sp.inputs[0])
    sco = nb.n.new("ShaderNodeSeparateColor")
    nb.l.new(vor.outputs["Color"], sco.inputs[0])
    ox = nb.div(nb.sub(nb.mul(u, sc_), sp.outputs[0]), sc_)
    oy = nb.div(nb.sub(nb.mul(v, sc_), sp.outputs[1]), sc_)
    r = nb.sqrt(nb.add(nb.mul(ox, ox), nb.mul(oy, oy)))
    th = nb.add(nb.atan2(oy, ox), nb.mul(sco.outputs[0], 6.283))
    size = nb.add(0.0028, nb.mul(sco.outputs[1], 0.0016))
    petal = nb.mul(size, nb.add(0.45, nb.mul(nb.abs(nb.cos(nb.mul(th, 2.5))), 0.55)))
    flower = nb.sub(1.0, nb.smooth(0.0, 0.00045, nb.sub(r, petal)))
    centre = nb.sub(1.0, nb.smooth(0.0006, 0.0009, r))
    keepf = nb.smooth(0.18, 0.22, sco.outputs[2])
    flower = nb.mul(flower, keepf)
    lx = nb.sub(ox, nb.mul(size, 1.6))
    leaf = nb.sub(1.0, nb.smooth(0.0, 0.0004, nb.sub(nb.sqrt(nb.add(nb.mul(nb.mul(lx, lx), 3.0), nb.mul(oy, oy))), 0.0016)))
    leaf = nb.mul(leaf, keepf)
    col = nb.rgb_mix(nb.mul(flower, 0.9), G.srgb(CREAM), G.srgb(PINK))
    col = nb.rgb_mix(nb.mul(centre, nb.mul(keepf, 0.5)), col, G.srgb("#d8b5ab"))
    col = nb.rgb_mix(nb.mul(leaf, 0.35), col, G.srgb("#d9d6bd"))
    st_c = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.02, nb.abs(nb.sub(cr, 0.93)))), isc)
    inpl = nb.mul(nb.sub(1.0, nb.smooth(ZPL - 0.002, ZPL + 0.002, z)), nb.sub(1.0, isc))
    st_p = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.0007, nb.abs(nb.sub(nb.abs(x), 0.0105)))), inpl)
    edge_p = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.0006, nb.abs(nb.sub(x, 0.0135)))), inpl)
    st_h = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.0007, nb.abs(nb.sub(z, HEM + 0.010)))), nb.sub(1.0, isc))
    stitch = nb.mx(nb.mx(st_c, st_p), st_h)
    dash = nb.smooth(0.3, 0.5, nb.abs(nb.sin(nb.div(nb.add(u, v), 0.0007))))
    stitch = nb.mul(stitch, dash)
    col = nb.rgb_scale(col, nb.mul(nb.sub(1.0, nb.mul(stitch, 0.10)), nb.sub(1.0, nb.mul(edge_p, 0.18))))
    col = nb.rgb_scale(col, nb.add(0.97, nb.mul(slub, 0.06)))
    h = nb.mul(slub, 0.3)
    h = nb.sub(h, nb.mul(stitch, 0.6))
    h = nb.sub(h, nb.mul(edge_p, 1.0))
    rough = nb.add(0.72, nb.mul(slub, 0.1))
    return dict(color=col, rough=rough, height=h, height_scale=0.0004, sheen=0.15)


proc = G.proc_material("M_Blouse_proc", build)
blo.data.materials.clear(); blo.data.materials.append(proc)
G.OUT_DIR = EXP
final = G.bake_maps(blo, proc, "Maria_Blouse4b", sheen=0.15)
blo.data.materials.clear(); blo.data.materials.append(final)
final.name = "M_Maria_Blouse"

# ---- 5. buttons -------------------------------------------------------------------------------------------
bvh = G.bvh_of(blo)
pts, nrms = [], []
zt = 1.150
while zt > HEM + 0.035:
    h = bvh.ray_cast(Vector((0.0, -1.0, zt)), DN, 2.0)
    if h[0] is not None:
        pts.append(h[0]); nrms.append(-h[1] if h[1].y > 0 else h[1])
    zt -= 0.072
phc = 0.0
tm = (t_b(phc) + t_top(phc)) / 2 - 0.004
pts.append(P(phc, tm, r_s(phc) + 0.0007)); nrms.append(FD.copy())
bmat = bpy.data.materials.new("M_Blouse_Button"); bmat.use_nodes = True
bs = bmat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = G.srgb("#efe8dc")
bs.inputs["Roughness"].default_value = 0.25
bs.inputs["Coat Weight"].default_value = 0.4
bt = G.make_buttons(pts, nrms, 0.0050, 0.0016, "Buttons", bmat)
blo.data.materials.append(bmat)
for p_ in bt.data.polygons:
    p_.material_index = 1
blo = G.join([blo, bt], "Maria_Blouse")
blo.data.name = "Maria_Blouse"
log("buttons %d, material slots %s" % (len(pts), [m.name for m in blo.data.materials if m]))

# ---- 6. weights -------------------------------------------------------------------------------------------
bme = body.data; bme.calc_loop_triangles(); bwm = body.matrix_world
bverts = [bwm @ v.co for v in bme.vertices]
btris = [tuple(t.vertices) for t in bme.loop_triangles]
btree = BVHTree.FromPolygons(bverts, btris)
bw_list = [{ge.group: ge.weight for ge in v.groups if ge.weight > 0} for v in bme.vertices]
gname = {vg.index: vg.name for vg in body.vertex_groups}
blo.vertex_groups.clear()
for n_ in [vg.name for vg in body.vertex_groups]:
    blo.vertex_groups.new(name=n_)
bandv = [a.value for a in blo.data.attributes["band"].data] if "band" in blo.data.attributes else []
collar_v = set()
for p_ in blo.data.polygons:
    if bandv and abs(bandv[p_.index] - 1.0) < 0.01:
        collar_v.update(p_.vertices)
NG = len(body.vertex_groups)
WM = np.zeros((len(blo.data.vertices), NG))
for v in blo.data.vertices:
    q = v.co.copy()
    if v.index in collar_v:            # collar: weights from the neck base ring at the same angle
        t_ = (q - N0).dot(AX); rv = q - (N0 + AX * t_); rv = rv.normalized() if rv.length > 1e-6 else FD
        q = N0 + AX * TBASE + rv * 0.064
    elif q.z < 1.12:                    # panel: body point straight behind (smooth mapping)
        hb = btree.ray_cast(Vector((q.x, q.y - 0.001, q.z)), Vector((0, 1, 0)), 0.3)
        if hb[0] is not None:
            q = hb[0]
    loc, nrm, ti, dist = btree.find_nearest(q)
    a, b, c = btris[ti]
    A_, B_, C_ = bverts[a], bverts[b], bverts[c]
    v0, v1, v2 = B_ - A_, C_ - A_, loc - A_
    d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
    d20, d21 = v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01 or 1e-12
    wb = (d11 * d20 - d01 * d21) / den; wc = (d00 * d21 - d01 * d20) / den; wa = 1 - wb - wc
    acc = {}
    for vi, f in ((a, wa), (b, wb), (c, wc)):
        f = min(max(f, 0.0), 1.0)
        for gi, w in bw_list[vi].items():
            acc[gi] = acc.get(gi, 0.0) + w * f
    for gi, w in acc.items():
        WM[v.index, gi] = w
# Laplacian weight smoothing over the mesh edges (no seams in the posed cloth)
ED = np.array([tuple(e.vertices) for e in blo.data.edges])
for _ in range(40):
    acc_ = np.zeros_like(WM); cnt = np.zeros(len(WM))
    np.add.at(acc_, ED[:, 0], WM[ED[:, 1]]); np.add.at(acc_, ED[:, 1], WM[ED[:, 0]])
    np.add.at(cnt, ED[:, 0], 1); np.add.at(cnt, ED[:, 1], 1)
    nb_ = acc_ / np.maximum(cnt, 1)[:, None]
    WM = np.where(cnt[:, None] > 0, 0.5 * WM + 0.5 * nb_, WM)
for gi in range(NG):
    col = WM[:, gi]
    idx = np.nonzero(col > 1e-4)[0]
    for vi in idx:
        blo.vertex_groups[gname[gi]].add([int(vi)], float(col[vi]), 'REPLACE')
G.select_only(blo)
bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
used = {ge.group for v in blo.data.vertices for ge in v.groups if ge.weight > 0}
for nm in [vg.name for vg in blo.vertex_groups if vg.index not in used]:
    blo.vertex_groups.remove(blo.vertex_groups[nm])
UNW = sum(1 for v in blo.data.vertices if not v.groups)
log("blouse groups %d, unweighted verts %d" % (len(blo.vertex_groups), UNW))
blo.parent = arm; blo.matrix_parent_inverse = arm.matrix_world.inverted()
am = blo.modifiers.new("Armature", 'ARMATURE'); am.object = arm

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); blo.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, "Maria_Blouse_skinned_4b.fbx"), use_selection=True,
                         object_types={'ARMATURE', 'MESH'},
                         apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                         add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                         mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                         primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
log("exported Maria_Blouse_skinned_4b.fbx verts %d tris %d" % (len(blo.data.vertices), sum(len(p.vertices) - 2 for p in blo.data.polygons)))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_4b.blend"))
log("DONE %.0fs" % (time.time() - T0))
