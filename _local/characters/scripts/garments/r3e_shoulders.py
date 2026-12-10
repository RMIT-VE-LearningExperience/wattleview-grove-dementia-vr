"""Round 3e: deflate the cardigan shoulders / neck onto the body + blouse. Writes *_3e.fbx only.
Run: blender -b -P r3e_shoulders.py   (needs garments/Maria/_work/Maria_skinned.blend from skin_garments.py)
"""
import bpy, os, math, time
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
    print("[3e]", *a, flush=True)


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
bw = body.matrix_world


def breadth(o, zc):
    m = o.matrix_world
    xs = [(m @ v.co).x for v in o.data.vertices if abs((m @ v.co).z - zc) < 0.03]
    return (round(max(xs), 3), round(min(xs), 3)) if xs else None


U = {s: bh("upperarm_" + s) for s in "lr"}
zU = (U["l"].z + U["r"].z) / 2
xU = (U["l"].x - U["r"].x) / 2
log("upperarm head z %.3f x %.3f" % (zU, xU))
for zc in (zU, zU - 0.05):
    log("breadth before z %.3f body %s cardigan %s" % (zc, breadth(body, zc), breadth(car, zc)))

DT, KNIT = 0.007, 0.005
cm = car.matrix_world
cmi = cm.inverted()
P = [cm @ v.co for v in car.data.vertices]
shift = []
moved = 0
for p in P:
    # region weight: shoulders, neck and the upper sleeve; fades out toward the armpit and along the arm
    wz = min(1.0, max(0.0, (p.z - (zU - 0.16)) / 0.06))
    ax = abs(p.x)
    wx = 1.0 if ax < xU + 0.10 else max(0.0, 1.0 - (ax - (xU + 0.10)) / 0.14)
    w = wz * wx
    if w <= 0:
        shift.append(Vector()); continue
    loc, n, ti, d = tbody.find_nearest(p)
    if d is None or d < 1e-6:
        shift.append(Vector()); continue
    dirv = (p - loc) / d
    dt = DT
    hb = tblo.ray_cast(loc + dirv * 0.0005, dirv, d + 0.002)
    if hb[0] is not None:
        dt = max(DT, hb[3] + KNIT)
    # the front opening / button band stands far off the chest: leave it alone (the 1st try tore it)
    if d > 0.09 or (abs(p.x) < 0.10 and p.y < 0 and p.z < zU + 0.03):
        shift.append(Vector()); continue
    ex = min(d - dt, 0.06)
    shift.append(-dirv * (ex * w) if ex > 0 else Vector())
# smooth the shift in space so inner / outer shells and the seams move together
kd = KDTree(len(P))
for i, p in enumerate(P):
    kd.insert(p, i)
kd.balance()
sm = []
for i, p in enumerate(P):
    acc, ws = Vector(), 0.0
    for co, j, dist in kd.find_range(p, 0.025):
        f = 1.0 - dist / 0.025
        acc += shift[j] * f; ws += f
    sm.append(acc / ws if ws else Vector())
maxs = 0.0
for i, v in enumerate(car.data.vertices):
    if sm[i].length > 1e-5:
        moved += 1; maxs = max(maxs, sm[i].length)
        v.co = cmi @ (P[i] + sm[i])
car.data.update()
log("cardigan verts moved %d, max shift %.1f mm" % (moved, maxs * 1000))
# poke check: cardigan verts closer than 4 mm to the body in the region
close = 0
for v in car.data.vertices:
    p = cm @ v.co
    if p.z > zU - 0.11:
        d = tbody.find_nearest(p)[3]
        if d is not None and d < 0.004:
            close += 1
log("cardigan verts < 4 mm from the body (shoulder region):", close)
for zc in (zU, zU - 0.05):
    log("breadth after z %.3f body %s cardigan %s" % (zc, breadth(body, zc), breadth(car, zc)))

# --- export (new names only) -----------------------------------------------------------------------
for g, nm in ((car, "Maria_Cardigan_skinned_3e.fbx"),):
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True); g.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(EXP, nm), use_selection=True, object_types={'ARMATURE', 'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                             mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                             primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y')
    log("exported", nm, "tris", sum(len(p.vertices) - 2 for p in g.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_3e.blend"))

# --- renders ---------------------------------------------------------------------------------------
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
sc.render.resolution_x, sc.render.resolution_y = 720, 1080
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.46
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


def rot_world(pbname, axis, deg):
    pb = arm.pose.bones.get(pbname)
    if pb is None:
        log("no bone", pbname); return
    rest = pb.bone.matrix_local.to_quaternion()
    pb.rotation_quaternion = rest.inverted() @ Quaternion(Vector(axis), math.radians(deg)) @ rest


def reset():
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0)


# rounded elderly posture: clavicles 5 deg down + 6 deg forward, upper back 15 deg over spine_03..05,
# arms close to the body (-y is the front)
ROUND = [("spine_03", (1, 0, 0), 5), ("spine_04", (1, 0, 0), 5), ("spine_05", (1, 0, 0), 5),
         ("clavicle_l", (0, 1, 0), 5), ("clavicle_r", (0, 1, 0), -5),
         ("clavicle_l", (0, 0, 1), -6), ("clavicle_r", (0, 0, 1), 6),
         ("upperarm_l", (0, 1, 0), 20), ("upperarm_r", (0, 1, 0), -20)]
poses = {"A": [], "round": ROUND}
views = {"front": ((0, -2.6, 0.75), 50, 0.68), "tq": ((-1.84, -1.84, 0.8), 50, 0.68),
         "side": ((-2.6, 0, 0.75), 50, 0.68), "close": ((-0.75, -1.05, 1.22), 50, 1.08)}
for pn, rots in poses.items():
    reset()
    # rotations on the same bone compose in world space: apply them one after the other
    for b, ax, d in rots:
        pb = arm.pose.bones[b]
        prev = pb.rotation_quaternion.copy()
        rest = pb.bone.matrix_local.to_quaternion()
        pb.rotation_quaternion = rest.inverted() @ Quaternion(Vector(ax), math.radians(d)) @ rest @ prev
    bpy.context.view_layer.update()
    for vn, (loc, lens, tz) in views.items():
        if vn == "close" and pn == "A":
            pass
        cam.location = loc; cd.lens = lens
        cam.rotation_euler = (Vector((0, 0, tz)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(DRAFT, "skin3e_%s_%s.png" % (pn, vn))
        bpy.ops.render.render(write_still=True)
        log("render", sc.render.filepath)
log("DONE %.0fs" % (time.time() - T0))
