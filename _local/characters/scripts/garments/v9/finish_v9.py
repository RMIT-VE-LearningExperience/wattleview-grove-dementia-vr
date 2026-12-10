"""v9 stage 2: details on the draped garments, UVs, skin, checks, renders, contact sheet, numbers, export.
blender -b --factory-startup -P finish_v9.py -- --body <MariaElder_body.fbx> [--export] [--norender]
Reads garments/v9/v9_drape.blend (from drape_v9.py)."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import v8common as C
C.OUT = os.path.join(C.CHAR, "garments", "v9")
C.EXP = os.path.join(C.CHAR, "export", "garments", "v9")
import v8shape as S
import v8garm as G
import v9lib as V
import gen9 as N
from v8shape import TRUNK, ARM, LEG
from v8common import log

A = C.args()
BODY = A.get("body", C.DEFAULT_BODY)
OUT, EXP = C.OUT, C.EXP
LOOK = os.path.join(OUT, "renders"); os.makedirs(LOOK, exist_ok=True)
NUM = {"units": "cm unless named", "body": BODY}

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
F.N = S.vertex_normals(F.P, F.tris)
L = S.measure(F, arm)
D = G.design(F, L)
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

src = os.path.join(OUT, "v9_drape.blend")
with bpy.data.libraries.load(src) as (dfrom, dto):
    dto.objects = [n for n in dfrom.objects if n in ("Trousers", "Blouse", "Cardigan", "FoundationProxy0", "FoundationProxy1")]
GAR = {}
for o in dto.objects:
    bpy.context.scene.collection.objects.link(o)
    if o.name.startswith("Foundation"):
        o.hide_render = True
    else:
        GAR[o.name.lower()] = o
proxies = [o for o in dto.objects if o.name.startswith("Foundation")]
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


def band(name, ob, loop, inward_fn, width, ribs_period, depth, lift, closed=True, step=0.008, rows=4, mat=None):
    """Rib band: a strip that follows `loop` on the surface of `ob`, from the border inward by `width`,
    lifted `lift` off the surface, corrugated across (wales of `ribs_period`), closed with an inner face and a
    rolled outer edge (thickness `depth`). Returns the object."""
    tree = surface_tree(ob)
    Pl, Ltot = resample(loop, step, closed)
    n = len(Pl)
    sub = max(4, int(round(step / (ribs_period / 4))))          # 4 verts per wale across the loop direction
    # finer sampling along the loop for the wales
    Pf, _ = resample([Vector(p) for p in Pl], ribs_period / 4, closed)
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
    verts, faces = [], []
    # outer face with wales: height = lift + depth*0.5*(1+cos)
    m = nf
    for j, R in enumerate(rowsP):
        for i, (loc, nn) in enumerate(R):
            ph = 2 * math.pi * i / 4.0
            h = lift + depth * (0.55 + 0.45 * math.cos(ph))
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
            uvl.data[li].uv = ((k % m) * ribs_period / 4, (k // m) * width / rows)
    log("band %s: loop %.1f cm, %d x %d, faces %d" % (name, Ltot * 100, m, rows, len(me.polygons)))
    return o


def trim_under(ob, dist_fn, keep):
    """Delete garment faces that a band covers (all verts with dist_fn < keep)."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    kill = [f for f in bm.faces if all(dist_fn(v) < keep for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data); bm.free()


# ----------------------------------------------------------------------------- rest-pose clean up
t0 = time.time()
under = []
for k in ("trousers", "blouse", "cardigan"):
    ob = GAR[k]
    tree = V.col_tree(F, proxies, under)
    n = resolve_rest(ob, tree, 0.0025 if not under else 0.002)
    log("rest resolve %s: %d verts moved" % (k, n))
    under.append(ob)

# ----------------------------------------------------------------------------- cardigan bands + buttons
car = GAR["cardigan"]
hem = D["hem_z"]
inward_up = lambda p: Vector((0, 0, 1))


def cuff_in(s):
    u = (wr[s] - V.arm_chain(L, s)[1]).normalized()
    return lambda p: -u


hem_loop = ordered_border(car, lambda c: c.z < hem + 0.08 and not near_wr(c))   # the sim lifts the hem (blouson)
BANDS = []
BANDS.append(band("Rib_hem", car, hem_loop, inward_up, 0.04, 0.009, 0.0022, 0.0012))
for s in "lr":
    lp = ordered_border(car, lambda c, s=s: (c - wr[s]).length < 0.1)
    BANDS.append(band("Rib_cuff_" + s, car, lp, cuff_in(s), 0.05, 0.008, 0.002, 0.0012))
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


BANDS.append(band("Rib_front", car, [Vector(p) for p in nl], into_garment_from_neck, 0.025, 0.008, 0.002, 0.0012,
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
BANDS.append(band("Rib_placket", car, sp, lambda p: Vector((1, 0, 0)), 0.025, 0.008, 0.002, 0.0015, closed=False))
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

# ----------------------------------------------------------------------------- blouse collar
bl = GAR["blouse"]
bloop = ordered_border(bl, lambda c: c.z > L["armpit_z"] + 0.03)
B, Lb = resample(bloop, 0.006)
ctr = Vector((0, F.neck["ring_c"].y, 0))
outer = surface_tree(car)
blt = surface_tree(bl)
rows = 9
CV, CF = [], []
m = len(B)
az = np.degrees(np.arctan2(B[:, 0], -(B[:, 1] - ctr.y)))
for i in range(m):
    p = Vector(B[i])
    r = Vector((p.x - ctr.x, p.y - ctr.y, 0)).normalized()
    a = abs(az[i])
    leaf = 0.05 + 0.012 * max(0.0, (a - 150) / 30.0) * 0 + 0.012 * max(0.0, 1 - a / 40.0)   # 5 cm, 6.2 at the points
    gap = a > 177                                        # centre-front gap
    top = p + Vector((0, 0, 0.013)) + r * 0.003
    pts = [p, p + Vector((0, 0, 0.007)), top]
    for j in range(1, rows - 2):
        f = j / (rows - 3)
        q = top + r * (0.012 * f + leaf * 0.7 * f) - Vector((0, 0, leaf * 0.75 * f))
        best = None
        for tr in (outer, blt):
            loc, nn, fi, d = tr.find_nearest(q, 0.06)
            if loc is not None:
                cand = loc + nn * 0.003
                if best is None or (cand - ctr).length_squared > (best - ctr).length_squared:
                    best = cand
        if best is not None:
            qq = q.copy()
            if (qq - Vector((ctr.x, ctr.y, qq.z))).length < (best - Vector((ctr.x, ctr.y, best.z))).length or qq.z < best.z:
                qq = best
            q = qq
        pts.append(q)
    CV.append(pts)
nr = len(CV[0])
verts = [p for col in CV for p in col]
for i in range(m):
    if abs(az[i]) > 176 and abs(az[(i + 1) % m]) > 176:
        continue
    if az[i] * az[(i + 1) % m] < 0 and abs(az[i]) > 90:
        continue
    for j in range(nr - 1):
        a, b = i * nr + j, ((i + 1) % m) * nr + j
        CF.append((a, b, b + 1, a + 1))
me = bpy.data.meshes.new("Collar"); me.from_pydata([v[:] for v in verts], [], CF); me.update()
col = bpy.data.objects.new("Blouse_collar", me); bpy.context.scene.collection.objects.link(col)
bmc = bmesh.new(); bmc.from_mesh(me)
for _ in range(4):
    for v in bmc.verts:
        if v.is_boundary:
            continue
        nb = [e.other_vert(v).co for e in v.link_edges]
        v.co = v.co * 0.5 + sum(nb, Vector()) / len(nb) * 0.5
G.add_rim(bmc, 0.003, 0.0015)
bmc.to_mesh(me); bmc.free()
col.data.materials.append(C.flat_mat("M_collar", C.COL["blouse"]))
for p in me.polygons:
    p.use_smooth = True
log("collar: %d faces, neck loop %.1f cm" % (len(me.polygons), Lb * 100))

# ----------------------------------------------------------------------------- thickness rims
for k, w, d in (("cardigan", 0.005, 0.003), ("trousers", 0.004, 0.0012), ("blouse", 0.003, 0.0006)):
    ob = GAR[k]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    G.add_rim(bm, w, d)
    bm.to_mesh(ob.data); bm.free()

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "v9_finish.blend"))
log("details done %.1fs" % (time.time() - t0))
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finish_v9_part2.py")).read())
