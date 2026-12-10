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
OUTD = os.path.join(CHAR, "garments", "v14")
TAG = ("_" + A_["tag"]) if "tag" in A_ else ""
REND = os.path.join(OUTD, "renders" + TAG)
EXPD = os.path.join(OUTD, "export")
os.makedirs(REND, exist_ok=True); os.makedirs(EXPD, exist_ok=True)
SRC = A_.get("src", os.path.join(CHAR, "garments", "v11", "v11_final_r16.blend"))
FACE = A_.get("face", os.path.join(CHAR, "export", "MariaElder_R3N_face.fbx"))
fA = lambda k, d: float(A_.get(k, d))
NUM = {"src": SRC}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]; fit = bpy.data.objects["FitBody"]
bl = bpy.data.objects["Blouse"]; car = bpy.data.objects["Cardigan"]; tr = bpy.data.objects["Trousers"]
C.reset_pose(arm)
for o in list(bpy.data.objects):
    if o.name.startswith("FoundationProxy"):
        bpy.data.objects.remove(o)


FACE_NPZ = os.path.join(CHAR, "garments", "v13", "face_neck.npz")   # v14: read the v13 dump (unchanged)
FACE_D = None


def face_from_dump():
    """no Face FBX: neck zone of the UE R3N face from the vertex dump (build_face.py -> face_neck.npz)."""
    global FACE_D
    Z = np.load(FACE_NPZ)
    me = bpy.data.meshes.new("FaceRef"); me.from_pydata(Z["V"].tolist(), [], Z["T"].tolist()); me.update()
    face = bpy.data.objects.new("FaceRef", me); bpy.context.scene.collection.objects.link(face)
    FACE_D = Z["D"]
    NUM["face"] = {"src": "vertex dump R3N_Face_X.f64 (v3_scratch/data/n4/d), neck zone h<0.06, Delaunay",
                   "verts": len(me.vertices), "tris": len(me.polygons)}
    return face


def import_face():
    """Face FBX (UE export, cm) -> static mesh 'FaceRef' in metres, rest pose, aligned on the body neck bones.
    The face armature is used only to align; then it is removed (FaceRef keeps no modifier, no weights)."""
    if A_.get("noface"):
        return None
    if not os.path.exists(FACE):
        return face_from_dump() if os.path.exists(FACE_NPZ) else None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=FACE, use_anim=False)
    new = [o for o in bpy.data.objects if o not in before]
    farm = next((o for o in new if o.type == 'ARMATURE'), None)
    meshes = [o for o in new if o.type == 'MESH']
    if not meshes:
        return None
    fm = max(meshes, key=lambda o: len(o.data.vertices))
    dg = bpy.context.evaluated_depsgraph_get()
    for m in fm.modifiers:
        m.show_viewport = False
    bpy.context.view_layer.update()
    W = fm.matrix_world.copy()
    me = fm.data.copy()
    face = bpy.data.objects.new("FaceRef", me); bpy.context.scene.collection.objects.link(face)
    if me.shape_keys: face.shape_key_clear()
    for _ in range(len(fm.vertex_groups)): face.vertex_groups.new()
    face.vertex_groups.clear()   # drops the FBX deform weights (no group names on the copy)
    me.transform(W)
    shift = Vector((0, 0, 0)); info = {"src": FACE, "verts": len(me.vertices), "objs": [o.name for o in new]}
    if farm is not None:
        for bn in ("head", "neck_02", "neck_01"):
            if bn in farm.data.bones:
                fh = farm.matrix_world @ farm.data.bones[bn].head_local
                bh_ = arm.matrix_world @ arm.data.bones[bn].head_local
                info["bone_" + bn] = [round(c, 4) for c in fh] + [round(c, 4) for c in bh_]
                if bn == "neck_01":
                    shift = bh_ - fh
    if shift.length > 0.0005:
        me.transform(Matrix.Translation(shift))
    info["shift_cm"] = [round(c * 100, 2) for c in shift]
    for o in new:
        bpy.data.objects.remove(o)
    me.update()
    NUM["face"] = info
    C.log("face", info)
    return face


face = import_face()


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


def clamp_face(X, clr, mask=None, maxd=0.02):
    """push garment points out of the UE face (neck zone) to clr along the face normal; only where the nearest
    face point lies along the normal (not past the face boundary)."""
    if face_t is None: return 0
    n = 0
    for i in (np.nonzero(mask)[0] if mask is not None else range(len(X))):
        loc, nr, fi, d = face_t.find_nearest(Vector(X[i]), maxd)
        if loc is None: continue
        v = Vector(X[i]) - loc
        if v.length > 1e-4 and abs(v.normalized().dot(nr)) < 0.7: continue
        if v.dot(nr) < clr:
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


def rfit(th, h):
    p = O + AX * h
    loc, n, i, d = fit_t.ray_cast(p, ndir(th), 0.3)
    return (loc - p).length if loc is not None else 0.06


# ---- neck reference: FitBody (Blender stand-in) and, if present, the UE Face mesh (its skirt is the grey band)
face_t = None; SK_TOP = {}; FACE_BOT = {}; head = None; HEAD_SEL = None
if face is not None and FACE_D is None:
    # full head copy (untrimmed): occluder for the skirt rays and the render object (the trimmed FaceRef is the build reference)
    head = bpy.data.objects.new("FaceHead", face.data.copy()); bpy.context.scene.collection.objects.link(head)
    # FBX face: keep the neck zone only (h < 0.06), skirt distance from the bottom boundary (h < 0.03)
    bmF = bmesh.new(); bmF.from_mesh(face.data); bmF.verts.ensure_lookup_table()
    hv = lambda co: (Vector(co) - O).dot(AX)
    bmesh.ops.delete(bmF, geom=[v for v in bmF.verts if hv(v.co) >= 0.06], context='VERTS')
    bmF.to_mesh(face.data); bmF.free(); face.data.update()
    # seam = the face verts paired with the body neck verts (pairs_R3N.json, dump ids); the FBX matches the dump to 1e-7 m
    DD = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d")
    UFd = np.fromfile(os.path.join(DD, "R3N_Face_X.f64")).reshape(-1, 3) * np.array([1, -1, 1]) * 0.01
    bv = [Vector(UFd[g]) for g in json.load(open(os.path.join(DD, "pairs_R3N.json")))["face"]]
    kdF = KDTree(len(bv))
    for j, co in enumerate(bv): kdF.insert(co, j)
    kdF.balance()
    FACE_D = np.array([kdF.find(v.co)[2] for v in face.data.vertices])
    HEAD_SEL = np.array([kdF.find(v.co)[2] for v in head.data.vertices]) < fA("skirt_h", 0.015)
    NUM["face"]["neck_verts"] = len(face.data.vertices); NUM["face"]["seam_verts"] = len(bv)
if face is not None:
    face_t = bvh_of(face)
    FV = np.array([v.co[:] for v in face.data.vertices])
    q = FV - np.array(O); hF = q @ np.array(AX); rr = q - np.outer(hF, np.array(AX))
    thF = np.degrees(np.arctan2(rr @ np.array(EX), rr @ np.array(EF))) % 360
    SKIRT_SEL = FACE_D < fA("skirt_h", 0.015)
    for a in range(0, 360, 10):
        sel = np.minimum(np.abs(thF - a), 360 - np.abs(thF - a)) < 6
        FACE_BOT[a] = float(hF[sel & SKIRT_SEL].min()) if (sel & SKIRT_SEL).any() else float(hF[sel].min())
        SK_TOP[a] = float(hF[sel & SKIRT_SEL].max()) if (sel & SKIRT_SEL).any() else FACE_BOT[a] + 0.015
    NUM["face_bottom_h_cm"] = {a: round(v * 100, 2) for a, v in FACE_BOT.items()}
    NUM["skirt_top_h_cm"] = {a: round(v * 100, 2) for a, v in SK_TOP.items()}


def sk_top(th):
    """top of the skirt band (h); no face: estimate = v12 attach line + 1.5 cm."""
    if not SK_TOP:
        return None
    a = np.array(sorted(SK_TOP)); v = np.array([SK_TOP[k] for k in a])
    return float(np.interp(th % 360, np.r_[a, 360], np.r_[v, v[0]]))


def face_bot(th):
    a = np.array(sorted(FACE_BOT)); v = np.array([FACE_BOT[k] for k in a])
    return float(np.interp(th % 360, np.r_[a, 360], np.r_[v, v[0]]))


SKIRT_H = fA("skirt_h", 0.015)


def sstep_(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


def infl(th, h):
    """fallback (no Face FBX): assumed extra radius of the UE neck base over the FitBody stub."""
    if face_t is not None: return 0.0
    return fA("infl", 0.006) * float(np.clip((0.02 - h) / 0.03, 0.3, 1.0))


def rneck(th, h):
    p = O + AX * h
    r = rfit(th, h) + infl(th, h)
    if face_t is not None:
        d = ndir(th)
        hit = face_t.ray_cast(p, d, 0.3)
        if hit[0] is not None and abs(hit[1].dot(d)) > fA("rneck_nd", 0.5) and hit[3] < r + 0.04:
            r = max(r, hit[3])
    return r


# ============================================================================ 2. cardigan neckline pull-in
GAP = fA("collar_gap", 0.004)   # v14: 0.008 -> 0.004 (fold near the neck)
def ha_bump(at):
    """v14 t4: raise the stand attach on the shoulder tops (az ~112), where the trapezius climbs to the neck"""
    x = min(max(1 - abs(at - fA("ha_sh_c", 112.0)) / fA("ha_sh_w", 30.0), 0.0), 1.0)
    return fA("ha_sh", 0.0) * x * x * (3 - 2 * x)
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
def stand_top_est(th):
    """the collar stand top (h) as section 3 builds it (same HA profile and stand height rule)."""
    at = abs(((th + 180) % 360) - 180)
    ha = float(np.interp(at, [0, 45, 90, 135, 180], [-0.006, -0.004, -0.006, -0.016, -0.022])) + ha_bump(at)
    hs = 0.020 + fA("stand_add", 0.004) * (at / 180)
    skt = sk_top(th)
    if skt is not None:
        hs = min(max(hs, skt + fA("stand_over", 0.009) - ha), fA("stand_max", 0.025))
    return ha + hs


# v13: target = raised neckline (back + sides) at the real neck radius (+ CAR_OFF); in and out
RAISE = fA("car_raise", 0.004)
DV = []
for (i, th, s) in nb:
    h, r, _ = npolar(XC[i])
    w_r = sstep_((abs(th) - 45) / 50.0)
    ht = h + RAISE * w_r
    # v13 t6: at the shoulder tops the edge must stay car_cap under the collar stand top (else it rises into the roll)
    ht = min(ht, stand_top_est(th) - fA("car_cap", 0.008)) if abs(th) > 60 else ht
    rt = rneck(th, ht) + CAR_OFF
    # v14 t3: on the shoulder tops the skin flares out (trapezius, normal ~ up): march the edge outward until the
    # skin under it is CAR_OFF below the target height, else the face clamp pushes the edge up into the roll
    if face_t is not None and fA("car_march", 0) > 0 and abs(th) > 60:
        for _ in range(int(fA("car_march_max", 0.024) / 0.002)):
            hit = face_t.ray_cast(O + AX * (ht + 0.06) + ndir(th) * rt, -AX, 0.2)
            if hit[0] is None or (hit[0] - O).dot(AX) + CAR_OFF <= ht: break
            rt += 0.002
    if face_t is None:
        rt = min(rt, r)          # no face: pull in only (as v12)
    DV.append(np.array(O + AX * ht + ndir(th) * rt) - XC[i])
DV = np.array(DV)
for _ in range(6):
    DV = np.r_[DV[:1], (DV[:-2] + 2 * DV[1:-1] + DV[2:]) / 4, DV[-1:]]
w_th = np.array([np.clip((abs(t[1]) - 32) / 18, 0, 1) for t in nb])
DV *= w_th[:, None]
NUM["neck_move_cm"] = [round(float(np.linalg.norm(DV, axis=1).min()) * 100, 2), round(float(np.linalg.norm(DV, axis=1).max()) * 100, 2)]
kd = KDTree(len(nb))
for j, t in enumerate(nb): kd.insert(Vector(XC[t[0]]), j)
kd.balance()
FALL = fA("car_fall", 0.06)
moved = np.zeros(len(XC), bool)
X0 = XC.copy()
for i in range(len(XC)):
    hits = kd.find_range(Vector(X0[i]), FALL)
    if not hits: continue
    ws = 0; ss = np.zeros(3)
    for co, j, d in hits:
        w = (1 - d / FALL) ** 2; ws += w; ss += w * DV[j]
    co, j, d = kd.find(Vector(X0[i]))
    s = (ss / ws) * sstep_(1 - d / FALL)
    if np.linalg.norm(s) <= 1e-5: continue
    XC[i] += s; moved[i] = True
n1 = clamp_out(XC, fit_t, 0.005, moved)
n2 = clamp_face(XC, CAR_OFF - 0.003, moved)
set_coords(car, XC)
C.log("neck raise/pull", NUM["neck_move_cm"], "clamped", n1, n2)
# v13: the face clamp leaves creases on the upper back / shoulder tops -> smooth the zone and clamp again (3 rounds)
if face_t is not None and fA("car_zone_smooth", 4) > 0:
    MCz = vmats(car)
    bmc = bmesh.new(); bmc.from_mesh(car.data); bmc.verts.ensure_lookup_table()
    zv = []
    for v in bmc.verts:
        if v.is_boundary or not v.link_faces or not all(f.material_index == 0 for f in v.link_faces): continue
        h, r, th = npolar(v.co)
        if -0.16 < h < 0.04 and r < 0.19 and abs(th) > 40: zv.append(v)
    zi_ = np.array([v.index for v in zv])
    for rnd in range(3):
        for _ in range(int(fA("car_zone_smooth", 4))):
            bmesh.ops.smooth_vert(bmc, verts=zv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        XZ = np.array([v.co[:] for v in bmc.verts])
        mz = np.zeros(len(XZ), bool); mz[zi_] = True
        clamp_out(XZ, fit_t, 0.005, mz)
        clamp_face(XZ, CAR_OFF - 0.003, mz)
        for i in zi_: bmc.verts[i].co = Vector(XZ[i])
    bmc.to_mesh(car.data); bmc.free(); car.data.update()
    NUM["car_zone_smoothed"] = len(zv)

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
# v13 repair 5: hem zone = rib top seam + knit between the rib and the waist zone (notches at her right front)
hzv = [v for v in bmc.verts if v.link_faces and not v.is_boundary and all(f.material_index in (0, 1) for f in v.link_faces)
       and v.co.z < fA("waist_z0", 0.84) and fA("hem_xmin", 0.03) < abs(v.co.x) < 0.24 and v.co.y < 0.25]
for _ in range(int(fA("hem_smooth", 8))):   # xy only: z smoothing shrinks the rib height (step at the front band)
    bmesh.ops.smooth_vert(bmc, verts=hzv, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=False)
NUM["hem_zone_smoothed"] = len(hzv)
bmc.to_mesh(car.data); bmc.free(); car.data.update()
# cardigan clearance vs the body before the collar is built (the collar then lies on the final knit surface)
XC = coords(car); MC = vmats(car)
clamp_out(XC, fit_t, 0.0045, ~(MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]))
NUM["car_clamped_face_1"] = clamp_face(XC, fA("car_face_clr", 0.005), ~(MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]))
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
NUM["blouse_clamped_face"] = clamp_face(XB, fA("bl_face_clr", 0.0015), MB[:, 0] & ~MB[:, 1])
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
LP = fA("leaf_pt", 0.057); LW = fA("leaf_w", 40.0)


def leaf_ramp(at):
    """v14: 1 at the front column, 0 past LW deg; power 1.5 = slope at the front -> a soft point, not a round lobe"""
    return max(0.0, 1 - (at - TH0) / LW) ** fA("leaf_pow", 1.5)
HA = [(0, -0.006), (45, -0.004), (90, -0.006), (135, -0.016), (180, -0.022)]


def h_attach(at):
    return float(np.interp(at, [a for a, _ in HA], [h for _, h in HA])) + ha_bump(at)


def sstep(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)


cols = list(np.arange(TH0, 360 - TH0 + 1e-6, 2.0))
# v13 t8: top of the cardigan neck edge per column; on the shoulder tops the knit rides up on the face skirt,
# so the stand must be taller there or the edge rises into the roll (crumple / knit seen inside the stand)
_XC = coords(car); _hp = [npolar(x) for x in _XC]
CTOP = np.full(len(cols), -1.0)
for (h_, r_, t_) in _hp:
    if r_ < fA("ctop_r", 0.095) and -0.04 < h_ < 0.05:
        ci_ = int(round(((t_ % 360) - TH0) / 2.0))
        for cj in (ci_ - 1, ci_, ci_ + 1):
            if 0 <= cj < len(cols): CTOP[cj] = max(CTOP[cj], h_)
for _ in range(4):
    CTOP = np.r_[CTOP[:1], np.maximum(CTOP[1:-1], (CTOP[:-2] + 2 * CTOP[1:-1] + CTOP[2:]) / 4), CTOP[-1:]]
NUM["card_edge_top_cm"] = {int(cols[ci]): round(float(CTOP[ci]) * 100, 2) for ci in range(0, len(cols), 5)}


def ctop_hs(th, ha, hs):
    if fA("stand_over_car", 0.004) <= 0: return hs
    ci_ = int(round((th - TH0) / 2.0)); ci_ = min(max(ci_, 0), len(cols) - 1)
    if CTOP[ci_] < -0.5: return hs
    return min(max(hs, CTOP[ci_] + fA("stand_over_car", 0.004) - ha), fA("stand_max_car", 0.025))


STAND_H = []
NS, NR, NF = 5, 5, 12
rows = NS + NR + NF + 1
G = np.zeros((len(cols), rows, 3))
gaps = []


def stand_hs(th):
    at = th if th <= 180 else 360 - th
    ha = h_attach(at); hs = 0.020 + fA("stand_add", 0.004) * (at / 180)
    skt = sk_top(th)
    if skt is not None:
        hs = min(max(hs, skt + fA("stand_over", 0.009) - ha), fA("stand_max", 0.025))
    else:
        hs = min(max(hs, 0.015 + 0.009), fA("stand_max", 0.025)) if at > 100 else hs
    return ha, ctop_hs(th, ha, hs)


# v13: the neck radius under the stand, per column and row, as a smooth upper envelope over the columns
# (the face sheet on the shoulder tops makes rneck jump between neighbour columns -> torn stand)
RNK = np.array([[rneck(th, stand_hs(th)[0] + stand_hs(th)[1] * k / NS) for k in range(NS + 1)] for th in cols])
DIL = int(fA("stand_dil", 2))
RNE = np.array([RNK[max(0, ci - DIL):ci + DIL + 1].max(0) for ci in range(len(cols))])
for _ in range(int(fA("stand_rsmooth", 6))):
    RNE = np.r_[RNE[:1], (RNE[:-2] + 2 * RNE[1:-1] + RNE[2:]) / 4, RNE[-1:]]
RNE = np.maximum(RNE, RNK - fA("stand_tol", 0.002))
for _ in range(2):
    RNE = np.r_[RNE[:1], (RNE[:-2] + 2 * RNE[1:-1] + RNE[2:]) / 4, RNE[-1:]]
# v13 t13: seal base = the true neck radius per column (light smoothing, never under RNK); the dilated envelope RNE
# stands far off the neck at the sides, where the face sheet runs onto the shoulder tops
RNS = RNK.copy()
for _ in range(int(fA("seal_smooth", 2))):
    RNS = np.r_[RNS[:1], (RNS[:-2] + 2 * RNS[1:-1] + RNS[2:]) / 4, RNS[-1:]]
RNS = np.maximum(RNS, RNK)
for ci, th in enumerate(cols):
    at = th if th <= 180 else 360 - th
    sg = 1 if th <= 180 else -1
    ha = h_attach(at); hs = 0.020 + fA("stand_add", 0.004) * (at / 180)
    skt = sk_top(th)
    if skt is not None:
        hs = min(max(hs, skt + fA("stand_over", 0.009) - ha), fA("stand_max", 0.025))
    else:   # no face: skirt top estimate 1.5 cm over the v12 attach line
        hs = min(max(hs, 0.015 + 0.009), fA("stand_max", 0.025)) if at > 100 else hs
    hs = ctop_hs(th, ha, hs)
    STAND_H.append((th, ha, hs))
    pts = []
    for k in range(NS + 1):
        h = ha + hs * k / NS
        # v13 t12: seal. Seen from high cameras the skirt showed down the stand gap (az 110-250). The stand base hugs
        # the neck (seal_g) up to just over the skirt top, then opens to GAP at the stand top (a slight flare).
        # t13: the seal base is the true neck radius (RNS), not the dilated envelope; defaults = round t13k
        g_ = GAP; rb = RNE[ci, k]
        if skt is not None and fA("seal_g", 0.001) > 0:
            s_ = sstep((h - (skt + fA("seal_off", 0.012))) / fA("seal_len", 0.006))
            g_ = fA("seal_g", 0.001) + (GAP - fA("seal_g", 0.001)) * s_
            if fA("seal_rns", 1) > 0:
                rb = RNS[ci, k] + (RNE[ci, k] - RNS[ci, k]) * s_
        pts.append((h, rb + g_, th))
    gaps.append(GAP)
    ht, rt = pts[-1][0], pts[-1][1]
    R = fA("col_roll", 0.0025)
    for k in range(1, NR + 1):
        ph = math.pi - math.pi * k / NR
        pts.append((ht + R * math.sin(ph) * 1.1, rt + R + R * math.cos(ph), th))
    lr = leaf_ramp(at)
    leaf = fA("leaf_back", 0.038) + (LP - fA("leaf_back", 0.038)) * lr
    leaf += fA("leaf_side", 0.0) * sstep(1 - abs(at - 90) / fA("leaf_side_w", 60.0))   # v14 t2: shoulder slope
    alpha = math.radians(fA("alpha0", 12) + fA("alpha1", 12) * (1 - at / 180) + fA("alpha2", 4) * lr)
    dl = math.radians(fA("leaf_dl", 9.0)) * max(0.0, 1 - (at - TH0) / 28.0)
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
CLR_C, CLR_B = fA("col_clr_c", 0.005), fA("col_clr_b", 0.003)   # t14a: 0.0035 -> 0.005 (rib poked through the leaf at turnL20)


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
    trees = ((car_t, CLR_C), (bl_t, CLR_B)) + (((face_t, 0.003),) if face_t is not None else ())
    for dh, dt in ((0, 0), (0.004, 0), (-0.004, 0), (0, 1.5), (0, -1.5)):
        p = O + AX * (h + dh); d = ndir(th + dt)
        for tree, clr in trees:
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


# v13: the cardigan back-neck edge rises into the roll at az ~110-120 / 240-250; the per-vertex floor push then
# folds the roll rows onto one point (a crumple). Push the whole roll out as one piece, with an offset that is a
# smooth envelope over the columns, and lean the top of the stand with it so there is no shelf.
RAW = np.zeros(len(cols))
for ci in range(len(cols)):
    for k in range(NS + 1, NS + NR + 1):
        h, r, th = npolar(G[ci, k]); RAW[ci] = max(RAW[ci], floor_r(h, th) - r)
DBG = {}
for ci in range(len(cols)):
    if int(cols[ci]) not in (92, 100, 108, 116, 124, 244, 252): continue
    for k in range(NS + 1, NS + NR + 1):
        h, r, th = npolar(G[ci, k])
        for nm, tree in (("car", car_t), ("bl", bl_t), ("face", face_t)):
            if tree is None: continue
            for dh, dt in ((0, 0), (0.004, 0), (-0.004, 0), (0, 1.5), (0, -1.5)):
                hit = tree.ray_cast(O + AX * (h + dh), ndir(th + dt), 0.25)
                if hit[0] is not None and hit[3] > r - 0.006:
                    DBG.setdefault("%d" % cols[ci], []).append((k, nm, dh * 100, dt, round(h * 100, 2), round(r * 100, 2), round(hit[3] * 100, 2)))
NUM["roll_dbg"] = DBG
RD = int(fA("roll_dil", 4))
RO = np.array([RAW[max(0, ci - RD):ci + RD + 1].max() for ci in range(len(cols))])
for _ in range(int(fA("roll_smooth", 8))):
    RO = np.r_[RO[:1], (RO[:-2] + 2 * RO[1:-1] + RO[2:]) / 4, RO[-1:]]
RO = np.maximum(RO, RAW)
for _ in range(2):
    RO = np.r_[RO[:1], (RO[:-2] + 2 * RO[1:-1] + RO[2:]) / 4, RO[-1:]]
RO = np.minimum(RO, fA("roll_omax", 0.012)) * (fA("roll_push", 1) > 0)
for ci in range(len(cols)):
    for k in range(NS - 1, rows):
        w = 1.0 if k > NS else fA("roll_lean", 0.0) * (k - (NS - 2)) / 3.0
        h, r, t = npolar(G[ci, k]); G[ci, k] = np.array(O + AX * h + ndir(t) * (r + RO[ci] * w))
NUM["roll_offset_cm"] = {int(cols[ci]): round(float(RO[ci]) * 100, 2) for ci in range(len(cols)) if RO[ci] > 0.0005 and int(cols[ci]) % 4 == 0}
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
        for k in range(int(fA("lift_r0", FALL0 + 1)), rows):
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
    # v13: smooth upper envelope along the columns (a lift that changes fast between columns crumples the roll)
    LD = int(fA("lift_dil", 4))
    if LD > 0:
        dz = np.array([dz[max(0, ci - LD):ci + LD + 1].max(0) for ci in range(len(cols))])
        for _ in range(int(fA("lift_csmooth", 8))):
            dz = np.r_[dz[:1], (dz[:-2] + 2 * dz[1:-1] + dz[2:]) / 4, dz[-1:]]
    G[:, :, 2] += dz
    NUM.setdefault("collar_lift_max_cm", []).append(round(float(dz.max()) * 100, 2))
# v14 t5: the leaf is stiffer than the knit: smooth the fall across the columns in the neck polar frame and keep
# only outward moves against the floor (the leaf bridges the knit ripples, so the shoulder-top lumps go)
NENV = int(fA("col_env", 0)); r_env = int(fA("col_env_r0", FALL0))
for it in range(NENV):
    PH = np.zeros((len(cols), rows, 3))
    for ci in range(len(cols)):
        for k in range(r_env, rows):
            PH[ci, k] = npolar(Vector(G[ci, k]))
    S_ = PH.copy()
    S_[1:-1, r_env:, :2] = (PH[:-2, r_env:, :2] + 2 * PH[1:-1, r_env:, :2] + PH[2:, r_env:, :2]) / 4
    for ci in range(1, len(cols) - 1):
        for k in range(r_env, rows):
            h, r, t = S_[ci, k]
            if min(t % 360, 360 - t % 360) < fA("col_env_front", 25): continue
            r = max(r, floor_r(h, t))
            G[ci, k] = np.array(O + AX * h + ndir(t) * r)
NUM["col_env"] = NENV
NUM["prof_dbg"] = {int(cols[ci]): [[round(x * 100, 2) for x in npolar(G[ci, k])[:2]] for k in range(3, 14)]
                   for ci in range(len(cols)) if int(cols[ci]) in (116, 120, 124, 128, 132, 136, 140, 180)}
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
md = col.modifiers.new("S", 'SOLIDIFY'); md.thickness = fA("col_thick", 0.002); md.offset = -1.0; md.use_rim = True; md.use_even_offset = False
C.select_only(col); bpy.ops.object.modifier_apply(modifier="S")
pass  # bevel removed (spikes)
for p in col.data.polygons: p.use_smooth = True
NUM["collar_stand_cm"] = {int(round(t)): round(hs_ * 100, 2) for t, ha_, hs_ in STAND_H if int(round(t)) % 10 == 0 or int(round(t)) in (9, 351)}
NUM["collar_thick_mm"] = fA("col_thick", 0.002) * 1000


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
    # v14: open top button = a V. The blouse fronts and the placket top follow the line z = zV(|x|): the V point at
    # x 0 (pl_vdepth under the flat top), up to the flat top at |x| = pl_vx. The blouse body over the line is cut.
    VX, VD = fA("pl_vx", 0.016), fA("pl_vdepth", 0.024)
    zV = lambda ax: zt + 0.004 - VD * max(0.0, 1 - ax / VX)
    NUM["placket_v"] = {"z_point": round(zV(0), 4), "z_flat": round(zt, 4), "vx_cm": VX * 100}
    xs = np.array([-0.0125, -0.0115, -0.009, -0.0045, 0.0, 0.0045, 0.009, 0.0115, 0.0125])
    lift = np.array([0.0002, 0.0012, 0.0015, 0.0015, 0.0015, 0.0015, 0.0015, 0.0012, 0.0002])
    NRW = int(round((zt - zb) / 0.004)) + 1
    for r_ in range(NRW):
        for x, lf in zip(xs, lift):
            ztc = min(zt, zV(abs(x)))
            zz = ztc + (zb - ztc) * r_ / (NRW - 1)
            loc = bl_t.ray_cast(Vector((x, -0.5, zz)), Vector((0, 1, 0)), 1.0)[0]
            if loc is None: loc = Vector((x, -0.1, zz))
            pv.append((loc.x, loc.y - lf, loc.z))
    zs_p = np.linspace(zt, zb, NRW)
    nx = len(xs)
    # cut the blouse body over the V line (front only), then put the new edge verts on the line
    bmv = bmesh.new(); bmv.from_mesh(bl.data); bmv.verts.ensure_lookup_table()
    inV = lambda co: co.y < -0.02 and abs(co.x) < VX and zV(abs(co.x)) < co.z < zt + 0.03
    dlf = [f for f in bmv.faces if f.material_index == 0 and inV(f.calc_center_median())]
    bmesh.ops.delete(bmv, geom=dlf, context='FACES')
    bmesh.ops.delete(bmv, geom=[v for v in bmv.verts if not v.link_faces], context='VERTS')
    nsn = 0
    for v in bmv.verts:
        if not v.is_boundary or v.co.y > -0.02 or abs(v.co.x) > VX + 0.004: continue
        z0 = zV(abs(v.co.x))
        if abs(v.co.z - z0) < 0.006 and v.co.z < zt + 0.006:
            # move along x to the line (keeps the row height); centre verts go down to the point
            ax = VX * (1 - (zt + 0.004 - v.co.z) / VD) if v.co.z > zV(0) else 0.0
            ax = min(max(ax, 0.0), VX)
            if abs(abs(v.co.x) - ax) < 0.006:
                v.co.x = math.copysign(ax, v.co.x if v.co.x != 0 else 1.0); nsn += 1
    bmv.to_mesh(bl.data); bmv.free(); bl.data.update()
    NUM["placket_v"].update({"blouse_faces_cut": len(dlf), "edge_verts_snapped": nsn})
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
    zz = zV(0) - fA("btn_below_v", 0.012)   # v14: first button under the V point (top button open)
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
NUM["car_clamped_face_2"] = clamp_face(XC, fA("car_face_clr", 0.005), ~(MC[:, 2] & ~MC[:, 0] & ~MC[:, 1]))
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
# ============================================================================ v14 pass 2: hem, placket, cuffs
# One layer at the hem and at the cuffs: the knit under a rib band is cut 1.2 cm above the band foot... (knit ends
# hidden inside the band), the knit near the band top is held inside the band, the band foot rolls in. The placket
# strip runs on over the hem band to the lower edge. The cuffs are made snug on the wrist (gap cuff_gap to the skin).
def p2_pass():
    from mathutils.kdtree import KDTree as _KD
    bm2 = bmesh.new(); bm2.from_mesh(car.data); bm2.verts.ensure_lookup_table(); bm2.faces.ensure_lookup_table()
    dfl = bm2.verts.layers.deform.active; uvl_ = bm2.loops.layers.uv["UVMap"]

    def isl_of(mat):
        seen = set(); out = []
        for f in bm2.faces:
            if f.material_index != mat or f.index in seen: continue
            st = [f]; comp = []; seen.add(f.index)
            while st:
                x = st.pop(); comp.append(x)
                for e in x.edges:
                    for y in e.link_faces:
                        if y.material_index == mat and y.index not in seen: seen.add(y.index); st.append(y)
            out.append(comp)
        return out
    ribs = isl_of(1); info = {}
    for comp in ribs:
        vs = list({v for f in comp for v in f.verts}); c = np.array([v.co[:] for v in vs])
        ext = c.max(0) - c.min(0); cen = c.mean(0)
        if ext[0] > 0.25 and cen[2] < 0.9: info["hem"] = vs
        elif abs(cen[0]) > 0.28: info["cuff_l" if cen[0] > 0 else "cuff_r"] = vs
        elif ext[0] < 0.04 and ext[2] > 0.12: info["plk"] = vs
    NUM["p2_islands"] = {k: len(v) for k, v in info.items()}
    knit_v = lambda v: v.link_faces and all(f.material_index == 0 for f in v.link_faces)
    out = {}

    def az_of(p): return math.degrees(math.atan2(p[0], -(p[1] - YC)))

    def binned(vals, keys, nb, fn):
        """per-bin fn of vals (circular bins over 360 deg), empty bins filled from the neighbours"""
        B = [[] for _ in range(nb)]
        for k, v in zip(keys, vals): B[int(((k + 180) % 360) / 360 * nb) % nb].append(v)
        R = np.array([fn(b) if b else np.nan for b in B])
        for _ in range(nb):
            if not np.isnan(R).any(): break
            for i in np.nonzero(np.isnan(R))[0]:
                nb_ = [R[(i - 1) % nb], R[(i + 1) % nb]]; nb_ = [x for x in nb_ if not np.isnan(x)]
                if nb_: R[i] = np.mean(nb_)
        return R
    # ---------------------------------------------------------------- hem
    if fA("p2_hem", 1) > 0 and "hem" in info:
        H = info["hem"]; NB = 72
        top = binned([v.co.z for v in H], [az_of(v.co) for v in H], NB, max)
        bot = binned([v.co.z for v in H], [az_of(v.co) for v in H], NB, min)
        for _ in range(3): top = (np.roll(top, 1) + 2 * top + np.roll(top, -1)) / 4; bot = (np.roll(bot, 1) + 2 * bot + np.roll(bot, -1)) / 4
        tz = lambda p: float(np.interp((az_of(p) + 180) % 360, (np.arange(NB) + 0.5) * 360 / NB, top, period=360))
        bz = lambda p: float(np.interp((az_of(p) + 180) % 360, (np.arange(NB) + 0.5) * 360 / NB, bot, period=360))
        hv = {v.index: i for i, v in enumerate(H)}
        hfaces = [f for f in {f for v in H for f in v.link_faces} if f.material_index == 1]
        out["hem_band_src_cm"] = [round(float((top - bot).min()) * 100, 2), round(float((top - bot).max()) * 100, 2)]
        # band height to hem_h (about 4 cm): scale up from the band foot, follow the knit body over the new height,
        # and carry the UV on along its own z gradient (same texel density, no stretch)
        HH = fA("hem_h", 0.040)
        if HH > 0:
            kf = [f for f in bm2.faces if f.material_index == 0 and abs(f.calc_center_median().x) < 0.26]
            kv = list({v for f in kf for v in f.verts}); ki = {v.index: i for i, v in enumerate(kv)}
            knT = BVHTree.FromPolygons([v.co[:] for v in kv], [[ki[v.index] for v in f.verts] for f in kf])

            def r_kn(p, z):
                d = Vector((p[0], p[1] - YC, 0)).normalized(); hit = knT.ray_cast(Vector((0, YC, z)), d, 0.6)
                return hit[3] if hit[0] is not None else None
            # UV gradient along z (per azimuth bin intercepts)
            rows, U_ = [], []
            for f in hfaces:
                for l in f.loops:
                    b_ = int(((az_of(l.vert.co) + 180) % 360) / 360 * NB) % NB
                    rows.append((l.vert.co.z, b_)); U_.append(tuple(l[uvl_].uv))
            Mx = np.zeros((len(rows), NB + 1)); Mx[:, 0] = [r[0] for r in rows]; Mx[np.arange(len(rows)), [r[1] + 1 for r in rows]] = 1
            G = np.linalg.lstsq(Mx, np.array(U_), rcond=None)[0][0]
            out["hem_uv_dz"] = [round(float(x), 3) for x in G]
            newz = {}
            for v in H:
                b_, t_ = bz(v.co), tz(v.co); k = HH / max(t_ - b_, 1e-3)
                newz[v.index] = b_ + (v.co.z - b_) * k
            for f in hfaces:
                for l in f.loops:
                    dz = newz[l.vert.index] - l.vert.co.z; l[uvl_].uv = (l[uvl_].uv[0] + G[0] * dz, l[uvl_].uv[1] + G[1] * dz)
            for v in H:
                z0, z1 = v.co.z, newz[v.index]
                r0, r1 = r_kn(v.co, z0), r_kn(v.co, z1)
                dx, dy = v.co.x, v.co.y - YC; r = math.hypot(dx, dy)
                rn = r + ((r1 - r0) if (r0 is not None and r1 is not None) else 0.0)
                v.co.x, v.co.y, v.co.z = dx * rn / r, YC + dy * rn / r, z1
            top = bot + HH
            out["hem_band_cm"] = round(HH * 100, 2)
        # BVH of the hem rib only
        hemT = BVHTree.FromPolygons([v.co[:] for v in H], [[hv[v.index] for v in f.verts] for f in hfaces])
        CUT = fA("hem_tuck", 0.012)
        dels = [f for f in bm2.faces if f.material_index == 0 and abs(f.calc_center_median().x) < 0.26
                and all(v.co.z < tz(v.co) - CUT for v in f.verts)]
        out["hem_knit_faces_cut"] = len(dels)
        bmesh.ops.delete(bm2, geom=dels, context='FACES')
        bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if not v.link_faces], context='VERTS')
        bm2.verts.ensure_lookup_table()

        def r_rib(p, z):   # outer radius of the hem rib at the azimuth of p, height z
            dx, dy = p[0], p[1] - YC; d = Vector((dx, dy, 0)).normalized()
            o = Vector((0, YC, z)); hit = hemT.ray_cast(o, d, 0.5)
            return hit[3] if hit[0] is not None else None
        nk = 0
        for v in bm2.verts:
            if not knit_v(v) or abs(v.co.x) > 0.26: continue
            t_ = tz(v.co)
            if v.co.z > t_ + 0.03: continue
            rr = r_rib(v.co, min(v.co.z, t_ - 0.004))
            if rr is None: continue
            w = sstep_((v.co.z - (t_ - 0.004)) / 0.03)
            lim = rr - fA("hem_in", 0.0045) + w * 0.010
            dx, dy = v.co.x, v.co.y - YC; r = math.hypot(dx, dy)
            if r > lim:
                k = lim / r; v.co.x = dx * k; v.co.y = YC + dy * k; nk += 1
        out["hem_knit_held_in"] = nk
        # band foot rolls in, band top eases onto the knit
        for v in H:
            t_, b_ = tz(v.co), bz(v.co); dx, dy = v.co.x, v.co.y - YC; r = math.hypot(dx, dy)
            dr = fA("hem_roll", 0.003) * sstep_(1 - (v.co.z - b_) / fA("hem_roll_h", 0.007)) \
                + fA("hem_topease", 0.0012) * sstep_(1 - (t_ - v.co.z) / 0.006)
            if dr > 0:
                k = (r - dr) / r; v.co.x = dx * k; v.co.y = YC + dy * k
        out["hem_band_cm"] = [round(float((top - bot).min()) * 100, 2), round(float((top - bot).max()) * 100, 2)]
        out["hem_top_front_z"] = round(float(np.interp(180, (np.arange(NB) + 0.5) * 360 / NB, top)), 4)
        out["hem_bot_front_z"] = round(float(np.interp(180, (np.arange(NB) + 0.5) * 360 / NB, bot)), 4)
        # ------------------------------------------------------------ placket: run on over the band to the foot
        if fA("p2_plk", 1) > 0 and "plk" in info:
            Pv = [v for v in info["plk"] if v.is_valid]
            zmin = min(v.co.z for v in Pv)
            C.log("plk dbg", len(Pv), zmin, sum(v.is_boundary for v in Pv), sorted(round(v.co.z, 4) for v in Pv)[:30],
                  sorted(round(v.co.x, 4) for v in Pv if v.co.z < zmin + 0.004))
            fr_ = {}
            for v in Pv:   # the strip is a closed box: keep the front layer (lowest y) of the bottom verts
                if v.co.z < zmin + 0.004:
                    kx = round(v.co.x, 3)
                    if kx not in fr_ or v.co.y < fr_[kx].co.y: fr_[kx] = v
            bot_row = sorted(fr_.values(), key=lambda v: v.co.x)
            # UV as an affine map of (x, z) fitted on the strip
            Arows, Urows = [], []
            for f in {f for v in Pv for f in v.link_faces if f.material_index == 1}:
                for l in f.loops:
                    Arows.append((l.vert.co.x, l.vert.co.z, 1.0)); Urows.append(tuple(l[uvl_].uv))
            Am = np.linalg.lstsq(np.array(Arows), np.array(Urows), rcond=None)[0]
            kd_ = _KD(len(H))
            for i, v in enumerate(H): kd_.insert(v.co, i)
            kd_.balance()
            bm2.faces.ensure_lookup_table(); tree_ = BVHTree.FromBMesh(bm2)
            zf = bz(Vector((0.0, YC - 0.2, 0.0))) + fA("plk_foot", 0.0008)
            n = max(2, int(math.ceil((bot_row[0].co.z - zf) / 0.006)))
            grid = [bot_row]
            for j in range(1, n + 1):
                row = []
                for b in bot_row:
                    z = b.co.z + (zf - b.co.z) * j / n
                    o_ = Vector((b.co.x, -0.45, z)); hit = tree_.ray_cast(o_, Vector((0, 1, 0)), 0.5)
                    for _k in range(4):   # pass through the buttons
                        if hit[0] is None or bm2.faces[hit[2]].material_index != 2: break
                        o_ = hit[0] + Vector((0, 1e-4, 0)); hit = tree_.ray_cast(o_, Vector((0, 1, 0)), 0.5)
                    y = (hit[0].y if hit[0] is not None else b.co.y) - fA("plk_off", 0.0022)
                    nv = bm2.verts.new((b.co.x, y, z))
                    co_, ii, d = kd_.find(nv.co)
                    src = H[ii][dfl]
                    for g, w in src.items(): nv[dfl][g] = w
                    row.append(nv)
                grid.append(row)
            nf = 0
            for j in range(n):
                for i in range(len(bot_row) - 1):
                    a, b, c, d = grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]
                    try:
                        f = bm2.faces.new((a, d, c, b)); f.material_index = 1; f.smooth = True; nf += 1
                        for l in f.loops:
                            l[uvl_].uv = tuple(np.array([l.vert.co.x, l.vert.co.z, 1.0]) @ Am)
                    except ValueError:
                        pass
            bm2.normal_update()
            ref_n = sum((f.normal for f in {f for v in Pv for f in v.link_faces if f.material_index == 1}), Vector())
            newf = {f for r_ in grid[1:] for v in r_ for f in v.link_faces}
            if newf and sum((f.normal for f in newf), Vector()).dot(ref_n) < 0:
                for f in newf: f.normal_flip()
                bm2.normal_update()
            out["placket_ext_faces"] = nf; out["placket_ext_z"] = [round(bot_row[0].co.z, 4), round(zf, 4)]
    # ---------------------------------------------------------------- cuffs
    if fA("p2_cuff", 1) > 0:
        bm2.verts.ensure_lookup_table()
        for s, sg in (("l", 1), ("r", -1)):
            key = "cuff_" + s
            if key not in info: continue
            CV = [v for v in info[key] if v.is_valid]
            E0, W0 = bh("lowerarm_" + s), bh("hand_" + s)
            a = (W0 - E0).normalized(); u = Vector((0, -1, 0)); u = (u - a * a.dot(u)).normalized(); w_ = a.cross(u)

            def loc(p):
                sx = (p - E0).dot(a); rv = p - (E0 + a * sx)
                return sx, math.degrees(math.atan2(rv.dot(w_), rv.dot(u))), rv.length, rv
            NB = 36
            L_ = [loc(v.co) for v in CV]
            stop = binned([l[0] for l in L_], [l[1] for l in L_], NB, min)
            sbot = binned([l[0] for l in L_], [l[1] for l in L_], NB, max)
            for _ in range(3): stop = (np.roll(stop, 1) + 2 * stop + np.roll(stop, -1)) / 4; sbot = (np.roll(sbot, 1) + 2 * sbot + np.roll(sbot, -1)) / 4
            ang = (np.arange(NB) + 0.5) * 360 / NB
            st_ = lambda ph: float(np.interp((ph + 180) % 360, ang, stop, period=360))
            sb_ = lambda ph: float(np.interp((ph + 180) % 360, ang, sbot, period=360))
            # skin radius per angle and per s (rays from the arm axis)
            def r_skin(sx, ph):
                t = math.radians(ph); d = u * math.cos(t) + w_ * math.sin(t)
                o = E0 + a * sx; best = None
                for tree in (body_t,):
                    hit = tree.ray_cast(o, d, 0.2)
                    if hit[0] is not None: best = hit[3] if best is None else max(best, hit[3])
                return best
            GAP, THK = fA("cuff_gap", 0.004), fA("car_thick", 0.003)
            # snug band: outer radius = skin + gap + thickness, smoothed over the angle
            ncv = 0
            RS = {}
            for v, (sx, ph, r, rv) in zip(CV, L_):
                rs = r_skin(sx, ph)
                if rs is None: continue
                RS[v.index] = rs
            for v, (sx, ph, r, rv) in zip(CV, L_):
                if v.index not in RS or rv.length < 1e-6: continue
                rt = RS[v.index] + GAP + THK
                rt -= fA("cuff_roll", 0.0025) * sstep_(1 - (sb_(ph) - sx) / fA("cuff_roll_h", 0.006))
                rt -= fA("cuff_topease", 0.001) * sstep_(1 - (sx - st_(ph)) / 0.006)
                v.co = E0 + a * sx + rv.normalized() * rt; ncv += 1
            out[key + "_verts_snug"] = ncv
            # cuff BVH for the knit hold-in
            ci = {v.index: i for i, v in enumerate(CV)}
            cfs = [f for f in {f for v in CV for f in v.link_faces} if f.material_index == 1]
            cT = BVHTree.FromPolygons([v.co[:] for v in CV], [[ci[v.index] for v in f.verts] for f in cfs])
            # knit inside the cuff: cut 1.2 cm past the cuff top, then hold in
            CUTC = fA("cuff_tuck", 0.012)
            dels = []
            for f in bm2.faces:
                if f.material_index != 0 or f.calc_center_median().x * sg < 0.2: continue
                ok = True
                for v in f.verts:
                    sx, ph, r, rv = loc(v.co)
                    if not (sx > st_(ph) + CUTC and sx < sb_(ph) + 0.03 and r < 0.09): ok = False; break
                if ok: dels.append(f)
            bmesh.ops.delete(bm2, geom=dels, context='FACES')
            bmesh.ops.delete(bm2, geom=[v for v in bm2.verts if not v.link_faces], context='VERTS')
            bm2.verts.ensure_lookup_table()
            out[key + "_knit_cut"] = len(dels)
            BL = fA("cuff_blouse", 0.04); nh = 0
            for v in bm2.verts:
                if not knit_v(v) or v.co.x * sg < 0.2: continue
                sx, ph, r, rv = loc(v.co)
                s0 = st_(ph)
                if sx < s0 - BL or sx > sb_(ph) + 0.03 or r > 0.09 or rv.length < 1e-6: continue
                hit = cT.ray_cast(E0 + a * min(sx, s0 + 0.004), rv.normalized(), 0.2)
                if hit[0] is None: continue
                ww = sstep_((s0 + 0.004 - sx) / BL)
                lim = hit[3] - THK - 0.0012 + ww * 0.03
                if r > lim:
                    v.co = E0 + a * sx + rv.normalized() * lim; nh += 1
            out[key + "_knit_held_in"] = nh
            gaps = [RS[k] for k in RS]
            out[key + "_gap_cm"] = round(GAP * 100, 2)
    bm2.to_mesh(car.data); bm2.free(); car.data.update()
    NUM["p2"] = out
    C.log("pass 2", json.dumps(out))


if fA("p2", 0) > 0:
    p2_pass()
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

# ============================================================================ v13: V-left edge + hem rib clean-up
def smooth_zone(ob, pred, it, axes=(True, True, True), mat=0):
    bm_ = bmesh.new(); bm_.from_mesh(ob.data); bm_.verts.ensure_lookup_table()
    vv = [v for v in bm_.verts if v.link_faces and all(f.material_index == mat for f in v.link_faces) and pred(v)]
    for _ in range(it):
        bmesh.ops.smooth_vert(bm_, verts=vv, factor=0.5, use_axis_x=axes[0], use_axis_y=axes[1], use_axis_z=axes[2])
    bm_.to_mesh(ob.data); bm_.free(); ob.data.update()
    return len(vv)


# blouse V edge at her left (+X): the strip of the blouse just inside the band edge, 0.9-1.17 m
NUM["v_left_smoothed"] = smooth_zone(bl, lambda v: 0.0 < v.co.x < fA("vl_x1", 0.11) and 0.90 < v.co.z < 1.17 and v.co.y < -0.04
                                     and not v.is_boundary, int(fA("vl_smooth", 6)))
nfix3, XB, MB = fix_blouse()
NUM["blouse_fixed_vs_solid"].append(nfix3)

# v13 t10: tuck at the V edge. A blouse triangle from a covered vert (behind the knit) to an open vert (in the V)
# cut through the knit facing and gave a saw-tooth line at her left (+X). Open verts near the edge go back to the depth
# of the nearest covered vert, with a smooth fall-off, so the blouse runs under the band edge.
if fA("tuck_r", 0.012) > 0:
    from mathutils.kdtree import KDTree as _KD
    car_t4 = bvh_of(car); XB = coords(bl); MB = vmats(bl)
    YB = Vector((0, 1, 0)); x0 = fA("tuck_x0", 0.0)
    zone = [i for i in np.nonzero(MB[:, 0] & ~MB[:, 1] & ~MB[:, 2])[0]
            if x0 < XB[i][0] < 0.12 and 0.90 < XB[i][2] < 1.20 and XB[i][1] < -0.03]
    cov, opn = [], []
    for i in zone:
        p = Vector(XB[i]); st = p - YB * 0.06
        hit = car_t4.ray_cast(st, YB, 0.06 - 0.0002)
        (cov if hit[0] is not None else opn).append(i)
    if cov and opn:
        kd_ = _KD(len(cov))
        for j, i in enumerate(cov): kd_.insert(Vector((XB[i][0], 0.0, XB[i][2])), j)
        kd_.balance()
        R = fA("tuck_r", 0.012); nt = 0
        for i in opn:
            co_, j, d = kd_.find(Vector((XB[i][0], 0.0, XB[i][2])))
            if d >= R: continue
            u = 1.0 - d / R; w = u * u * (3 - 2 * u)
            yc = XB[cov[j]][1] + fA("tuck_extra", 0.001)
            if yc > XB[i][1]:
                XB[i][1] += w * (yc - XB[i][1]); nt += 1
        set_coords(bl, XB)
        NUM["v_tuck"] = {"covered": len(cov), "open": len(opn), "moved": nt}
        NUM["v_tuck_smoothed"] = smooth_zone(bl, lambda v: x0 < v.co.x < 0.12 and 0.90 < v.co.z < 1.20 and v.co.y < -0.03
                                             and not v.is_boundary, int(fA("tuck_smooth", 2)), axes=(False, True, False))
        nfix4, XB, MB = fix_blouse()
        NUM["blouse_fixed_vs_solid"].append(nfix4)

# v14 test: smooth the far collar front end at the V (her right, -X), where the stand end and leaf point separate
if int(fA("cend_smooth", 0)) > 0:
    NUM["cend_smoothed"] = smooth_zone(bl, lambda v: -0.07 < v.co.x < -0.005 and v.co.y < -0.035 and v.co.z > 1.155,
                                       int(fA("cend_smooth", 0)), mat=1)

# ============================================================================ v13: blouse buttons placed again on the final placket
XB = coords(bl); MB = vmats(bl)
isb = MB[:, 2] & ~MB[:, 0] & ~MB[:, 1]
bmb = bmesh.new(); bmb.from_mesh(bl.data); bmb.verts.ensure_lookup_table()
seen = set(); bisl = []
for v in bmb.verts:
    if not isb[v.index] or v.index in seen: continue
    st = [v]; isl = []; seen.add(v.index)
    while st:
        u = st.pop(); isl.append(u.index)
        for e in u.link_edges:
            w = e.other_vert(u)
            if isb[w.index] and w.index not in seen: seen.add(w.index); st.append(w)
    bisl.append(isl)
# surface without the buttons
bmesh.ops.delete(bmb, geom=[f for f in bmb.faces if f.material_index != 0], context='FACES')
surf_t = BVHTree.FromBMesh(bmb); bmb.free()
car_t3 = bvh_of(car)
NUM["btn_b"] = []
for isl in bisl:
    c = XB[isl].mean(0); back = XB[isl, 1].max()
    ys = []
    for dx, dz in ((0, 0), (0.004, 0), (-0.004, 0), (0, 0.004), (0, -0.004), (0.003, 0.003), (-0.003, -0.003), (0.003, -0.003), (-0.003, 0.003)):
        hit = surf_t.ray_cast(Vector((c[0] + dx, -0.5, c[2] + dz)), Vector((0, 1, 0)), 1.0)
        if hit[0] is not None: ys.append(hit[0].y)
    if not ys: continue
    dy = (min(ys) - fA("btn_seat", 0.0004)) - back
    XB[isl, 1] += dy
    hc = car_t3.ray_cast(Vector((c[0], -0.5, c[2])), Vector((0, 1, 0)), 1.0)
    covered = hc[0] is not None and hc[0].y < XB[isl, 1].min()
    NUM["btn_b"].append({"z": round(float(c[2]), 3), "moved_mm": round(float(dy) * 1000, 2), "front_of_cardigan": not covered})
set_coords(bl, XB)

# ============================================================================ numbers
for k, o in (("Trousers", tr), ("Blouse", bl), ("Cardigan", car)):
    NUM.setdefault("tris", {})[k] = C.tri_count(o)
    NUM.setdefault("slots", {})[k] = [m.name for m in o.data.materials]
    NUM.setdefault("vgroups", {})[k] = len(o.vertex_groups)
NUM["tris_total"] = sum(NUM["tris"].values())
NUM["tris_vs_v12"] = {k: round(NUM["tris"][k] / v - 1, 3) for k, v in (("Trousers", 22428), ("Blouse", 18776), ("Cardigan", 53252))}


def neck_ref_dist(p):
    """signed distance of p to the neck reference (face mesh if present, else FitBody)."""
    tree = face_t if face_t is not None else fit_t
    loc, nr, fi, d = tree.find_nearest(Vector(p), 0.08)
    if loc is None: return 1.0
    v = Vector(p) - loc
    return v.length if v.dot(nr) >= 0 else -v.length


def measure(tag=""):
    """overlap table, stand height / gap, skirt visibility on the current (possibly posed) evaluated meshes."""
    dg = bpy.context.evaluated_depsgraph_get()
    def ev(ob):
        e = ob.evaluated_get(dg); m = e.to_mesh()
        X = np.array([e.matrix_world @ v.co for v in m.vertices]); M = np.zeros((len(X), len(ob.data.materials)), bool)
        for p in m.polygons: M[list(p.vertices), p.material_index] = True
        bm_ = bmesh.new(); bm_.from_mesh(m); bm_.transform(e.matrix_world); t = BVHTree.FromBMesh(bm_); bm_.free()
        e.to_mesh_clear(); return X, M, t
    XB_, MB_, tb = ev(bl); XC_, MC_, tc = ev(car); _, _, tbo = ev(body)
    tf = None; XF = None
    if face is not None:
        XF, _, tf = ev(face)
    th_ = ev(head)[2] if head is not None else tf
    out = {}
    # neck frame of the (posed) neck: rest frame is used for the rest pose; posed frame from the posed bones
    Op = C.bone_head(arm, "neck_01", True); AXp = (C.bone_head(arm, "neck_02", True) - Op).normalized()
    EFp = (Vector((0, -1, 0)) - AXp * AXp.dot(Vector((0, -1, 0)))).normalized(); EXp = AXp.cross(EFp)
    def pol(X):
        q = X - np.array(Op); h = q @ np.array(AXp); rr = q - np.outer(h, np.array(AXp))
        return h, np.linalg.norm(rr, axis=1), np.degrees(np.arctan2(rr @ np.array(EXp), rr @ np.array(EFp))) % 360
    hB, rB, tB = pol(XB_); hC, rC, tC = pol(XC_)
    colm = MB_[:, 1]
    carm = MC_[:, 0] | MC_[:, 1]
    rows = []
    for a in range(0, 360, 10):
        dth = lambda t: np.minimum(np.abs(t - a), 360 - np.abs(t - a))
        sc_ = colm & (dth(tB) < 2.5)
        se = carm & (dth(tC) < 2.5) & (hC > -0.10) & (hC < 0.06) & (rC < 0.14)
        row = {"az": a}
        if se.any():
            j = np.nonzero(se)[0][np.argmax(hC[se])]; E = np.array([rC[j], hC[j]]); row["car_edge_h_cm"] = round(float(E[1]) * 100, 2)
        else:
            E = None
        if sc_.any() and E is not None:
            idx = np.nonzero(sc_)[0]
            S = np.array([rB[idx[np.argmax(hB[idx])]], hB[idx].max()])
            k = idx[np.argmax(rB[idx] - hB[idx])]; L = np.array([rB[k], hB[k]])
            u = (L - S) / max(np.linalg.norm(L - S), 1e-6)
            row["leaf_past_edge_cm"] = round(float((L - E) @ u) * 100, 2)
            row["stand_top_h_cm"] = round(float(S[1]) * 100, 2)
            # v14: leaf fall (stand top -> lowest collar point, along the neck axis) and fold -> neck skin (radial)
            row["leaf_fall_cm"] = round(float(S[1] - hB[idx].min()) * 100, 2)
            row["leaf_width_cm"] = round(float(np.linalg.norm(L - S)) * 100, 2)
            fz = idx[hB[idx] > S[1] - 0.003]
            if len(fz):
                dd = EFp * math.cos(math.radians(a)) + EXp * math.sin(math.radians(a))
                hn = (tf if tf is not None else fit_t).ray_cast(Op + AXp * (S[1] - 0.004), dd, 0.3)
                if hn[0] is not None:
                    row["fold_to_neck_cm"] = round(float(rB[fz].max() - hn[3]) * 100, 2)
            if SK_TOP:
                row["stand_top_over_skirt_cm"] = round(float(S[1] - sk_top(a)) * 100, 2)
        else:
            row["leaf_past_edge_cm"] = None
        # blouse under the cardigan edge: ray from the neck axis 1.5 cm below the edge -> blouse hit before the knit
        if E is not None:
            p = Op + AXp * (E[1] - 0.015); d = EFp * math.cos(math.radians(a)) + EXp * math.sin(math.radians(a))
            hb = tb.ray_cast(p, d, 0.3); hc = tc.ray_cast(p, d, 0.3)
            row["blouse_under_1p5"] = bool(hb[0] is not None and (hc[0] is None or hb[3] < hc[3] + 1e-4))
        rows.append(row)
    out["overlap"] = rows
    out["fold_to_neck_cm"] = {r["az"]: r["fold_to_neck_cm"] for r in rows if "fold_to_neck_cm" in r}
    out["leaf_fall_cm"] = {r["az"]: r["leaf_fall_cm"] for r in rows if "leaf_fall_cm" in r}
    out["leaf_width_cm"] = {r["az"]: r["leaf_width_cm"] for r in rows if "leaf_width_cm" in r}
    # stand gap (ray): from the neck axis, 0.4 and 1.2 cm below the stand top: first collar hit - first neck hit
    gaps = {}
    tree = tf if tf is not None else fit_t
    for row in rows:
        a = row["az"]
        if row.get("stand_top_h_cm") is None: continue
        d = EFp * math.cos(math.radians(a)) + EXp * math.sin(math.radians(a))
        g_ = []
        for dh in (0.004, 0.012):
            p = Op + AXp * (row["stand_top_h_cm"] / 100 - dh)
            hn = tree.ray_cast(p, d, 0.3); hb = tb.ray_cast(p, d, 0.3)
            if hn[0] is None or hb[0] is None: continue
            g_.append(hb[3] - hn[3])
        if g_: gaps[a] = round(float(min(g_)) * 100, 2)
    out["stand_gap_min_cm"] = gaps
    out["stand_poke_cols"] = [a for a, g in gaps.items() if g < 0]
    # skirt visibility: rays from the skirt band toward 168 camera directions; occluders: garments, body, face
    if tf is not None:
        me = face.evaluated_get(dg).to_mesh(); me.calc_loop_triangles() if hasattr(me, "calc_loop_triangles") else None
        NRM = np.array([v.normal for v in me.vertices]); face.evaluated_get(dg).to_mesh_clear()
        sk = np.nonzero(SKIRT_SEL)[0]
        dirs = []
        for az in range(0, 360, 15):
            for el in (-15, 0, 15, 30, 45, 60, 80):
                dirs.append(Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)),
                                    -math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))))
        vis = np.zeros(len(sk), bool); vis_dirs = {}
        for j, i in enumerate(sk):
            p = Vector(XF[i]); n = Vector(NRM[i])
            for di, d in enumerate(dirs):
                if d.dot(n) < 0.1: continue
                o = p + n * 0.0008
                if any(t.ray_cast(o, d, 3.0)[0] is not None for t in (tb, tc, tbo, tf, th_)): continue
                vis[j] = True; vis_dirs[di] = vis_dirs.get(di, 0) + 1
        hS, rS, tS = pol(XF[sk])
        out["skirt_pts"] = int(len(sk)); out["skirt_visible"] = int(vis.sum())
        out["skirt_visible_by_az"] = {a: int((vis & (np.minimum(np.abs(tS - a), 360 - np.abs(tS - a)) < 5)).sum()) for a in range(0, 360, 10)}
        out["skirt_visible_by_az"] = {a: v for a, v in out["skirt_visible_by_az"].items() if v}
        top = sorted(vis_dirs.items(), key=lambda kv: -kv[1])[:6]
        out["skirt_visible_worst_cams"] = [{"az": (k // 7) * 15, "el": (-15, 0, 15, 30, 45, 60, 80)[k % 7], "n": v} for k, v in top]
        VIS_IDX[tag] = sk[vis]
    return out


VIS_IDX = {}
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
NUM["rest"] = measure("rest")
ov = [r for r in NUM["rest"]["overlap"] if r.get("leaf_past_edge_cm") is not None]
if ov:
    m = min(ov, key=lambda r: r["leaf_past_edge_cm"])
    NUM["overlap_min"] = {"cm": m["leaf_past_edge_cm"], "az": m["az"]}
C.log("REST", json.dumps({k: NUM["rest"][k] for k in NUM["rest"] if k != "overlap"}))
C.log("OVERLAP", json.dumps(NUM["rest"]["overlap"]))
OUTBLEND = os.path.join(OUTD, "v14_final%s.blend" % TAG)
bpy.ops.wm.save_as_mainfile(filepath=OUTBLEND)


# ============================================================================ face skinning (dump weights) for the pose checks
def skin_face(ob=None):
    ob = ob or face
    if ob is None or not os.path.exists(FACE_W): return False
    if ob.modifiers: return True
    Wd = json.load(open(FACE_W)); bones = Wd["bones"]
    UF = np.fromfile(FACE_X).reshape(-1, 3) * np.array([1, -1, 1]) * 0.01
    kd_ = KDTree(len(UF))
    for i, p in enumerate(UF): kd_.insert(Vector(p), i)
    kd_.balance()
    Wmap = {e[0]: e[1] for e in Wd["W"]}
    par = Wd.get("parent", [])

    def body_bone(bi):   # facial bones are not in the body rig: use the nearest ancestor that is
        k = 0
        while bi is not None and bi >= 0 and bones[bi] not in arm.data.bones and k < 50:
            bi = par[bi] if bi < len(par) else None; k += 1
        return bones[bi] if bi is not None and bi >= 0 and bones[bi] in arm.data.bones else "head"
    groups = {}
    for v in ob.data.vertices:
        co, gi, d = kd_.find(v.co)
        if d > 1e-4: continue
        acc = {}
        for bi, w in Wmap.get(gi, []):
            bn = body_bone(bi); acc[bn] = acc.get(bn, 0.0) + w
        for bn, w in acc.items():
            g = groups.get(bn) or ob.vertex_groups.new(name=bn); groups[bn] = g
            g.add([v.index], w, 'REPLACE')
    md_ = ob.modifiers.new("Armature", 'ARMATURE'); md_.object = arm
    ob.parent = arm; ob.matrix_parent_inverse = arm.matrix_world.inverted()
    NUM["face_skinned_groups_" + ob.name] = len(groups)
    return True


FACE_X = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face_X.f64")
FACE_W = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face.json")


def pose_neck(turn=0.0, nod=0.0):
    C.reset_pose(arm)
    Mw = arm.matrix_world; Mi = Mw.inverted()
    for bn, f in (("neck_01", 0.35), ("neck_02", 0.35), ("head", 0.30)):
        pb = arm.pose.bones[bn]; hw = Mw @ pb.head
        R_ = Matrix.Rotation(math.radians(turn * f), 4, AX) @ Matrix.Rotation(math.radians(nod * f), 4, Vector((1, 0, 0)))
        pb.matrix = Mi @ Matrix.Translation(hw) @ R_ @ Matrix.Translation(-hw) @ Mw @ pb.matrix
        bpy.context.view_layer.update()


POSES = [("turnL20", 20, 0), ("turnR20", -20, 0), ("nod10", 0, 10)]
if A_.get("poses", "1") != "0" and face is not None and skin_face() and (head is None or skin_face(head)):
    NUM["poses"] = {}
    for pn, tu, nd in POSES:
        pose_neck(tu, nd)
        r_ = measure(pn)
        NUM["poses"][pn] = {"stand_poke_cols": r_["stand_poke_cols"], "stand_gap_min_cm": min(r_["stand_gap_min_cm"].values()),
                            "skirt_visible": r_.get("skirt_visible"), "skirt_visible_by_az": r_.get("skirt_visible_by_az"),
                            "worst_cams": r_.get("skirt_visible_worst_cams")}
        C.log("POSE", pn, json.dumps(NUM["poses"][pn]))
    C.reset_pose(arm)
json.dump(NUM, open(os.path.join(OUTD, "numbers%s.json" % TAG), "w"), indent=1)

# ============================================================================ renders (900 px): marker set + real-colour set
if A_.get("render", "1") != "0":
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    sc = C.setup_render("EEVEE", 900, 1.0)
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= fA("light_k", 0.3)
    body.hide_render = False
    fit.hide_render = face is not None
    skin = C.flat_mat("R_skin", "#c9b29c", 0.7)
    green = C.flat_mat("R_marker", "#18e018", 0.6)
    red = C.flat_mat("R_visible", "#ff10f0", 0.5)
    body.data.materials.clear(); body.data.materials.append(skin)
    for p in body.data.polygons: p.material_index = 0
    fit.data.materials.clear(); fit.data.materials.append(skin)
    if face is not None:
        face.data.materials.clear(); face.data.materials.append(skin); face.data.materials.append(green)
        for p in face.data.polygons:
            p.material_index = 1 if all(SKIRT_SEL[v] for v in p.vertices) or sum(SKIRT_SEL[v] for v in p.vertices) >= 2 else 0
            p.use_smooth = True
        face.hide_render = False
        if head is not None:
            face.hide_render = True
            head.data.materials.clear(); head.data.materials.append(skin); head.data.materials.append(green)
            for p in head.data.polygons:
                p.material_index = 1 if sum(HEAD_SEL[v] for v in p.vertices) >= 2 else 0
                p.use_smooth = True
            head.hide_render = False
    else:
        bmf = bmesh.new(); bmf.from_mesh(fit.data)
        bmesh.ops.delete(bmf, geom=[v for v in bmf.verts if v.co.z < 1.19], context='VERTS')
        bmf.to_mesh(fit.data); bmf.free()
    MARK = {"M_blouse": "#5c8fd6", "M_collar": "#2f5fb0", "M_btn_b": "#ffffff", "M_cardigan": "#e08a3c",
            "M_rib": "#c06a20", "M_btn_c": "#5a3a10", "M_trousers": "#606060", "M_waistband": "#505050"}
    REAL = {"M_blouse": "#ece2cf", "M_collar": "#ece2cf", "M_btn_b": "#f4efe6", "M_cardigan": "#b07a7e",
            "M_rib": "#b07a7e", "M_btn_c": "#7a5a60", "M_trousers": "#3a3a3d", "M_waistband": "#3a3a3d"}

    def paint(cm):
        for m in bpy.data.materials:
            if m.name in cm: C.flat_mat(m.name, cm[m.name], 0.85 if "btn" not in m.name else 0.4)

    def shot(name, az, el, center, ortho, folder):
        cam = sc.camera
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)),
                    math.sin(math.radians(el))))
        cam.location = Vector(center) + d * 5.0
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = ortho; cam.data.clip_end = 20
        sc.render.resolution_x = sc.render.resolution_y = 900
        sc.render.filepath = os.path.join(folder, name + ".png")
        bpy.ops.render.render(write_still=True)
        return sc.render.filepath

    lowb = min((b["z"] for b in NUM.get("btn_b", [])), default=1.0)
    SH = [("01_front_bust", 0, 0, (0, 0, 1.10), 0.40), ("02_q34_left", 45, 5, (0, 0, 1.12), 0.40),
          ("03_q34_right", -45, 5, (0, 0, 1.12), 0.40), ("04_side_left", 90, 5, (0, 0, 1.12), 0.42),
          ("05_side_right", -90, 5, (0, 0, 1.12), 0.42), ("06_back_nape", 180, 15, (0, 0.03, 1.18), 0.32),
          ("07_top_shoulders", 0, 80, (0, 0.0, 1.18), 0.48), ("08_collar_front", 0, 8, (0, -0.03, 1.19), 0.20),
          ("09_lower_button", 0, 0, (0, -0.06, lowb), 0.10), ("10_waist_hem", 0, 0, (0, 0, 0.90), 0.50),
          ("11_back_high_left", 135, 35, (0, 0.02, 1.18), 0.34), ("12_back_high_right", -135, 35, (0, 0.02, 1.18), 0.34)]
    if A_.get("extra"):   # the worst skirt-ray directions, as real camera views
        SH += [("x1_az270_el45", -90, 45, (0, 0.01, 1.21), 0.26), ("x2_az240_el80", -120, 80, (0, 0.01, 1.21), 0.26),
               ("x3_az135_el80", 135, 80, (0, 0.01, 1.21), 0.26), ("x4_az105_el60", 105, 60, (0, 0.01, 1.21), 0.26),
               ("x5_az90_el45", 90, 45, (0, 0.01, 1.21), 0.26), ("x6_az180_el60", 180, 60, (0, 0.01, 1.21), 0.26)]
    if A_.get("quick"):
        SH = [s for s in SH if s[0] in A_["quick"].split(",")]
    out = []
    for setn, cm in (("marker", MARK), ("real", REAL)):
        if setn == "real" and A_.get("quick") and not A_.get("realtoo"): continue
        paint(cm)
        if face is not None:
            face.data.materials[1] = green if setn == "marker" else skin
            if head is not None: head.data.materials[1] = green if setn == "marker" else skin
        fold = os.path.join(REND, setn); os.makedirs(fold, exist_ok=True)
        for s in SH:
            out.append((shot(*s, fold), setn + " " + s[0][3:]))
    # pose renders (marker set)
    if face is not None and face.modifiers and not A_.get("quick"):
        paint(MARK); face.data.materials[1] = green
        if head is not None: head.data.materials[1] = green
        fold = os.path.join(REND, "pose"); os.makedirs(fold, exist_ok=True)
        for pn, tu, nd in POSES:
            pose_neck(tu, nd)
            for s in (("back_nape", 180, 15, (0, 0.03, 1.18), 0.32), ("q34_" + ("left" if tu >= 0 else "right"), 45 if tu >= 0 else -45, 10, (0, 0, 1.14), 0.36)):
                out.append((shot(pn + "_" + s[0], *s[1:], fold), pn + " " + s[0]))
        C.reset_pose(arm)
    NUM["renders"] = [o[0] for o in out]
    json.dump(NUM, open(os.path.join(OUTD, "numbers%s.json" % TAG), "w"), indent=1)

# ============================================================================ export
if A_.get("export", "0") == "1":
    bpy.ops.wm.open_mainfile(filepath=OUTBLEND)
    arm = bpy.data.objects["root"]
    for k in ("Blouse", "Cardigan"):   # v14: the trousers stay v13
        C.export_fbx(arm, [bpy.data.objects[k]], os.path.join(EXPD, "MariaElder_%s_v14%s.fbx" % (k, TAG)))
    NUM["fbx_root_scales"] = {k: C.fbx_node_scales(os.path.join(EXPD, "MariaElder_%s_v14%s.fbx" % (k, TAG))) for k in ("Blouse", "Cardigan")}
    json.dump(NUM, open(os.path.join(OUTD, "numbers%s.json" % TAG), "w"), indent=1)
C.log("DONE")
