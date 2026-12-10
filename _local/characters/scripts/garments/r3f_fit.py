"""Round 3f: shoulders (3e kept), sleeve taper, side ease, blouse never under the cardigan pull,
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
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned.blend"))
sc = bpy.context.scene


def log(*a):
    print("[3f]", *a, flush=True)


arm = bpy.data.objects["root"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car, blo = bpy.data.objects["Maria_Cardigan"], bpy.data.objects["Maria_Blouse"]
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()


def bh(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


def wtree(o):
    m = o.matrix_world
    return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])


tbody, tblo = wtree(body), wtree(blo)


def breadth(o, zc):
    m = o.matrix_world
    xs = [(m @ v.co).x for v in o.data.vertices if abs((m @ v.co).z - zc) < 0.03]
    return round(max(xs), 3) if xs else None


def dom_names(o):
    names = {g.index: g.name for g in o.vertex_groups}
    out = []
    for v in o.data.vertices:
        best, bw = "", 0.0
        for g in v.groups:
            if g.weight > bw:
                best, bw = names.get(g.group, ""), g.weight
        out.append(best)
    return out


U = {s: bh("upperarm_" + s) for s in "lr"}
H = {s: bh("hand_" + s) for s in "lr"}
zU = (U["l"].z + U["r"].z) / 2
xU = (U["l"].x - U["r"].x) / 2
mhem = min((car.matrix_world @ v.co).z for v in car.data.vertices)
for zc, nm in ((zU, "shoulder"), (zU - 0.05, "upper arm"), (0.95, "chest"), (0.85, "waist")):
    log("before %s z %.3f body %s cardigan %s" % (nm, zc, breadth(body, zc), breadth(car, zc)))

DT, KNIT = 0.007, 0.005
cm = car.matrix_world
cmi = cm.inverted()
P = [cm @ v.co for v in car.data.vertices]
DN = dom_names(car)
shift = []
for i, p in enumerate(P):
    dn = DN[i]
    isarm = ("lowerarm" in dn) or ("hand" in dn) or ("upperarm" in dn)
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        shift.append(Vector()); continue
    dirv = (p - loc) / d
    front_band = abs(p.x) < 0.10 and p.y < 0 and p.z < zU + 0.03
    tgt, w = None, 0.0
    # 1) shoulders, neck, upper sleeve (round 3e logic)
    wz = min(1.0, max(0.0, (p.z - (zU - 0.16)) / 0.06))
    ax = abs(p.x)
    wx = 1.0 if ax < xU + 0.10 else max(0.0, 1.0 - (ax - (xU + 0.10)) / 0.14)
    if wz * wx > 0 and not front_band and d < 0.09:
        tgt, w = DT, wz * wx
    # 2) sleeves: forearm ease 2.2 cm, snug cuff (1.0 cm) within 7 cm of the wrist
    if isarm and not ("upperarm" in dn and wz > 0.5):
        s = "l" if p.x > 0 else "r"
        dw = (p - H[s]).length
        t2 = 0.010 + 0.012 * min(1.0, max(0.0, (dw - 0.04) / 0.08))
        if tgt is None or t2 > tgt:
            tgt = t2
        w = 1.0
    # 3) body sides and back: about 2 cm over body + blouse (front panel / pockets left alone)
    if not isarm and not front_band and mhem + 0.01 < p.z < zU - 0.10:
        ws = min(1.0, max(0.0, (abs(dirv.x) - 0.55) / 0.30)) * (1.0 if dirv.y < 0.3 else 0.0)  # sides only, not the back
        if ws > 0:
            tgt, w = 0.020, max(w, ws)
    if tgt is None or w <= 0:
        shift.append(Vector()); continue
    # floor: never inside the blouse (+ knit). Uses the nearest blouse point, so a missed ray through
    # a cut hole cannot let the cardigan sink under the blouse (3e fault: blouse pieces showed through).
    dt = max(tgt, DT)
    hb = tblo.ray_cast(loc + dirv * 0.0005, dirv, d + 0.002)
    if hb[0] is not None:
        dt = max(dt, hb[3] + KNIT)
    bl = tblo.find_nearest(p)
    if bl[0] is not None and bl[3] < 0.03:
        db = tbody.find_nearest(bl[0])[3]
        if db is not None:
            dt = max(dt, db + KNIT)
    ex = min(d - dt, 0.06)
    shift.append(-dirv * (ex * w) if ex > 0 else Vector())

kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()


def smooth(vals, r):
    out = []
    for i, p in enumerate(P):
        acc, ws = Vector(), 0.0
        for co, j, dist in kd.find_range(p, r):
            f = 1.0 - dist / r
            acc += vals[j] * f; ws += f
        out.append(acc / ws if ws else Vector())
    return out


sm = smooth(smooth(shift, 0.025), 0.02)   # two passes: keeps the knit ripples near the neck small
tro = bpy.data.objects.get("Maria_Trousers")
ttro = wtree(tro) if tro else None


def floor_of(p):
    # 3f: body distance under which the cardigan must not go: blouse/liner and trousers + knit
    f = DT
    for tr in (tblo, ttro):
        if tr is None:
            continue
        q = tr.find_nearest(p)
        if q[0] is not None and q[3] < 0.04:
            db = tbody.find_nearest(q[0])[3]
            if db is not None:
                f = max(f, db + KNIT)
    return f


moved, maxs, clamped = 0, 0.0, 0
for i, v in enumerate(car.data.vertices):
    if sm[i].length > 1e-5:
        q = P[i] + sm[i]
        loc, n, ti, d = tbody.find_nearest(q)
        d0 = tbody.find_nearest(P[i])[3]
        fl = min(floor_of(q), d0)            # never push out beyond where it was
        if d is not None and d < fl and d > 1e-6:
            q = loc + (q - loc) / d * fl; clamped += 1
        moved += 1; maxs = max(maxs, (q - P[i]).length)
        v.co = cmi @ q
log("clamped to the floor:", clamped)
car.data.update()
log("cardigan verts moved %d, max shift %.1f mm" % (moved, maxs * 1000))
for zc, nm in ((zU, "shoulder"), (zU - 0.05, "upper arm"), (0.95, "chest"), (0.85, "waist")):
    log("after %s z %.3f body %s cardigan %s" % (nm, zc, breadth(body, zc), breadth(car, zc)))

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


log("collar pull: blouse %d verts, cardigan %d verts" % (collar_pull(blo, ztop - 0.07), collar_pull(car, ztop - 0.07)))

# poke check after all moves: blouse (non-collar) verts that end up outside the cardigan
tcar = wtree(car)
poke = 0
for v in blo.data.vertices:
    p = bm_ @ v.co
    if p.z > ztop - 0.07:
        continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    dirv = (p - loc) / d
    hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, d)
    if hc[0] is not None and hc[3] < d - 0.001:
        poke += 1
log("blouse verts outside the cardigan (below the collar):", poke)
# 3f: push those verts back 3 mm inside the cardigan (button band / belly edge, ragged white pieces)
bmi_ = bm_.inverted(); fixed = 0
for v in blo.data.vertices:
    p = bm_ @ v.co
    if p.z > ztop - 0.07:
        continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    dirv = (p - loc) / d
    hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, d)
    if hc[0] is not None and hc[3] < d - 0.001 and hc[3] > 0.005:
        v.co = bmi_ @ (loc + dirv * (hc[3] - 0.003)); fixed += 1
blo.data.update()
log("blouse verts pushed inside:", fixed)

# --- liner: print UVs fitted to the blouse front, lifted to the blouse level ----------------------------
me = blo.data
uvl = me.uv_layers.active.data
LUV = Vector((0.070, 0.148))
NLIN = 3118                       # the 3d liner was joined last into the blouse (skin_garments.build_liner)
lin_v = set(range(len(me.vertices) - NLIN, len(me.vertices)))
log("liner verts found:", len(lin_v))
fits = {}
try:
    import numpy as np
    for sgn in (1, -1):
        X, Y = [], []
        for poly in me.polygons:
            if poly.vertices[0] in lin_v:
                continue
            c = bm_ @ poly.center
            if c.y < 0 and 0.01 < sgn * c.x < 0.13 and mhem < c.z < 1.06:
                for li in poly.loop_indices:
                    co = bm_ @ me.vertices[me.loops[li].vertex_index].co
                    X.append((co.x, co.z, 1.0)); Y.append(tuple(uvl[li].uv))
        if len(X) > 30:
            A, B = np.array(X), np.array(Y)
            coef, res, rk, sv = np.linalg.lstsq(A, B, rcond=None)
            err = float(np.sqrt(((A @ coef - B) ** 2).sum(1).mean()))
            fits[sgn] = (coef, err)
            log("uv fit side %d: n %d rms %.4f" % (sgn, len(X), err))
except Exception as e:
    log("uv fit failed:", e)
nuv = 0
for poly in me.polygons:
    if poly.vertices[0] not in lin_v:
        continue
    c = bm_ @ poly.center
    sgn = 1 if c.x >= 0 else -1
    if True:  # planar print fit not usable (rms > 0.06), keep the 3d cream spot
        continue
    coef = fits[sgn][0]
    for li in poly.loop_indices:
        co = bm_ @ me.vertices[me.loops[li].vertex_index].co
        u = coef[0][0] * co.x + coef[1][0] * co.z + coef[2][0]
        v_ = coef[0][1] * co.x + coef[1][1] * co.z + coef[2][1]
        uvl[li].uv = (u, v_); nuv += 1
log("liner loops given print UVs:", nuv)
tblo_nl = BVHTree.FromPolygons([bm_ @ v.co for v in me.vertices],
                               [tuple(p.vertices) for p in me.polygons if p.vertices[0] not in lin_v])
tcar = wtree(car)
bmi = bm_.inverted(); lift = 0
for vi in lin_v:
    v = me.vertices[vi]; p = bm_ @ v.co
    if p.y > 0:
        continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        continue
    q = tblo_nl.find_nearest(p)
    if q[0] is None or q[3] > 0.03:
        continue
    db = tbody.find_nearest(q[0])[3] - 0.0015
    dirv = (p - loc) / d
    hc = tcar.ray_cast(loc + dirv * 0.0005, dirv, 0.08)
    if hc[0] is not None:
        db = min(db, hc[3] - 0.002)
    if db > d:
        v.co = bmi @ (loc + dirv * db); lift += 1
me.update()
log("liner verts lifted to the blouse level:", lift)
# 3f: the blouse has no back panel, so the liner behind the side seams has no use; in the rounded pose
# it showed through the cardigan back as white patches -> delete those liner faces
bmb = bmesh.new(); bmb.from_mesh(me); bmb.verts.ensure_lookup_table()
dead = [f for f in bmb.faces if all(v.index in lin_v for v in f.verts) and (bm_ @ f.calc_center_median()).y > 0.0]
bmesh.ops.delete(bmb, geom=dead, context='FACES')
bmesh.ops.delete(bmb, geom=[v for v in bmb.verts if not v.link_faces], context='VERTS')
bmb.to_mesh(me); bmb.free(); me.update()
log("liner back faces deleted:", len(dead), "blouse verts now", len(me.vertices))

# --- export (new names only) -----------------------------------------------------------------------
for g, nm in ((car, "Maria_Cardigan_skinned_3f.fbx"), (blo, "Maria_Blouse_skinned_3f.fbx")):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); g.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, nm), use_selection=True, object_types={'ARMATURE', 'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                             mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                             primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
    log("exported", nm, "tris", sum(len(p.vertices) - 2 for p in g.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3f.blend"))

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
    sc.render.filepath = os.path.join(DRAFT, "skin3f_%s.png" % name)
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
log("DONE %.0fs" % (time.time() - T0))
