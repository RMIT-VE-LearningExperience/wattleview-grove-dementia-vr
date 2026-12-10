"""Skin the round 2 garments to the MetaHuman body skeleton and export one FBX per garment for Unreal.
Run: blender -b -P skin_garments.py -- [--body ../../export/MariaElder_body.fbx] [--norender]
- Imports the body FBX (armature object 'root', 341 bones, under an empty with scale 0.01).
- Removes the empty and applies the 0.01 scale: armature + meshes in metres, scale 1 (standard Blender -> UE setup).
- Data Transfer of the body vertex groups (nearest face interpolated), normalise, limit 8, clean < 0.01.
- Exports export/garments/Maria_<X>_skinned.fbx (armature 'root' + garment mesh, no anim, no leaf bones) + PNGs.
- Pose test renders (3 idle-like poses) -> drafts/garments/skin_pose<N>_<view>.png ; body coverage report."""
import bpy, os, sys, math, json, shutil, time
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))
GDIR = os.path.join(CHAR, "garments", "Maria")
EXP = os.path.join(CHAR, "export", "garments")
DRAFT = os.path.join(CHAR, "drafts", "garments")
os.makedirs(EXP, exist_ok=True)
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
A = {}
i = 0
while i < len(argv):
    k = argv[i].lstrip("-")
    if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
        A[k] = argv[i + 1]; i += 2
    else:
        A[k] = True; i += 1
BODY = os.path.normpath(os.path.join(HERE, A.get("body", "../../export/MariaElder_body.fbx")))
GARMENTS = ["Maria_Trousers", "Maria_Blouse", "Maria_Cardigan"]


def log(*a):
    print("[skin]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.fbx(filepath=BODY, use_anim=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
top = arm.parent
log("armature", arm.name, "bones", len(arm.data.bones), "body", body.name, "top", top.name if top else None)

# --- remove the 0.01 empty and apply scale (bones + mesh) -------------------------------------------
if top is not None:
    mw = arm.matrix_world.copy()
    arm.parent = None
    arm.matrix_world = mw
    bpy.data.objects.remove(top)
bpy.ops.object.select_all(action='DESELECT')
for o in (arm, body):
    o.select_set(True)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.context.view_layer.update()
zs = [(body.matrix_world @ v.co).z for v in body.data.vertices]
log("body height after apply %.3f m, arm scale %s" % (max(zs) - min(zs), tuple(arm.scale)))
arm.name = "root"          # armature object = UE root bone
arm.data.name = "root"

# --- load garments (they are stored in body world space, metres) ------------------------------------
gobs = []
for base in GARMENTS:
    with bpy.data.libraries.load(os.path.join(GDIR, base + ".blend"), link=False) as (src, dst):
        dst.objects = [base]
    g = dst.objects[0]
    sc.collection.objects.link(g)
    for m in list(g.modifiers):
        g.modifiers.remove(m)
    g.data.transform(g.matrix_world)
    g.matrix_world = Matrix.Identity(4)
    gobs.append(g)
    log("loaded", base, len(g.data.polygons), "faces")

btree0 = BVHTree.FromPolygons([body.matrix_world @ v.co for v in body.data.vertices],
                               [tuple(p.vertices) for p in body.data.polygons])

# --- step A: blouse poke-through at the cardigan rib hem -> pull blouse verts 6 mm inside the cardigan ----
GB = {g.name: g for g in gobs}
car, blo = GB["Maria_Cardigan"], GB["Maria_Blouse"]
cv = [v.co.copy() for v in car.data.vertices]
ctree = BVHTree.FromPolygons(cv, [tuple(p.vertices) for p in car.data.polygons])
hem_top = min(v.z for v in cv) + 0.09
moved = 0
for v in blo.data.vertices:
    p = v.co
    if p.z > hem_top:
        continue
    loc, n, fi, d = ctree.find_nearest(p)
    if loc is None or d > 0.04:
        continue
    radial = Vector((loc.x, loc.y - 0.0, 0))
    if n.dot(radial) < 0:
        n = -n
    if (p - loc).dot(n) > -0.005:
        v.co = loc - n * 0.007
        moved += 1
log("step A: blouse verts pulled inside the cardigan hem:", moved)

# --- round 3c: sleeves to the wrist, trouser length, trouser push-out ----------------------------------
bones = arm.data.bones
AW = arm.matrix_world


def bh(n):
    return AW @ bones[n].head_local


def stretch_sleeve(g, side, end_back):
    """Arc-length stretch of the forearm part of the sleeve so that the cuff end reaches wrist - end_back."""
    P = [bh("upperarm_" + side), bh("lowerarm_" + side), bh("hand_" + side)]
    L1, L2 = (P[1] - P[0]).length, (P[2] - P[1]).length
    d2 = (P[2] - P[1]).normalized()
    sgn = 1 if side == "l" else -1
    idx = []
    for v in g.data.vertices:
        if v.co.x * sgn < 0.15:
            continue
        t = (v.co - P[1]).dot(d2)
        if t <= 0:
            continue
        foot = P[1] + d2 * t
        if (v.co - foot).length > 0.075:
            continue
        idx.append((v, t, v.co - foot))
    if not idx:
        return
    t_c = max(t for _, t, _ in idx)
    t_t = L2 - end_back
    f = t_t / t_c
    for v, t, off in idx:
        tn = t * f
        # taper the radial offset toward the cuff a little (forearm narrows): 1.0 at elbow -> 0.9 at the end
        k = 1.0 - 0.10 * (t / t_c) if f > 1 else 1.0
        v.co = P[1] + d2 * tn + off * k
    log("sleeve %s: cuff end %.3f -> %.3f m from elbow (forearm %.3f), factor %.2f, verts %d"
        % (side, t_c, t_t, L2, f, len(idx)))


stretch_sleeve(car, "l", 0.0)
stretch_sleeve(car, "r", 0.012)      # right cuff stops 12 mm short: back of the wrist half covered (bruise)

tro = GB["Maria_Trousers"]
for side in ("l", "r"):
    sgn = 1 if side == "l" else -1
    zk = bh("calf_" + side).z
    za = bh("foot_" + side).z
    leg = [v for v in tro.data.vertices if v.co.x * sgn > 0 and v.co.z < zk]
    zs_ = sorted(v.co.z for v in leg)
    hem = sum(zs_[:max(1, len(zs_) // 40)]) / max(1, len(zs_) // 40)
    front = min(v.co.z for v in leg if v.co.y < bh("foot_" + side).y - 0.02) if any(v.co.y < bh("foot_" + side).y - 0.02 for v in leg) else hem
    # round 3c: za + 0.012 still read as mid-shin in the render (foot bone head sits high in the
    # ankle); 2 cm below the bone head reads as "just above the ankle bone". Push-out below keeps
    # the hem out of the foot.
    target = za - 0.020
    log("trousers %s: knee %.3f ankle %.3f hem %.3f front hem %.3f target %.3f" % (side, zk, za, hem, front, target))
    if hem > target + 0.005:
        f = (zk - target) / (zk - hem)
        for v in leg:
            v.co.z = zk - (zk - v.co.z) * f
        log("  stretched below knee by factor %.3f" % f)

# trouser push-out: no body inside the trousers (crotch / fly), 5 mm clearance
pushed = 0
for v in tro.data.vertices:
    loc, n, ti, d = btree0.find_nearest(v.co)
    if loc is None or d > 0.03:
        continue
    s = (v.co - loc).dot(n)
    if s < 0.005:
        v.co = loc + n * 0.005
        pushed += 1
log("trousers: pushed out of the body", pushed)

# --- weight transfer --------------------------------------------------------------------------------
vg_names = [vg.name for vg in body.vertex_groups]
# own nearest-face interpolated transfer (the Data Transfer modifier left verts unweighted here)
from mathutils.geometry import barycentric_transform
bme = body.data
bme.calc_loop_triangles()
bwm = body.matrix_world
bverts = [bwm @ v.co for v in bme.vertices]
btris = [tuple(t.vertices) for t in bme.loop_triangles]
btree = BVHTree.FromPolygons(bverts, btris)
bw_list = [{ge.group: ge.weight for ge in v.groups if ge.weight > 0} for v in bme.vertices]
log("body tris", len(btris), "verts with weights", sum(1 for d in bw_list if d))
for g in gobs:
    g.vertex_groups.clear()
    for n in vg_names:
        g.vertex_groups.new(name=n)
    gw = g.matrix_world
    for v in g.data.vertices:
        p = gw @ v.co
        loc, nrm, ti, dist = btree.find_nearest(p)
        a, b, c = btris[ti]
        A_, B_, C_ = bverts[a], bverts[b], bverts[c]
        # barycentric weights of loc in triangle
        v0, v1, v2 = B_ - A_, C_ - A_, loc - A_
        d00, d01, d11 = v0.dot(v0), v0.dot(v1), v1.dot(v1)
        d20, d21 = v2.dot(v0), v2.dot(v1)
        den = d00 * d11 - d01 * d01 or 1e-12
        wb = (d11 * d20 - d01 * d21) / den
        wc = (d00 * d21 - d01 * d20) / den
        wa = 1 - wb - wc
        acc = {}
        for vi, f in ((a, wa), (b, wb), (c, wc)):
            f = min(max(f, 0.0), 1.0)
            for gi, w in bw_list[vi].items():
                acc[gi] = acc.get(gi, 0.0) + w * f
        for gi, w in acc.items():
            if w > 0:
                g.vertex_groups[gi].add([v.index], w, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = g
    g.select_set(True)
    bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    # drop empty groups
    used = set()
    for v in g.data.vertices:
        for ge in v.groups:
            if ge.weight > 0:
                used.add(ge.group)
    drop = [vg.name for vg in g.vertex_groups if vg.index not in used]
    for nm in drop:            # by name: indices shift after each removal
        g.vertex_groups.remove(g.vertex_groups[nm])
    nz = sum(1 for v in g.data.vertices if not v.groups)
    log(g.name, "groups", len(g.vertex_groups), "unweighted verts", nz)
    # parent to armature (keep world), armature modifier
    mw = g.matrix_world.copy()
    g.parent = arm
    g.matrix_parent_inverse = arm.matrix_world.inverted()
    am = g.modifiers.new("Armature", 'ARMATURE')
    am.object = arm

# --- round 3d: blouse liner -------------------------------------------------------------------------
# The blouse has holes beside the lower cardigan buttons (hidden-face cut). Instead of a rebuild, a copy
# of the body torso surface 3 mm out, plain cream, is joined into the blouse: a hole shows cream, not body.
def build_liner():
    import numpy as np
    def wtree(o):
        m = o.matrix_world
        return BVHTree.FromPolygons([m @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
    tb, tc, tt = wtree(blo), wtree(car), wtree(tro)
    bnrm = [(bwm.to_3x3() @ v.normal).normalized() for v in bme.vertices]
    bz = [ (blo.matrix_world @ v.co).z for v in blo.data.vertices]
    # bottom edge 2 cm above the cardigan hem, hidden by the rib (lower, it showed as a cream band)
    zmin = min((car.matrix_world @ v.co).z for v in car.data.vertices) + 0.02
    def famv(i):
        d = bw_list[i]
        if not d:
            return "none"
        gi = max(d, key=d.get)
        return fam(vg_names[gi])
    # neckline V: lowest front-centre body point that the blouse does not cover (above the holes)
    zV = 9.0
    for i, p in enumerate(bverts):
        if abs(p.x) < 0.04 and p.y < -0.02 and p.z > 1.05 and tb.ray_cast(p + bnrm[i] * 0.001, bnrm[i], 0.08)[0] is None:
            zV = min(zV, p.z)
    log("liner: blouse zmin %.3f neckline V z %.3f" % (zmin, zV))
    sel = set()
    for i, p in enumerate(bverts):
        if p.z < zmin or famv(i) not in ("spine", "pelvis", "clavicle"):
            continue
        if p.z > zV - 0.01 and tb.ray_cast(p + bnrm[i] * 0.001, bnrm[i], 0.08)[0] is None:
            continue           # neck / V opening / anything the blouse does not cover up there: keep skin
        sel.add(i)
    faces = [p for p in bme.polygons if all(vi in sel for vi in p.vertices)]
    used = sorted({vi for p in faces for vi in p.vertices})
    remap = {vi: k for k, vi in enumerate(used)}
    co, small = [], 0
    for vi in used:
        p, n = bverts[vi], bnrm[vi]
        off = 0.003
        # the trouser waist reaches up under the blouse: the holes show the trousers, so the liner
        # goes 2 mm outside the trousers where they are within 3 cm
        ht = tt.ray_cast(p + n * 0.0002, n, 0.03)
        if ht[0] is not None:
            off = max(off, ht[3] + 0.002)
        # where the blouse lies on the trousers, only the cardigan caps the liner: a plain cream liner
        # through the cream blouse reads better than a dark trouser hole
        for t in ((tc,) if ht[0] is not None else (tb, tc)):
            h = t.ray_cast(p + n * 0.0002, n, 0.02)
            if h[0] is not None and h[3] - 0.0015 < off:
                off = max(0.0005, h[3] - 0.0015); small += 1
        co.append(p + n * off)
    me = bpy.data.meshes.new("BlouseLiner")
    me.from_pydata([tuple(c) for c in co], [], [[remap[v] for v in p.vertices] for p in faces])
    me.update()
    lo = bpy.data.objects.new("BlouseLiner", me)
    bpy.context.scene.collection.objects.link(lo)
    # UVs: every corner on one flat cream spot of the blouse base colour
    img = bpy.data.images.load(os.path.join(GDIR, "T_Maria_Blouse_BaseColor.png"))
    W, H = img.size
    px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)[:, :, :3]
    c = 32
    blk = px[:H // c * c, :W // c * c].reshape(H // c, c, W // c, c, 3)
    mean, std = blk.mean(axis=(1, 3)), blk.std(axis=(1, 3)).sum(-1)
    lum = mean.sum(-1)
    ok = lum > np.percentile(lum, 50)
    std[~ok] = 9
    r, q = np.unravel_index(np.argmin(std), std.shape)
    u, v = (q + 0.5) * c / W, (r + 0.5) * c / H
    log("liner: cream spot uv (%.3f, %.3f) rgb %s" % (u, v, np.round(mean[r, q], 3)))
    uvname = blo.data.uv_layers.active.name if blo.data.uv_layers.active else "UVMap"
    uvl = me.uv_layers.new(name=uvname)
    for l in uvl.data:
        l.uv = (u, v)
    mat = next(m for m in blo.data.materials if m and m.name == "M_Maria_Blouse")
    me.materials.append(mat)
    # weights: exact copy of the body weights (same vertices)
    for n in vg_names:
        lo.vertex_groups.new(name=n)
    for vi in used:
        for gi, w in bw_list[vi].items():
            lo.vertex_groups[gi].add([remap[vi]], w, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = lo
    lo.select_set(True)
    bpy.ops.object.vertex_group_clean(group_select_mode='ALL', limit=0.01)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=8)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
    log("liner: %d verts, %d faces, %d verts with a smaller offset" % (len(used), len(faces), small))
    # join into the blouse (blouse stays the active object: its name, parent, modifier, materials stay)
    bpy.ops.object.select_all(action='DESELECT')
    lo.select_set(True); blo.select_set(True)
    bpy.context.view_layer.objects.active = blo
    bpy.ops.object.join()
    used_g = set(ge.group for v in blo.data.vertices for ge in v.groups if ge.weight > 0)
    for nm in [vg.name for vg in blo.vertex_groups if vg.index not in used_g]:
        blo.vertex_groups.remove(blo.vertex_groups[nm])
    log("liner joined: blouse verts", len(blo.data.vertices), "unweighted", sum(1 for v in blo.data.vertices if not v.groups))


# sleeve check: dominant bone family at armpit / cuff for the cardigan and blouse
def fam(name):
    for k in ("hand", "lowerarm", "upperarm", "clavicle", "spine", "neck", "head", "pelvis", "thigh", "calf", "foot"):
        if k in name:
            return k
    return "other"


def dom(g, v):
    best = max(v.groups, key=lambda e: e.weight, default=None)
    return fam(g.vertex_groups[best.group].name) if best else "none"


if not A.get("noliner"):
    build_liner()

rep = {}
for g in gobs:
    if "Trousers" in g.name:
        continue
    # verts far out along the arm (|x| > 0.30) must not be spine-dominant
    bad = sum(1 for v in g.data.vertices if abs(v.co.x) > 0.30 and dom(g, v) in ("spine", "pelvis", "neck"))
    tot = sum(1 for v in g.data.vertices if abs(v.co.x) > 0.30)
    rep[g.name] = {"sleeve_verts": tot, "sleeve_torso_dominant": bad}
log("sleeve check", rep)

# --- body coverage: which body regions are covered by a garment (for hiding in Unreal) ---------------
dg = bpy.context.evaluated_depsgraph_get()
trees = []
for g in gobs:
    bm_v = [v.co.copy() for v in g.data.vertices]
    bm_f = [tuple(p.vertices) for p in g.data.polygons]
    trees.append(BVHTree.FromPolygons(bm_v, bm_f))
bw = body.matrix_world
cov = {}
for v in body.data.vertices:
    p = bw @ v.co
    nrm = (bw.to_3x3() @ v.normal).normalized()
    best = max(v.groups, key=lambda e: e.weight, default=None)
    bn = body.vertex_groups[best.group].name if best else "none"
    hit = any(t.ray_cast(p + nrm * 0.001, nrm, 0.08)[0] is not None for t in trees)
    c = cov.setdefault(bn, [0, 0])
    c[0] += 1
    c[1] += 1 if hit else 0
covered = {k: round(v[1] / v[0], 2) for k, v in sorted(cov.items()) if v[0] >= 20}
log("coverage by bone", covered)

# --- export ------------------------------------------------------------------------------------------
tex_list = {}
for g in gobs:
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True)
    g.select_set(True)
    bpy.context.view_layer.objects.active = arm
    out = os.path.join(EXP, g.name + "_skinned.fbx")
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={'ARMATURE', 'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                             mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                             primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
    ims = []
    for f in ("BaseColor", "Normal", "Roughness"):
        s = os.path.join(GDIR, "T_%s_%s.png" % (g.name, f))
        if os.path.exists(s):
            shutil.copy2(s, EXP)
            ims.append(os.path.basename(s))
    tex_list[g.name] = {"fbx": out, "tris": sum(len(p.vertices) - 2 for p in g.data.polygons),
                        "materials": [m.name for m in g.data.materials if m], "textures": ims}
    log("exported", out, tex_list[g.name])

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned.blend"))
json.dump({"exports": tex_list, "sleeve_check": rep, "coverage": covered},
          open(os.path.join(EXP, "skinned_stats.json"), "w"), indent=1)

# --- pose test renders -------------------------------------------------------------------------------
if not A.get("norender"):
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 12
    sc.cycles.use_denoising = True
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
    sc.render.resolution_x, sc.render.resolution_y = 720, 1080
    sc.view_settings.exposure = -1.46
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new("W"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.185, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
    sc.world = w
    for nm, loc, e in (("Key", (-1.6, -2.4, 2.3), 230), ("Fill", (2.2, -1.8, 1.4), 80), ("Rim", (0.6, 2.6, 2.4), 150)):
        ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = e; ld.size = 1.6
        lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector((0, 0, 1.0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bm = bpy.data.materials.new("BodyGrey"); bm.use_nodes = True
    bm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.05, 0.05, 0.05, 1)
    body.data.materials.clear(); body.data.materials.append(bm)
    cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cd.lens = 50

    def rot_world(pbname, axis, deg):
        pb = arm.pose.bones.get(pbname)
        if pb is None:
            log("no bone", pbname); return
        pb.rotation_mode = 'QUATERNION'
        rest = pb.bone.matrix_local.to_quaternion()
        qw = Quaternion(Vector(axis), math.radians(deg))
        pb.rotation_quaternion = rest.inverted() @ qw @ rest

    def reset():
        for pb in arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = (1, 0, 0, 0)

    poses = {
        "1_armsfwd": [("upperarm_l", (1, 0, 0), -15), ("upperarm_r", (1, 0, 0), -15)],
        "3_spine_head": [("spine_03", (1, 0, 0), 10), ("head", (0, 0, 1), 30), ("neck_01", (0, 0, 1), 10)],
    }
    views = {"front": ((0, -2.6, 0.75), 50), "tq": ((-1.84, -1.84, 0.8), 50)}
    for pn, rots in poses.items():
        reset()
        for b, ax, d in rots:
            rot_world(b, ax, d)
        bpy.context.view_layer.update()
        for vn, (loc, lens) in views.items():
            cam.location = loc
            cam.rotation_euler = (Vector((0, 0, 0.68)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = lens
            sc.render.filepath = os.path.join(DRAFT, "skin3d_pose%s_%s.png" % (pn, vn))
            bpy.ops.render.render(write_still=True)
            log("render", sc.render.filepath)
    reset()
log("DONE %.0fs" % (time.time() - T0))
