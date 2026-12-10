"""Round 3g: full-front blouse (make_blouse_3g.py) skinned into the 3f set. Cardigan / trousers 3f unchanged.
(was: Round 3f: shoulders (3e kept), sleeve taper, side ease, blouse never under the cardigan pull,
collar fitted to a neck stand-in (fit only, not exported). Writes *_3f.fbx only.
Run: blender -b -P r3f_fit.py   (needs garments/Maria/_work/Maria_skinned.blend from skin_garments.py)
"""
import bpy, bmesh, os, math, time
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))
GDIR = os.path.join(CHAR, "garments", "Maria")
EXP = os.path.join(CHAR, "export", "garments")
DRAFT = os.path.join(CHAR, "drafts", "garments")
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))
sc = bpy.context.scene


def log(*a):
    print("[3h]", *a, flush=True)


arm = bpy.data.objects["root"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car = bpy.data.objects["Maria_Cardigan"]
bpy.data.objects.remove(bpy.data.objects["Maria_Blouse"], do_unlink=True)
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()


def bh(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


def wtree(o):
    m = o.matrix_world
    return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])



from mathutils import Matrix
for m in list(bpy.data.materials):          # free the slot names: the loaded blouse keeps M_Maria_Blouse
    if m.name in ("M_Maria_Blouse", "M_Blouse_Button"):
        m.name = m.name + "_3f"
with bpy.data.libraries.load(os.path.join(GDIR, "Maria_Blouse3h.blend"), link=False) as (src, dst):
    dst.objects = [n for n in src.objects if n.startswith("Maria_Blouse")][:1]
blo = dst.objects[0]
sc.collection.objects.link(blo)
for m in list(blo.modifiers):
    blo.modifiers.remove(m)
blo.data.transform(blo.matrix_world); blo.matrix_world = Matrix.Identity(4)
blo.name = "Maria_Blouse"; blo.data.name = "Maria_Blouse"
log("blouse 3g loaded: verts %d faces %d mats %s" % (len(blo.data.vertices), len(blo.data.polygons),
    [m.name for m in blo.data.materials if m]))
tbody = wtree(body)
tcar = wtree(car)
tro = bpy.data.objects.get("Maria_Trousers")
cmw = car.matrix_world
mhem = min((cmw @ v.co).z for v in car.data.vertices)
ztop = max((body.matrix_world @ v.co).z for v in body.data.vertices)

# --- 3h: lower front / side region LF (below button 3, torso only) rebuilt by one smooth offset field ----
bslot = [i for i, m in enumerate(blo.data.materials) if m and m.name.startswith("M_Blouse_Button")]
BTN = set()
for poly in blo.data.polygons:
    if poly.material_index in bslot:
        BTN.update(poly.vertices)
bz = sorted({round(blo.data.vertices[i].co.z, 3) for i in BTN}, reverse=True)
cl = []
for z in bz:
    if cl and cl[-1][-1] - z < 0.02:
        cl[-1].append(z)
    else:
        cl.append([z])
BZ = [sum(c) / len(c) for c in cl]
log("button heights (top down):", [round(z, 3) for z in BZ])
ZB3 = BZ[2] + 0.015 if len(BZ) >= 3 else BZ[-1] + 0.015
YC0 = sum((body.matrix_world @ v.co).y for v in body.data.vertices if 0.92 < (body.matrix_world @ v.co).z < 1.10) / max(1, sum(1 for v in body.data.vertices if 0.92 < (body.matrix_world @ v.co).z < 1.10))
LF = {v.index for v in blo.data.vertices if v.co.z < -1.0 and   # 3h try 3: LF rebuild off (new shell from make_blouse_3h)
       abs(v.co.x) < 0.19 and v.co.y < YC0 + 0.03}
log("lower front region: z < %.3f, verts %d" % (ZB3, len(LF)))

# --- step A (skin_garments): blouse at the rib hem pulled 7 mm inside the cardigan ----------------------
moved = 0
for v in blo.data.vertices:
    p = v.co
    if p.z > mhem + 0.09 or v.index in LF:
        continue
    # 3g: only where the cardigan really covers the vert (outward ray from the body hits it). In the front
    # opening step A pulled the blouse behind the trouser waist -> the dark belly hole of 3g try 1.
    lb, nb, tb_, db = tbody.find_nearest(p)
    if db is None or db < 1e-6 or tcar.ray_cast(lb + (p - lb) / db * 0.0005, (p - lb) / db, 0.12)[0] is None:
        continue
    loc, n, fi, d = tcar.find_nearest(p)
    if loc is None or d > 0.04:
        continue
    if n.dot(Vector((loc.x, loc.y, 0))) < 0:
        n = -n
    if (p - loc).dot(n) > -0.005:
        v.co = loc - n * 0.007; moved += 1
log("step A: blouse verts pulled inside the cardigan hem:", moved)

# --- inward offset: the cardigan stays at least 5 mm over the blouse (ray from the body) ----------------
CLR, BFLOOR = 0.005, 0.0015   # 3g try 4 (6 mm) did not close the belly hole and opened the back neck
ttro = wtree(tro) if tro else None
band = blo.data.attributes.get("band")
COL = set()
if band is not None:
    for poly in blo.data.polygons:
        if band.data[poly.index].value == 1.0:
            COL.update(poly.vertices)
log("collar verts (band 1):", len(COL))
inw, nohit = 0, 0
NOHIT = set()
DISP = {}
for v in blo.data.vertices:
    p = v.co
    if v.index in COL or v.index in LF:   # collar: collar pull below; LF: 3h field below
        continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    dirv = (p - loc) / d
    hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, 0.12)
    if hc[0] is None:
        nohit += 1; NOHIT.add(v.index); continue
    fl = BFLOOR
    if ttro is not None:
        q = ttro.find_nearest(p)
        if q[0] is not None and q[3] < 0.03:
            fl = max(fl, tbody.find_nearest(q[0])[3] + 0.0015)   # blouse over the trouser waist
    lim = max(hc[3] - CLR, fl)
    if d > lim:
        DISP[v.index] = dirv * (lim - d); inw += 1
# 3g try 2: the move is smoothed in space (r 3 cm, two passes; verts with no cardigan over them move 0), so
# the edge between moved and not-moved blouse in the front opening is a slope, not a step (try 1 tore there)
from mathutils.kdtree import KDTree
BP = [v.co.copy() for v in blo.data.vertices]
kdb = KDTree(len(BP))
for i, q in enumerate(BP):
    kdb.insert(q, i)
kdb.balance()
def smooth_d(vals, r):
    out = {}
    for i, q in enumerate(BP):
        if i in COL:
            continue
        acc, ws = Vector(), 0.0
        for co, j, dist in kdb.find_range(q, r):
            if j in COL:
                continue
            f = 1.0 - dist / r
            acc += vals.get(j, Vector()) * f; ws += f
        if ws and acc.length > 1e-6:
            out[i] = acc / ws
    return out
SM = smooth_d(smooth_d(DISP, 0.03), 0.03)
for i, dv in SM.items():
    if i in LF:
        continue
    dv2 = DISP.get(i)
    if dv2 is not None and dv2.length > dv.length:      # covered verts keep at least their own move
        dv = dv2
    blo.data.vertices[i].co = BP[i] + dv
blo.data.update()
log("blouse verts set >= 5 mm under the cardigan: %d (no cardigan over: %d)" % (inw, nohit))


# 3g try 3: the dark belly hole is the TROUSER waist coming out through the blouse (z up to ~0.98).
# Every blouse vert near the trousers sits at least 2.5 mm over them (along the body normal direction).
tout = 0
LIFT = {}
if ttro is not None:
    for v in blo.data.vertices:
        if v.index in COL or v.index in LF:
            continue
        p = v.co
        q = ttro.find_nearest(p)
        if q[0] is None or q[3] > 0.04:
            continue
        loc, n, ti, d = tbody.find_nearest(p)
        if d is None or d < 1e-6:
            continue
        dirv = (p - loc) / d
        ht = ttro.ray_cast(loc + dirv * 0.0005, dirv, 0.06)
        if ht[0] is None:
            continue
        need = ht[3] + 0.0025
        if d < need:
            LIFT[v.index] = dirv * (need - d); tout += 1
    # 3h: the lift is smoothed (r 4 cm, two passes) so the trouser waist top edge gives a slope, not a ledge
    SL = smooth_d(smooth_d(LIFT, 0.04), 0.04)
    for i, dv in SL.items():
        if i in LF:
            continue
        o_ = LIFT.get(i)
        if o_ is not None and o_.length > dv.length:
            dv = o_
        blo.data.vertices[i].co = blo.data.vertices[i].co + dv
    blo.data.update()
log("blouse verts lifted over the trouser waist:", tout)

# --- 3h: LF rebuild. The 3g source shell itself is crumpled at the lower belly and torn at the hem (raw render
# _diag3h_raw_front.png). Every LF vert is placed again on one smooth envelope R(theta, z) around the torso:
# outer hit of body and trousers + 8 mm, then a drape rule (below the bust the radius drops at most 4 mm per
# cm, so the cloth hangs over the belly and never follows its dents), then a blur. Hem: no vert below the hem
# line. Buttons / hem fold keep their small offset to the local shell. Top 4 cm blended to the kept upper part.
import statistics
bwv = [body.matrix_world @ v.co for v in body.data.vertices]
YC = statistics.mean(p.y for p in bwv if 0.92 < p.z < 1.10 and abs(p.x) < 0.17)
bandH = blo.data.attributes.get("band")
hz = [blo.data.vertices[i].co.z for poly in blo.data.polygons if bandH is not None and bandH.data[poly.index].value == 2.0
      for i in poly.vertices if blo.data.vertices[i].co.y < YC]
HEMZ = statistics.median(hz) if hz else min(blo.data.vertices[i].co.z for i in LF)
NT, DZ = 72, 0.01
Z0 = HEMZ - 0.03
NZ = int((ZB3 + 0.06 - Z0) / DZ) + 1
def th_of(p):
    return math.atan2(p.y - YC, p.x)
RG = [[0.0] * NT for _ in range(NZ)]
for iz in range(NZ):
    z = Z0 + iz * DZ
    for it_ in range(NT):
        t = -math.pi + (it_ + 0.5) * 2 * math.pi / NT
        dv = Vector((math.cos(t), math.sin(t), 0))
        o = Vector((0, YC, z)) + dv * 0.24
        best = 0.0
        for tr in (tbody, ttro):
            if tr is None:
                continue
            h = tr.ray_cast(o, -dv, 0.24)
            if h[0] is not None:
                best = max(best, 0.24 - h[3])
        RG[iz][it_] = best + 0.008 if best > 0 else 0.0
for it_ in range(NT):                                    # drape, top down
    for iz in range(NZ - 2, -1, -1):
        RG[iz][it_] = max(RG[iz][it_], RG[iz + 1][it_] - 0.004)
for _ in range(2):                                       # blur
    RG = [[(RG[iz][it_] * 4 + RG[iz][(it_ - 1) % NT] + RG[iz][(it_ + 1) % NT]
            + RG[max(iz - 1, 0)][it_] + RG[min(iz + 1, NZ - 1)][it_]) / 8 for it_ in range(NT)] for iz in range(NZ)]
def R_at(p):
    fz = min(max((p.z - Z0) / DZ, 0), NZ - 1.001); iz = int(fz); a = fz - iz
    ft = (th_of(p) + math.pi) / (2 * math.pi) * NT - 0.5; i0 = int(math.floor(ft)); b = ft - i0
    g = lambda zz, tt: RG[zz][tt % NT]
    return ((g(iz, i0) * (1 - b) + g(iz, i0 + 1) * b) * (1 - a) + (g(iz + 1, i0) * (1 - b) + g(iz + 1, i0 + 1) * b) * a)
LFl = sorted(LF)
P0 = {i: blo.data.vertices[i].co.copy() for i in LFl}
def rad(p):
    return Vector((p.x, p.y - YC, 0)).length
kds = KDTree(len(LFl))
SHl = [i for i in LFl if i not in BTN]
for k_, i in enumerate(SHl):
    kds.insert(P0[i], k_)
kds.balance()
moved = 0
for i in LFl:
    p = P0[i]
    nb = [rad(P0[SHl[j]]) for co, j, dd in kds.find_range(p, 0.015)]
    rloc = statistics.median(nb) if nb else rad(p)
    off = max(-0.003, min(0.006, rad(p) - rloc))
    R = R_at(p)
    if R <= 0:
        continue
    dv = Vector((p.x, p.y - YC, 0)).normalized()
    q = Vector((0, YC, max(p.z, HEMZ - 0.003))) + dv * (R + off)
    # where the cardigan covers: stay 5 mm under it (but >= 2 mm over the body)
    loc, n, ti, d = tbody.find_nearest(q)
    if d is not None and d > 1e-6:
        dirv = (q - loc) / d
        hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, 0.12)
        if hc[0] is not None and d > hc[3] - CLR:
            q = loc + dirv * max(hc[3] - CLR, 0.002)
    w = min(1.0, max(0.0, (ZB3 - p.z) / 0.04))
    blo.data.vertices[i].co = p.lerp(q, w); moved += 1
blo.data.update()
cmin = min((tbody.find_nearest(blo.data.vertices[i].co)[3] for i in SHl), default=0)
log("LF rebuilt: verts %d, YC %.3f, hem z %.3f, min body clearance A-pose %.1f mm" % (moved, YC, HEMZ, cmin * 1000))
hc_ = 0
for v in blo.data.vertices:            # 3h: hem spikes -> clamped to the hem line
    if v.co.z < HEMZ - 0.002:
        v.co.z = HEMZ - 0.002; hc_ += 1
blo.data.update()
log("hem clamp verts", hc_)

# back yoke above the cardigan back neck: no cardigan over it and it is not collar -> delete those faces
bmb = bmesh.new(); bmb.from_mesh(blo.data); bmb.verts.ensure_lookup_table()
dead = [f for f in bmb.faces if all(v.index in NOHIT for v in f.verts) and f.calc_center_median().y > 0.0]
bmesh.ops.delete(bmb, geom=dead, context='FACES')
bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
bmb.to_mesh(blo.data); bmb.free(); blo.data.update()
log("back faces with no cardigan over them deleted:", len(dead))
# --- collar on a neck stand-in -----------------------------------------------------------------------
ztop = max((body.matrix_world @ v.co).z for v in body.data.vertices)
N0, HD = bh("neck_01"), bh("head")
axis = (HD - N0).normalized()
R = 0.054
log("body top z %.3f, neck_01 z %.3f, head z %.3f, axis %s" % (ztop, N0.z, HD.z, tuple(round(a, 3) for a in axis)))


def radial(p):
    t = (p - N0).dot(axis)
    c = N0 + axis * t
    rv = p - c
    rv = rv - axis * rv.dot(axis)
    return rv.length, rv.normalized() if rv.length > 1e-6 else Vector((0, 1, 0)), t


def ang(rv):
    return math.atan2(rv.x, rv.y)          # 0 = back (+y), +-pi = front


NB = 36
bm_ = blo.matrix_world
rmin = [None] * NB
for v in blo.data.vertices:
    p = bm_ @ v.co
    if p.z < ztop - 0.005:
        continue
    r, rv, t = radial(p)
    b = int((ang(rv) + math.pi) / (2 * math.pi) * NB) % NB
    if rmin[b] is None or r < rmin[b]:
        rmin[b] = r
log("collar stand radius by bin (mm):", [None if x is None else round(x * 1000) for x in rmin])
bs = []
for b in range(NB):
    a = -math.pi + (b + 0.5) * 2 * math.pi / NB
    wfront = min(1.0, max(0.0, (math.radians(140) - abs(a)) / math.radians(25)))   # no pull at the front opening
    bs.append(max(0.0, (rmin[b] or 0) - (R + 0.005)) * wfront if rmin[b] else 0.0)
bs = [(bs[(b - 1) % NB] + 2 * bs[b] + bs[(b + 1) % NB]) / 4 for b in range(NB)]
log("collar pull by bin (mm):", [round(x * 1000) for x in bs])


def collar_pull(o, zlo):
    m = o.matrix_world; mi = m.inverted(); k = 0
    for v in o.data.vertices:
        p = m @ v.co
        if p.z < zlo:
            continue
        r, rv, t = radial(p)
        fb = (ang(rv) + math.pi) / (2 * math.pi) * NB - 0.5
        b0 = int(math.floor(fb)) % NB; fr = fb - math.floor(fb)
        s = bs[b0] * (1 - fr) + bs[(b0 + 1) % NB] * fr
        wz = min(1.0, (p.z - zlo) / 0.04)
        if s * wz > 1e-5:
            v.co = mi @ (p - rv * s * wz); k += 1
    o.data.update()
    return k


log("collar pull: blouse %d verts (cardigan 3f kept)" % collar_pull(blo, ztop - 0.07))


# --- neckline right: blouse verts below the collar stand that sit outside the cardigan go 3 mm inside ----
tcar = wtree(car); bm_ = blo.matrix_world; bmi_ = bm_.inverted()
poke = fixed = 0
for v in blo.data.vertices:
    p = bm_ @ v.co
    if p.z > ztop - 0.005:
        continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    dirv = (p - loc) / d
    hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, d)
    if hc[0] is not None and hc[3] < d - 0.001:
        poke += 1
        if hc[3] > 0.004:
            v.co = bmi_ @ (loc + dirv * (hc[3] - 0.003)); fixed += 1
blo.data.update()
log("rest pose: blouse verts outside the cardigan %d, pushed inside %d" % (poke, fixed))

# --- weight transfer (skin_garments.py method) -------------------------------------------------------
bme = body.data; bme.calc_loop_triangles(); bwm = body.matrix_world
bverts = [bwm @ v.co for v in bme.vertices]
btris = [tuple(t.vertices) for t in bme.loop_triangles]
btree = BVHTree.FromPolygons(bverts, btris)
bw_list = [{ge.group: ge.weight for ge in v.groups if ge.weight > 0} for v in bme.vertices]
gname = {vg.index: vg.name for vg in body.vertex_groups}
blo.vertex_groups.clear()
for n_ in [vg.name for vg in body.vertex_groups]:
    blo.vertex_groups.new(name=n_)
for v in blo.data.vertices:
    p = v.co
    loc, nrm, ti, dist = btree.find_nearest(p)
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
        if w > 0:
            blo.vertex_groups[gname[gi]].add([v.index], w, 'REPLACE')
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = blo; blo.select_set(True)
bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
used = {ge.group for v in blo.data.vertices for ge in v.groups if ge.weight > 0}
for nm in [vg.name for vg in blo.vertex_groups if vg.index not in used]:
    blo.vertex_groups.remove(blo.vertex_groups[nm])
log("blouse groups", len(blo.vertex_groups), "unweighted verts", sum(1 for v in blo.data.vertices if not v.groups))
blo.parent = arm; blo.matrix_parent_inverse = arm.matrix_world.inverted()
am = blo.modifiers.new("Armature", 'ARMATURE'); am.object = arm

# --- 3h: back neck. In the rounded pose find the non-collar back yoke verts that come out of the cardigan
# (or sit within 2 mm under it); delete their faces plus one ring. The collar is kept.
RND = [("spine_03", (1, 0, 0), 5), ("spine_04", (1, 0, 0), 5), ("spine_05", (1, 0, 0), 5),
       ("clavicle_l", (0, 1, 0), 5), ("clavicle_r", (0, 1, 0), -5),
       ("clavicle_l", (0, 0, 1), -6), ("clavicle_r", (0, 0, 1), 6),
       ("upperarm_l", (0, 1, 0), 20), ("upperarm_r", (0, 1, 0), -20)]
for b_, ax_, d_ in RND:
    pb = arm.pose.bones[b_]; prev = pb.rotation_quaternion.copy(); rest = pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion = rest.inverted() @ Quaternion(Vector(ax_), math.radians(d_)) @ rest @ prev
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
eb, ec, ebd = blo.evaluated_get(dg), car.evaluated_get(dg), body.evaluated_get(dg)
mb, mc, mbd = eb.to_mesh(), ec.to_mesh(), ebd.to_mesh()
tcp = BVHTree.FromPolygons([car.matrix_world @ v.co for v in mc.vertices], [tuple(p.vertices) for p in mc.polygons])
tbp = BVHTree.FromPolygons([body.matrix_world @ v.co for v in mbd.vertices], [tuple(p.vertices) for p in mbd.polygons])
colv = set()
bnd = blo.data.attributes.get("band")
if bnd is not None:
    for poly in blo.data.polygons:
        if bnd.data[poly.index].value == 1.0:
            colv.update(poly.vertices)
BAD = set()
for v in blo.data.vertices:
    if v.index in colv or v.co.y < 0.0 or v.co.z < ztop - 0.16:
        continue
    p = blo.matrix_world @ mb.vertices[v.index].co
    loc, n, ti, d = tbp.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    dirv = (p - loc) / d
    hc = tcp.ray_cast(loc + dirv * 0.0005, dirv, 0.12)
    if hc[0] is None or hc[3] < d + 0.002:
        BAD.add(v.index)
eb.to_mesh_clear(); ec.to_mesh_clear(); ebd.to_mesh_clear()
for pb in arm.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
tbr = wtree(body); mvd = 0
for i in BAD:                      # 3h: no holes; the yoke verts that come out go down onto the body (+1.5 mm)
    p = blo.data.vertices[i].co
    loc, n, ti, d = tbr.find_nearest(p)
    if d is not None and d > 0.0015:
        blo.data.vertices[i].co = loc + (p - loc) / d * 0.0015; mvd += 1
blo.data.update()
log("back neck: verts out of the cardigan in the rounded pose %d, moved onto the body %d" % (len(BAD), mvd))

bpy.ops.object.select_all(action='DESELECT')
arm.select_set(True); blo.select_set(True); bpy.context.view_layer.objects.active = arm
bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, "Maria_Blouse_skinned_3h.fbx"), use_selection=True,
                         object_types={'ARMATURE', 'MESH'},
                         apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                         add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                         mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                         primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
log("exported Maria_Blouse_skinned_3h.fbx tris", sum(len(p.vertices) - 2 for p in blo.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3h.blend"))


def posed_check():
    """blouse verts outside, or within 5 mm under, the cardigan in the rounded pose (below the collar)"""
    dg = bpy.context.evaluated_depsgraph_get()
    eb, ec, ebd = blo.evaluated_get(dg), car.evaluated_get(dg), body.evaluated_get(dg)
    mb, mc, mbd = eb.to_mesh(), ec.to_mesh(), ebd.to_mesh()
    T = lambda o, me: BVHTree.FromPolygons([o.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    tc_, tb_ = T(car, mc), T(body, mbd)
    zt = max((body.matrix_world @ v.co).z for v in mbd.vertices)
    out = near = 0
    for v in mb.vertices:
        p = blo.matrix_world @ v.co
        if p.z > zt - 0.07:
            continue
        loc, n, ti, d = tb_.find_nearest(p)
        if d is None or d < 1e-6:
            continue
        dirv = (p - loc) / d
        hc = tc_.ray_cast(loc + dirv * 0.0005, dirv, 0.12)
        if hc[0] is None:
            continue
        if hc[3] < d:
            out += 1
        elif hc[3] < d + 0.005:
            near += 1
    log("rounded pose: blouse verts outside the cardigan %d, under 5 mm %d" % (out, near))
    tt_ = None
    if tro is not None:
        et = tro.evaluated_get(dg); mt = et.to_mesh(); tt_ = T(tro, mt)
    lowb = lowt = 0; cm = 1.0
    for v in mb.vertices:
        p = blo.matrix_world @ v.co
        if p.z > ZB3 or p.y > 0.0 or abs(p.x) > 0.19:
            continue
        loc, n, ti, d = tb_.find_nearest(p)
        if d is None or d < 1e-6:
            continue
        cm = min(cm, d)
        if d < 0.006:
            lowb += 1
        if tt_ is not None:
            dirv = (p - loc) / d
            ht = tt_.ray_cast(loc + dirv * 0.0005, dirv, 0.06)
            if ht[0] is not None and d < ht[3] + 0.006:
                lowt += 1
    log("rounded pose lower front: verts < 6 mm over body %d, < 6 mm over trousers %d, min body %.1f mm" % (lowb, lowt, cm * 1000))
    if tt_ is not None:
        et.to_mesh_clear()
    eb.to_mesh_clear(); ec.to_mesh_clear(); ebd.to_mesh_clear()


# --- neck stand-in for the renders only (after the export) ------------------------------------------
bmn = bmesh.new()
bmesh.ops.create_cone(bmn, cap_ends=True, segments=32, radius1=R, radius2=R * 0.95, depth=1.0)
me = bpy.data.meshes.new("NeckStandIn"); bmn.to_mesh(me); bmn.free()
neck = bpy.data.objects.new("NeckStandIn", me); sc.collection.objects.link(neck)
base = N0 - axis * (N0.z - (ztop - 0.03)) / max(axis.z, 0.3)
L = (HD - base).length
neck.scale = (1, 1, L)
neck.rotation_mode = 'QUATERNION'; neck.rotation_quaternion = axis.to_track_quat('Z', 'Y')
neck.location = (base + HD) / 2
neck.parent = arm; neck.parent_type = 'BONE'; neck.parent_bone = "neck_01"
neck.matrix_parent_inverse = (arm.matrix_world @ arm.pose.bones["neck_01"].matrix).inverted()

# --- renders ---------------------------------------------------------------------------------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.46
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.185, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
sc.world = w
for nm, loc, e in (("Key", (-1.6, -2.4, 2.3), 230), ("Fill", (2.2, -1.8, 1.4), 80), ("Rim", (0.6, 2.6, 2.4), 150),
                   ("Back", (-0.8, 2.4, 1.6), 90)):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = e; ld.size = 1.6
    lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
bmat = bpy.data.materials.new("BodyGrey"); bmat.use_nodes = True
bmat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
for o in (body, neck):
    o.data.materials.clear(); o.data.materials.append(bmat)
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam


def reset():
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)


ROUND = [("spine_03", (1, 0, 0), 5), ("spine_04", (1, 0, 0), 5), ("spine_05", (1, 0, 0), 5),
         ("clavicle_l", (0, 1, 0), 5), ("clavicle_r", (0, 1, 0), -5),
         ("clavicle_l", (0, 0, 1), -6), ("clavicle_r", (0, 0, 1), 6),
         ("upperarm_l", (0, 1, 0), 20), ("upperarm_r", (0, 1, 0), -20)]


def pose(rots):
    reset()
    for b, ax, d in rots:
        pb = arm.pose.bones[b]
        prev = pb.rotation_quaternion.copy()
        rest = pb.bone.matrix_local.to_quaternion()
        pb.rotation_quaternion = rest.inverted() @ Quaternion(Vector(ax), math.radians(d)) @ rest @ prev
    bpy.context.view_layer.update()


def pw(n):
    return arm.matrix_world @ arm.pose.bones[n].head


def shot(name, loc, tgt, lens, rx, ry):
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam.location = loc; cd.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(DRAFT, "skin3h_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    log("render", name)


pose([])
shot("A_front", (0, -2.6, 0.75), (0, 0, 0.68), 50, 480, 720)
pose(ROUND)
nk, hl, sp = pw("neck_01"), pw("hand_l"), pw("spine_04")
log("posed neck_01 %s hand_l %s" % (tuple(round(a, 3) for a in nk), tuple(round(a, 3) for a in hl)))
shot("round_front", (0, -2.6, 0.75), (0, 0, 0.68), 50, 760, 1140)
shot("round_tq", (-1.84, -1.84, 0.8), (0, 0, 0.68), 50, 760, 1140)
shot("round_side", (-2.6, 0, 0.75), (0, 0, 0.68), 50, 760, 1140)
shot("round_back", (0, 2.6, 0.75), (0, 0, 0.68), 50, 760, 1140)
shot("neck_front", (nk.x - 0.12, nk.y - 0.62, nk.z + 0.06), (nk.x, nk.y, nk.z - 0.04), 50, 760, 1140)
shot("neck_back", (nk.x + 0.12, nk.y + 0.62, nk.z + 0.08), (nk.x, nk.y, nk.z - 0.04), 50, 760, 1140)
shot("chest_edge", (-0.18, -0.78, sp.z + 0.02), (0.0, sp.y - 0.1, sp.z - 0.06), 50, 760, 1140)
side = 1 if hl.x > 0 else -1
shot("cuff", (hl.x + side * 0.15, hl.y - 0.55, hl.z + 0.12), (hl.x, hl.y, hl.z + 0.06), 50, 760, 1140)
shot("belly_tq", (-0.42, sp.y - 0.62, sp.z - 0.06), (0.0, sp.y - 0.10, sp.z - 0.13), 50, 760, 1140)
posed_check()
log("DONE %.0fs" % (time.time() - T0))
