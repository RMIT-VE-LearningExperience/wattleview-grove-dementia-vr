"""v11 stage 2 (copy of finish_v10.py + v11 neck: cardigan neckline pull-in, symmetric collar, blouse shoulder trim). v10 stage 2: details on the draped garments, UVs, skin, checks, renders, contact sheet, numbers, export.
blender -b --factory-startup -P finish_v10.py -- --body <MariaElder_body.fbx> [--export] [--norender]
Reads garments/v10/v10_drape.blend (from drape_v10.py)."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import v8common as C
C.OUT = os.path.join(C.CHAR, "garments", "v11")
C.EXP = os.path.join(C.CHAR, "garments", "v11", "export")
import v8shape as S
import v8garm as G
import v9lib as V
import gen9 as N
import gen10 as T
from mathutils.kdtree import KDTree
from v8shape import TRUNK, ARM, LEG
from v8common import log

A = C.args()
BODY = A.get("body", C.DEFAULT_BODY)
OUT, EXP = C.OUT, C.EXP
TAG = A.get("tag", "")
SFX = ("_" + TAG) if TAG else ""
if TAG:
    EXP = os.path.join(OUT, "export_" + TAG)
LOOK = os.path.join(OUT, "renders" + SFX); os.makedirs(LOOK, exist_ok=True)
NUM = {"units": "cm unless named", "body": BODY}

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
F.N = S.vertex_normals(F.P, F.tris)
L = S.measure(F, arm)
D = G.design(F, L)
D["tr_waist_z"] = L["waist_z"]
D["cardigan_neck_air"] = float(A.get("car_neck_air", 0.022))
Wt = G.Weights(F, body)
fit = C.new_obj("FitBody", F.P, F.tris)
for n in Wt.names:
    fit.vertex_groups.new(name=n)
for i, w in enumerate(F.W):
    for g, x in w.items():
        fit.vertex_groups[g].add([i], float(x), 'REPLACE')
fit.parent = arm
fit.modifiers.new("Armature", 'ARMATURE').object = arm
for p in fit.data.polygons:
    p.use_smooth = True
fit.data.materials.append(C.flat_mat("Skin", C.COL["body"]))
body.hide_render = True; body.hide_viewport = True

src = os.path.join(OUT, A.get("drape_blend", "v10_drape.blend"))
with bpy.data.libraries.load(src) as (dfrom, dto):
    dto.objects = [n for n in dfrom.objects if n in ("Cardigan", "FoundationProxy0", "FoundationProxy1")
                   + (() if A.get("trousers_blend") else ("Trousers",))
                   + (() if A.get("blouse_blend") else ("Blouse",))]
OBJS = list(dto.objects)
if A.get("blouse_blend"):                         # blouse from a separate blouse-only drape run
    with bpy.data.libraries.load(os.path.join(OUT, A["blouse_blend"])) as (dfrom, dto3):
        dto3.objects = ["Blouse"]
    OBJS += list(dto3.objects)
if A.get("trousers_blend"):                       # trousers from a separate trousers-only drape run
    with bpy.data.libraries.load(os.path.join(OUT, A["trousers_blend"])) as (dfrom, dto2):
        dto2.objects = ["Trousers"]
    OBJS += list(dto2.objects)
GAR = {}
for o in OBJS:
    bpy.context.scene.collection.objects.link(o)
    if o.name.startswith("Foundation"):
        o.hide_render = True
    else:
        GAR[o.name.lower()] = o
proxies = [o for o in OBJS if o.name.startswith("Foundation")]
MB = {"cardigan": C.flat_mat("M_btn_c", C.COL["button"], 0.4), "blouse": C.flat_mat("M_btn_b", C.COL["bbutton"], 0.4)}
RIB = C.flat_mat("M_rib", C.COL["cardigan"])
wr = {s: V.arm_chain(L, s)[2] for s in "lr"}
near_wr = lambda c, r=0.1: min((c - wr["l"]).length, (c - wr["r"]).length) < r
colT = V.col_tree(F, proxies)


# ----------------------------------------------------------------------------- helpers
def wco(ob):
    return np.array([(ob.matrix_world @ v.co)[:] for v in ob.data.vertices])


def inside_count(ob, tree=colT, eps=0.0):
    P = wco(ob)
    d = C.signed_dist(tree, P, 0.05)
    return int((d < eps).sum()), d


def resolve_rest(ob, tree, dmin=0.0025, it=3):
    """Rest pose: verts closer than dmin to the collision surface (or inside) move out along its normal."""
    me = ob.data
    for _ in range(it):
        n = 0
        for v in me.vertices:
            loc, nn, fi, d = tree.find_nearest(v.co, 0.03)
            if loc is None:
                continue
            s = (v.co - loc).dot(nn)
            if s < dmin:
                v.co = loc + nn * dmin; n += 1
        me.update()
    return n


def ordered_border(ob, pred):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    loops = V.boundary_loops(bm)
    best = None
    for lp in loops:
        cs = [((e.verts[0].co + e.verts[1].co) / 2) for e in lp]
        k = sum(1 for c in cs if pred(c))
        if k > len(lp) * 0.6 and (best is None or len(lp) > len(best)):
            best = lp
    out = [v.co.copy() for v in V.ordered_loop(best)] if best else []
    bm.free()
    return out


def resample(loop, step, closed=True):
    P = np.array([p[:] for p in loop])
    if closed:
        P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(8, int(s[-1] / step))
    t = np.linspace(0, s[-1], n, endpoint=not closed)
    return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1), s[-1]


def surface_tree(ob):
    me = ob.data
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def band(name, ob, loop, inward_fn, width, ribs_period, depth, lift, closed=True, step=0.008, rows=3, mat=None, wv=3):
    """Rib band: a strip that follows `loop` on the surface of `ob`, from the border inward by `width`,
    lifted `lift` off the surface, corrugated across (wales of `ribs_period`), closed with an inner face and a
    rolled outer edge (thickness `depth`). Returns the object."""
    tree = surface_tree(ob)
    Pl, Ltot = resample(loop, step, closed)
    n = len(Pl)
    sub = max(4, int(round(step / (ribs_period / 4))))          # 4 verts per wale across the loop direction
    # finer sampling along the loop for the wales
    Pf, _ = resample([Vector(p) for p in Pl], ribs_period / wv, closed)
    nf = len(Pf)
    rowsP = []
    for j in range(rows + 1):
        v = width * j / rows
        R = []
        for i in range(nf):
            p = Vector(Pf[i])
            q = p + inward_fn(p) * v
            loc, nn, fi, d = tree.find_nearest(q, 0.05)
            if loc is None:
                loc, nn = q, Vector((0, 0, 1))
            R.append((loc, nn))
        rowsP.append(R)
    # v11 r16: smooth each row along the loop (the surface snap copies the jagged knit border)
    _rs = int(A.get("band_row_smooth", 0)) if name.startswith(tuple(A.get("band_smooth_names", "Rib_front").split(","))) else 0
    for _ in range(_rs):
        for R in rowsP:
            L0 = [loc.copy() for loc, nn in R]
            for i in range(nf):
                if not closed and i in (0, nf - 1):
                    continue
                a, b = L0[(i - 1) % nf], L0[(i + 1) % nf]
                R[i] = (L0[i] * 0.5 + (a + b) * 0.25, R[i][1])
    _ew = float(A.get("edge_wale", 1.0)) if _rs else 1.0
    verts, faces = [], []
    # outer face with wales: height = lift + depth*0.5*(1+cos)
    m = nf
    for j, R in enumerate(rowsP):
        for i, (loc, nn) in enumerate(R):
            ph = 2 * math.pi * i / float(wv)
            h = lift + depth * (0.55 + 0.45 * math.cos(ph) * (_ew if j == 0 else 1.0))
            verts.append(loc + nn * h)
    for j, R in enumerate(rowsP):                     # inner face (flat, just over the surface)
        for i, (loc, nn) in enumerate(R):
            verts.append(loc + nn * (lift * 0.4))
    off = (rows + 1) * m
    rng = range(m) if closed else range(m - 1)
    for j in range(rows):
        for i in rng:
            a, b = j * m + i, j * m + (i + 1) % m
            faces.append((a, b, b + m, a + m))
            faces.append((off + a + m, off + b + m, off + b, off + a))
    for i in rng:                                     # rolled border edge (row 0) and inner edge (row rows)
        a, b = i, (i + 1) % m
        faces.append((off + a, off + b, b, a))
        a, b = rows * m + i, rows * m + (i + 1) % m
        faces.append((a, b, off + b, off + a))
    if not closed:
        for i in (0, m - 1):
            for j in range(rows):
                a, b = j * m + i, (j + 1) * m + i
                faces.append((a, b, off + b, off + a) if i == 0 else (b, a, off + a, off + b))
    me = bpy.data.meshes.new(name); me.from_pydata([v[:] for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat or RIB)
    for p in me.polygons:
        p.use_smooth = True
    # uv: u along the loop, v across (1 UV unit = 1 m)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            k = vi % off
            uvl.data[li].uv = ((k % m) * ribs_period / wv, (k // m) * width / rows)
    log("band %s: loop %.1f cm, %d x %d, faces %d" % (name, Ltot * 100, m, rows, len(me.polygons)))
    return o


def trim_under(ob, dist_fn, keep):
    """Delete garment faces that a band covers (all verts with dist_fn < keep)."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    kill = [f for f in bm.faces if all(dist_fn(v) < keep for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data); bm.free()


# ----------------------------------------------------------------------------- rest-pose clean up (v10)
t0 = time.time()
tr_ob, bl, car = GAR["trousers"], GAR["blouse"], GAR["cardigan"]


def laplace(ob, it=3, f=0.5, region=None):
    """Light smooth after the sim (interior verts only), to settle the knit surface."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for _ in range(it):
        new = {}
        for v in bm.verts:
            if v.is_boundary or not v.link_edges:
                continue
            if region is not None and not region(v.co):
                continue
            nb = [e.other_vert(v).co for e in v.link_edges]
            new[v] = v.co * (1 - f) + sum(nb, Vector()) / len(nb) * f
        for v, c in new.items():
            v.co = c
    bm.to_mesh(ob.data); bm.free()


def push_under(ob, outer, gap=0.003, min_body=0.0015, rng=0.03, region=None, cos=0.9):
    """Put the verts of ob that are outside (or less than gap inside) the outer garment at -gap under it,
    only where the nearest outer point is face-interior; keep min_body off the collision body."""
    ot = surface_tree(outer)
    me = ob.data
    n = ns = 0
    for v in me.vertices:
        if region is not None and not region(v.co):
            continue
        loc, nn, fi, d = ot.find_nearest(v.co, rng)
        if loc is None:
            continue
        dv = v.co - loc
        if dv.length > 1e-5 and abs(dv.normalized().dot(nn)) < cos:
            continue
        s = dv.dot(nn)
        if s < 0:
            ns += 1
        if s > -gap:
            q = loc - nn * gap
            bl_, bn, _, _ = colT.find_nearest(q, 0.03)
            if bl_ is not None and (q - bl_).dot(bn) < min_body:
                q = bl_ + bn * min_body
            v.co = q; n += 1
    me.update()
    log("push_under %s under %s: moved %d, already under %d" % (ob.name, outer.name, n, ns))
    return n


NUM["rest_moves"] = {}
laplace(car, 3, 0.5)
ctr = Vector((0, F.neck["ring_c"].y, 0))


def col_r(azr):
    """neck column radius (ellipse rx, ry round the ring centre) along azimuth azr (radians, 0 = front)"""
    rx, ry = F.neck["rx"], F.neck["ry"]
    return rx * ry / math.sqrt((ry * math.sin(azr)) ** 2 + (rx * math.cos(azr)) ** 2)


def smooth01(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


# v11: the cardigan neckline is pulled in to the neck base: back at C7, 1.5-2 cm off the neck at the sides,
# so the knit covers the shoulder from the neck base to the shoulder tip. The V (|az| < 55) stays.
NECK_OFF = float(A.get("car_neck_off", 0.017))
_bm = bmesh.new(); _bm.from_mesh(car.data)
_nb = [v for v in _bm.verts if v.is_boundary and v.co.z > D["zB"] - 0.01]
_disp = []
for v in _nb:
    p = v.co; a = math.atan2(p.x - ctr.x, -(p.y - ctr.y)); r = math.hypot(p.x - ctr.x, p.y - ctr.y)
    w = smooth01((abs(math.degrees(a)) - 55) / 25.0)
    rt = col_r(a) + NECK_OFF
    d = Vector((0, 0, 0))
    if w > 0 and r > rt:
        d = Vector((math.sin(a), -math.cos(a), 0)) * ((rt - r) * w)
    _disp.append((p.copy(), d))
_bm.free()
_kdn = KDTree(len(_disp))
for _i, (p, d) in enumerate(_disp):
    _kdn.insert(p, _i)
_kdn.balance()
_FALL = float(A.get("car_neck_fall", 0.05))
_nm = 0
for v in car.data.vertices:
    if v.co.z < L["armpit_z"]:
        continue
    hits = _kdn.find_n(v.co, 6)
    if not hits or hits[0][2] > _FALL:
        continue
    ws = [1.0 / (h[2] + 0.004) for h in hits]
    dd = sum((_disp[h[1]][1] * w for h, w in zip(hits, ws)), Vector()) / sum(ws)
    f = 1.0 - smooth01(hits[0][2] / _FALL)
    if dd.length * f > 1e-5:
        v.co = v.co + dd * f; _nm += 1
car.data.update()
laplace(car, 2, 0.5, lambda c: c.z > L["armpit_z"] + 0.05 and abs(c.x) > 0.03)
NUM["rest_moves"]["cardigan_neck_pull"] = _nm
log("cardigan neck pull-in: %d verts" % _nm)
# v10 r3: settle the crumpled knee / shin folds of the trousers (after the sim; resolve_rest then clears the body)
laplace(tr_ob, int(A.get("tr_smooth", 0)), 0.5,
        lambda c: L["floor"] + 0.06 < c.z < L["crotch_z"] - 0.08)
NUM["rest_moves"]["trousers"] = resolve_rest(tr_ob, colT, 0.0025)
NUM["rest_moves"]["cardigan"] = resolve_rest(car, V.col_tree(F, proxies, [tr_ob]), 0.0045)   # room for the blouse
NUM["rest_moves"]["blouse"] = resolve_rest(bl, colT, 0.0015)
# blouse tucked under the trouser waistband, then under the cardigan everywhere the cardigan covers it
NUM["rest_moves"]["blouse_under_trousers"] = push_under(bl, tr_ob, 0.002, 0.0012, 0.03,
                                                         lambda c: c.z < D["tr_waist_z"] + 0.005)
NUM["rest_moves"]["blouse_under_cardigan"] = push_under(bl, car, 0.003, 0.0015, 0.03)
# v10 r2: second pass for the specks at the armpit / back / neck: looser normal test, but only away from the
# cardigan borders (the V, the neck, the cuffs and the hem stay as they are)
_cbm = bmesh.new(); _cbm.from_mesh(car.data)
_cbp = [v.co.copy() for v in _cbm.verts if v.is_boundary]; _cbm.free()
_kd = KDTree(len(_cbp))
for _i, _p in enumerate(_cbp):
    _kd.insert(_p, _i)
_kd.balance()
for _it in range(0):            # r2: off (raised the through count)
    NUM["rest_moves"]["blouse_under_cardigan_pass%d" % (_it + 2)] = push_under(
        bl, car, 0.003, 0.0012, 0.04, lambda c: _kd.find(c)[2] > 0.03, cos=0.3)
log("rest clean %.1fs" % (time.time() - t0))
# ----------------------------------------------------------------------------- cardigan bands + buttons
car = GAR["cardigan"]
hem = D["hem_z"]
inward_up = lambda p: Vector((0, 0, 1))


def cuff_in(s):
    u = (wr[s] - V.arm_chain(L, s)[1]).normalized()
    return lambda p: -u


# v11 r16: smooth the jagged neck / V border and the cuff border of the knit (1D along the border, no corner
# skip: the teeth are the sharp corners), before the rib bands follow them. The V point stays.
_BS = int(A.get("border_smooth", 0))
if _BS:
    _bm = bmesh.new(); _bm.from_mesh(car.data)
    _bv = [v for v in _bm.verts if v.is_boundary and v.co.z > D["zB"] - 0.01]
    _vpt = min(_bv, key=lambda v: v.co.z + 10 * (v.co.y > F.neck["ring_c"].y)).co.copy() if _bv else None
    def _bmask(c):
        if c.z > D["zB"] - 0.01:
            return _vpt is None or (c - _vpt).length > 0.012
        return False
    for _ in range(_BS):
        nb = {}
        for e in _bm.edges:
            if e.is_boundary:
                a, b = e.verts
                nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
        mv = {v: (ns[0].co + ns[1].co) * 0.5 - v.co for v, ns in nb.items() if len(ns) == 2 and _bmask(v.co)}
        for v, d in mv.items():
            v.co += d * 0.5
    _bm.to_mesh(car.data); _bm.free(); car.data.update()
    log("cardigan border smooth: %d it" % _BS)
# v11 r16: cut the sleeve shards that hang past the cuff line (faces past the median border + cuff_cut)
_CC = float(A.get("cuff_cut", 0))
if _CC > 0:
    _bm = bmesh.new(); _bm.from_mesh(car.data)
    _kill = set()
    for s in "lr":
        u = (wr[s] - V.arm_chain(L, s)[1]).normalized()
        bt = sorted((v.co - wr[s]).dot(u) for v in _bm.verts if v.is_boundary and (v.co - wr[s]).length < 0.1)
        if not bt:
            continue
        tm = bt[len(bt) // 2]
        for f in _bm.faces:
            if any((v.co - wr[s]).length < 0.12 and (v.co - wr[s]).dot(u) > tm + _CC for v in f.verts):
                _kill.add(f)
        log("cuff %s: border t median %.1f cm, max %.1f cm" % (s, tm * 100, bt[-1] * 100))
    bmesh.ops.delete(_bm, geom=list(_kill), context='FACES')
    bmesh.ops.delete(_bm, geom=[v for v in _bm.verts if not v.link_faces], context='VERTS')
    _bm.to_mesh(_bm_me := car.data); _bm.free(); car.data.update()
    log("cuff shard faces removed: %d" % len(_kill))
hem_loop = ordered_border(car, lambda c: c.z < hem + 0.12 and not near_wr(c))   # the sim lifts the hem (blouson)
BANDS = []
BANDS.append(band("Rib_hem", car, hem_loop, inward_up, 0.04, 0.012, 0.0022, 0.0012))
for s in "lr":
    lp = ordered_border(car, lambda c, s=s: (c - wr[s]).length < 0.1)
    BANDS.append(band("Rib_cuff_" + s, car, lp, cuff_in(s), 0.05, 0.012, 0.002, 0.0012))
# front band: along the neck + V border (open loop from V point to V point), plus the centre strip to the hem
neck_loop = ordered_border(car, lambda c: c.z > D["zB"] - 0.01)
nl = np.array([p[:] for p in neck_loop])
# rotate the loop so it starts at the V point (lowest point at the front)
i0 = int(np.argmin(nl[:, 2] + 10 * (nl[:, 1] > F.neck["ring_c"].y)))
nl = np.roll(nl, -i0, 0)
nc = Vector((0, F.neck["ring_c"].y, D["neck_z"]))


def into_garment_from_neck(p):
    d = Vector((p.x - nc.x, p.y - nc.y, 0))
    if p.z < D["neck_z"] - 0.02:                     # V edges: inward = sideways away from the centre front
        d = Vector((math.copysign(1, p.x) if abs(p.x) > 1e-4 else 1, 0, -0.3))
    return d.normalized()


BANDS.append(band("Rib_front", car, [Vector(p) for p in nl], into_garment_from_neck, 0.025, 0.012, 0.002, 0.0012,
                  closed=True))
# centre strip (button band) from the V point down to the hem
zv = float(nl[0, 2])
strip = [Vector((0.0, 0, z)) for z in np.arange(zv, hem + 0.039, -0.01)]
stree = surface_tree(car)
sp = []
for p in strip:
    hit = stree.ray_cast(Vector((0, -0.5, p.z)), Vector((0, 1, 0)))
    if hit[0] is not None:
        sp.append(hit[0] + Vector((-0.0125, 0, 0)))
BANDS.append(band("Rib_placket", car, sp, lambda p: Vector((1, 0, 0)), 0.025, 0.012, 0.0022, 0.0018, closed=False))
# buttons
btn_bm = bmesh.new()
zs_b = np.linspace(zv - 0.015, hem + 0.05, 5)
bt = surface_tree(BANDS[-1])
cents = []
for z in zs_b:
    hit = bt.ray_cast(Vector((0, -0.5, z)), Vector((0, 1, 0)))
    if hit[0] is not None:
        cents.append(hit[0])
G.add_buttons(btn_bm, bt, cents, 0.0075, 0.0035, mat_index=0)
me = bpy.data.meshes.new("Buttons"); btn_bm.to_mesh(me); btn_bm.free()
btn = bpy.data.objects.new("Cardigan_buttons", me); bpy.context.scene.collection.objects.link(btn)
btn.data.materials.append(MB["cardigan"])
NUM["buttons"] = len(cents)

# ----------------------------------------------------------------------------- trouser waistband
tl = ordered_border(tr_ob, lambda c: c.z > D["tr_waist_z"] - 0.02)
TRM = C.flat_mat("M_waistband", C.COL["trousers"], 0.85)
WB = band("Trouser_waistband", tr_ob, tl, lambda p: Vector((0, 0, -1)), 0.035, float(A.get("wb_period", 0.01)),
          0.0012, 0.001, mat=TRM)
# v10 r2: the waistband and the trouser top poked through the cardigan (dark dashes above the hem rib)
_cov = lambda c: c.z > hem + 0.02
NUM["rest_moves"]["waistband_under_cardigan"] = push_under(WB, car, 0.004, 0.001, 0.03, _cov)
NUM["rest_moves"]["trousers_under_cardigan"] = push_under(tr_ob, car, 0.0045, 0.001, 0.03, _cov)
NUM["rest_moves"]["blouse_under_trousers2"] = push_under(bl, tr_ob, 0.002, 0.0008, 0.03,
                                                          lambda c: c.z < D["tr_waist_z"] + 0.005)

# ----------------------------------------------------------------------------- blouse neck border onto the ring
# the blouse neck border is put on the measured neck ring of the fit body: nearest neck surface + 0.9 cm
ftree = C.bvh_np(F.P, F.tris)
NECK_GAP = float(A.get("collar_gap", 0.009))


def on_ring(p, gap=NECK_GAP):
    loc, nn, fi, d = ftree.find_nearest(p, 0.08)
    if loc is None:
        return p
    nh = Vector((nn.x, nn.y, 0))
    if nh.length < 0.3:
        nh = Vector((p.x - ctr.x, p.y - ctr.y, 0))
    nh.normalize()
    q = loc + nh * gap
    q = Vector((q.x, q.y, p.z))
    for _ in range(4):                       # v10 r2: true 3D gap = `gap` (a horizontal offset alone left 2.9 cm)
        l2, n2, _, d2 = ftree.find_nearest(q, 0.08)
        if l2 is None:
            break
        dh = Vector((q.x - l2.x, q.y - l2.y, 0))
        if dh.length < 1e-5:
            dh = nh.copy()
        dh.normalize()
        q = q + dh * (gap - d2)
    return q


ctr = Vector((0, F.neck["ring_c"].y, 0))
bmb = bmesh.new(); bmb.from_mesh(bl.data)
nb_loop = max(V.boundary_loops(bmb), key=lambda lp: sum(((e.verts[0].co.z + e.verts[1].co.z) / 2) for e in lp) / len(lp))
nvs = {v for e in nb_loop for v in e.verts}
for _ in range(2):
    for v in nvs:
        v.co = on_ring(v.co)
bmb.to_mesh(bl.data); bmb.free()

# ----------------------------------------------------------------------------- blouse collar (stand + leaf)
bloop = ordered_border(bl, lambda c: c.z > L["armpit_z"] + 0.03)
B, Lb = resample(bloop, 0.006)
outer = surface_tree(car)
blt = surface_tree(bl)
# v11: symmetric collar. Columns are built on her right side (x < 0, the clean point in v10) at fixed azimuths
# and mirrored to her left. Leaf 4 cm at the back and the sides, 5.2 cm at the points; the leaf folds down
# onto the cardigan neckband / blouse (outward snap + monotone profile), then the leaf and its edges are smoothed.
rows = 9
azB = np.degrees(np.arctan2(B[:, 0] - ctr.x, -(B[:, 1] - ctr.y)))


def border_at(a):
    d = np.abs(((azB - a + 180) % 360) - 180)
    i = np.argsort(d)[:2]; w = 1.0 / (d[i] + 1e-3)
    return Vector((B[i] * w[:, None]).sum(0) / w.sum())


_cg = float(A.get("collar_cf_gap", 9))
_step = float(A.get("collar_step", 3.0))
AR = -np.arange(_cg, 180.0 + 1e-6, _step)
if abs(AR[-1]) < 180 - 1e-6:
    AR = np.append(AR, -180.0)
_LB = float(A.get("collar_leaf", 0.04)); _LP = float(A.get("collar_leaf_pt", 0.012))
COLS = []
for a_ in AR:
    a = abs(a_)
    _azr = math.radians(a_)
    r = Vector((math.sin(_azr), -math.cos(_azr), 0))
    _rc = col_r(_azr) + NECK_GAP

    def _clamp(v):                                  # v11 r4: the stand stays on the neck column (no snap to the trapezius)
        h = Vector((v.x - ctr.x, v.y - ctr.y, 0)).length
        h = min(max(h, _rc - 0.003), _rc + 0.004)
        return Vector((ctr.x, ctr.y, v.z)) + r * h

    p = _clamp(on_ring(border_at(a_)))
    leaf = _LB + _LP * max(0.0, 1 - (a - _cg) / 36.0)
    # v11 r2: a real shirt-collar stand (taller at the back) and a leaf that hangs down over it, not out
    sh = float(A.get("stand_pt", 0.014)) + (float(A.get("stand_back", 0.024)) - float(A.get("stand_pt", 0.014))) * min(1.0, max(0.0, (a - 20) / 100.0))
    s1 = _clamp(on_ring(p + Vector((0, 0, sh * 0.5))))
    top = _clamp(on_ring(p + Vector((0, 0, sh))))
    fold = top + r * 0.004 + Vector((0, 0, 0.002))
    pts = [p, s1, top, fold]
    rprev = (fold - Vector((ctr.x, ctr.y, fold.z))).length; zprev = fold.z; rfold = rprev
    for j in range(1, rows - 3):
        f = j / (rows - 4)
        _ko = float(A.get("leaf_out", 0.55)); _kd = (1 - _ko * _ko) ** 0.5
        q = fold + r * (leaf * _ko * f) - Vector((0, 0, leaf * _kd * f))
        best = None
        for tr in ((outer, blt) if a > float(A.get("collar_snap_az", 30)) else (blt,)):
            loc, nn, fi, d = tr.find_nearest(q, 0.06)
            if loc is not None:
                cand = loc + nn * 0.003
                if best is None or (cand - ctr).length_squared > (best - ctr).length_squared:
                    best = cand
        if best is not None and (best - q).length < float(A.get("snap_max", 0.010)):
            if (q - Vector((ctr.x, ctr.y, q.z))).length < (best - Vector((ctr.x, ctr.y, best.z))).length or q.z < best.z:
                q = best
        rq = (q - Vector((ctr.x, ctr.y, q.z))).length
        if rq < rprev + 0.002:                       # monotone: the leaf only goes out and down
            q = Vector((ctr.x, ctr.y, q.z)) + (q - Vector((ctr.x, ctr.y, q.z))).normalized() * (rprev + 0.002)
        if q.z > zprev - 0.002:
            q.z = zprev - 0.002
        rmax = rfold + leaf * _ko * f + float(A.get("leaf_rslack", 0.010))   # v11 r3: no wings out on the shoulders
        rq = (q - Vector((ctr.x, ctr.y, q.z))).length
        if rq > rmax:
            q = Vector((ctr.x, ctr.y, q.z)) + (q - Vector((ctr.x, ctr.y, q.z))).normalized() * rmax
        rprev = (q - Vector((ctr.x, ctr.y, q.z))).length; zprev = q.z
        pts.append(q)
    if int(a) % 15 == 0 or a == _cg:
        log("collar col a %.0f: %s" % (a, " ".join("%.1f/%.1f" % ((v - Vector((ctr.x, ctr.y, v.z))).length * 100, v.z * 100) for v in pts)))
    COLS.append(pts)
mir = lambda v: Vector((2 * ctr.x - v.x, v.y, v.z))
CV = COLS + [[mir(q) for q in c] for c in COLS[-2::-1]]       # her right point -> back -> her left point
m = len(CV)
az = np.concatenate([AR, -AR[-2::-1]])
STAND = [q for c in CV for q in c[:3]]
nr = len(CV[0])
verts = [p for col_ in CV for p in col_]
CF = []
for i in range(m - 1):
    for j in range(nr - 1):
        a, b = i * nr + j, (i + 1) * nr + j
        CF.append((a, b, b + 1, a + 1))
me = bpy.data.meshes.new("Collar"); me.from_pydata([v[:] for v in verts], [], CF); me.update()
col = bpy.data.objects.new("Blouse_collar", me); bpy.context.scene.collection.objects.link(col)
bmc = bmesh.new(); bmc.from_mesh(me)
bmc.verts.ensure_lookup_table()
for _ in range(int(A.get("collar_smooth", 8))):
    new = {}
    for v in bmc.verts:
        if v.index % nr < 4 or not v.link_edges:
            continue
        if v.is_boundary:                           # leaf edge / point edge: smooth along the edge only
            nb = [e.other_vert(v).co for e in v.link_edges if e.is_boundary]
            if len(nb) != 2:
                continue
            new[v] = v.co * 0.5 + (nb[0] + nb[1]) * 0.25
        else:
            nb = [e.other_vert(v).co for e in v.link_edges]
            new[v] = v.co * 0.5 + sum(nb, Vector()) / len(nb) * 0.5
    for v, c in new.items():
        v.co = c
# leaf stays on top of the blouse and the cardigan (3 mm)
_nlift = 0
_rft = surface_tree([b for b in BANDS if b.name.startswith("Rib_front")][0])   # v11 r6: radial lift over every layer
_TR = ((blt, 0.003), (outer, float(A.get("leaf_air", 0.0035))), (_rft, float(A.get("leaf_air", 0.0035))))


def _need_r(v):
    d = Vector((v.co.x - ctr.x, v.co.y - ctr.y, 0))
    if d.length < 1e-6:
        return 0.0
    d.normalize()
    o = v.co - d * 0.015                            # look only near the leaf: 1.5 cm inside to 1.5 cm outside
    best = 0.0
    for tr, off in _TR:
        hit = tr.ray_cast(o, d, 0.03)
        if hit[0] is not None:
            best = max(best, (hit[0] - Vector((ctr.x, ctr.y, v.co.z))).length + off)
    return best


_vl = list(bmc.verts)
for _pass in range(3):
    need = {}
    for v in _vl:
        if v.index % nr < 4:
            continue
        rn = _need_r(v)
        h = Vector((v.co.x - ctr.x, v.co.y - ctr.y, 0))
        if rn > h.length:
            need[v.index] = rn - h.length
    # spread the lift along the azimuth (neighbour columns) so the leaf stays one smooth surface
    lift = np.zeros(len(_vl))
    for k, dl in need.items():
        lift[k] = dl
    L2 = lift.reshape(m, nr)
    for _ in range(3):
        L2 = np.maximum(L2, 0.25 * np.roll(L2, 1, 0) + 0.5 * L2 + 0.25 * np.roll(L2, -1, 0))
    for v in _vl:
        dl = L2[v.index // nr, v.index % nr]
        if dl > 0 and v.index % nr >= 4:
            h = Vector((v.co.x - ctr.x, v.co.y - ctr.y, 0)).normalized()
            v.co = v.co + h * dl; _nlift += 1
for _pass in range(4):                              # v11 r10: then a normal lift (sloped shoulder tops), smoothed
    for v in _vl:
        if v.index % nr < 4:
            continue
        for tr, off in _TR:
            loc, nn, fi, d = tr.find_nearest(v.co, 0.02)
            if loc is None:
                continue
            dv = v.co - loc
            if dv.length > 1e-5 and abs(dv.normalized().dot(nn)) < 0.5:
                continue
            sd = dv.dot(nn)
            if sd < off:
                v.co = v.co + nn * (off - sd); _nlift += 1
    if _pass < 3:
        new = {}
        for v in _vl:
            if v.index % nr < 4 or not v.link_edges:
                continue
            nb = [e.other_vert(v).co for e in v.link_edges if (e.is_boundary or not v.is_boundary)]
            if v.is_boundary and len(nb) != 2:
                continue
            new[v] = v.co * 0.6 + sum(nb, Vector()) / len(nb) * 0.4
        for v, c in new.items():
            v.co = c
log("collar leaf lifted over blouse / cardigan: %d" % _nlift)
G.add_rim(bmc, 0.003, 0.0012)
bmc.to_mesh(me); bmc.free()
col.data.materials.append(C.flat_mat("M_collar", C.COL["blouse"]))
for p in me.polygons:
    p.use_smooth = True
log("collar: %d faces, neck loop %.1f cm, %d columns (symmetric)" % (len(me.polygons), Lb * 100, m))
m_col = m
log("collar: %d faces, neck loop %.1f cm, %d azimuths" % (len(me.polygons), Lb * 100, m))

# ----------------------------------------------------------------------------- blouse: trim the fully hidden parts
ct = surface_tree(car)
cbm = bmesh.new(); cbm.from_mesh(car.data)
cb_pts = [v.co.copy() for v in cbm.verts if v.is_boundary]
cbm.free()
kdb = KDTree(len(cb_pts))
for i, p in enumerate(cb_pts):
    kdb.insert(p, i)
kdb.balance()


def hidden(v):
    p = v.co
    if near_wr(p, float(A.get("wr_keep", 0.14))) or p.z > D["zB"] - 0.02 and abs(p.x) < float(A.get("v_keep_x", 0.10)) and p.y < ctr.y:
        return False
    loc, nn, fi, d = ct.find_nearest(p, 0.025)
    if loc is None:
        return False
    # r6: away from the cardigan borders the closed cardigan covers the blouse; also drop blouse verts that
    # poke through it there (the armpit / bust specks), not only the ones already under it
    if (p - loc).dot(nn) > -0.001 and not A.get("trim_all", "1") == "1":
        return False
    return kdb.find(p)[2] > 0.04


bmb = bmesh.new(); bmb.from_mesh(bl.data)
kill = [f for f in bmb.faces if all(hidden(v) for v in f.verts)]
nf0 = len(bmb.faces)
bmesh.ops.delete(bmb, geom=kill, context='FACES')
bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
bmb.to_mesh(bl.data); bmb.free()
NUM["blouse_trim"] = {"faces_before": nf0, "faces_removed": len(kill)}
# v11: no blouse on the shoulders. Above the armpit and away from the V, keep only a strip at the neck border
# (under the collar leaf and the cardigan neckband).
_SK = float(A.get("bl_neck_keep", 0.026))


def on_shoulder(p):
    if p.z < L["armpit_z"] + 0.02:
        return False
    a = math.atan2(p.x - ctr.x, -(p.y - ctr.y))
    if abs(math.degrees(a)) < float(A.get("bl_keep_az", 58)):
        return False
    return math.hypot(p.x - ctr.x, p.y - ctr.y) > col_r(a) + _SK


bmb = bmesh.new(); bmb.from_mesh(bl.data)
kill = [f for f in bmb.faces if any(on_shoulder(v.co) for v in f.verts)]
bmesh.ops.delete(bmb, geom=kill, context='FACES')
bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
bmb.to_mesh(bl.data); bmb.free()
NUM["blouse_trim"]["shoulder_faces_removed"] = len(kill)
log("blouse shoulder trim: %d faces" % len(kill))
log("blouse trim: %d of %d faces hidden under the cardigan removed" % (len(kill), nf0))
# ----------------------------------------------------------------------------- thickness rims
for k, w, d in (("cardigan", 0.005, 0.003), ("trousers", 0.004, 0.0012), ("blouse", 0.003, 0.0006)):
    ob = GAR[k]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    G.add_rim(bm, w, d)
    bm.to_mesh(ob.data); bm.free()

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v11_finish%s.blend" % SFX))
log("details done %.1fs" % (time.time() - t0))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finish_v11_part2.py")).read())
