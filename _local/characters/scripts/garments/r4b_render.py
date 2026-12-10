"""Round 4a check renders + posed checks. Opens _work/Maria_skinned_4b.blend (blouse 4a + cardigan 3f + trousers).
Run: blender -b -P r4a_render.py -- [shot names ...]   (no names = all shots)
"""
import bpy, bmesh, os, sys, math, time
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))
GDIR = os.path.join(CHAR, "garments", "Maria")
DRAFT = os.path.join(CHAR, "drafts", "garments")
ONLY = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.wm.open_mainfile(filepath=os.path.join(GDIR, "_work", "Maria_skinned_4b.blend"))
sc = bpy.context.scene


def log(*a):
    print("[r4b]", *a, flush=True)


arm = bpy.data.objects["root"]
body = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith("BodyMesh"))
car = bpy.data.objects["Maria_Cardigan"]; tro = bpy.data.objects["Maria_Trousers"]; blo = bpy.data.objects["Maria_Blouse"]
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
N0 = arm.data.bones["neck_01"].head_local.copy(); HD = arm.data.bones["head"].head_local.copy()
axis = (HD - N0).normalized(); R = 0.054
ztop = max((body.matrix_world @ v.co).z for v in body.data.vertices)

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

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True
sc.render.threads_mode = 'FIXED'; sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
sc.render.bake.use_selected_to_active = False
sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = -1.46; sc.view_settings.look = 'None'
w = bpy.data.worlds.new("W"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.185, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
sc.world = w
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' or o.type == 'CAMERA':
        bpy.data.objects.remove(o, do_unlink=True)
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
TURN = ROUND + [("neck_01", (0, 0, 1), 10), ("neck_02", (0, 0, 1), 10), ("head", (0, 0, 1), 10)]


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
    if ONLY and name not in ONLY:
        return
    sc.render.resolution_x, sc.render.resolution_y = rx, ry
    cam.location = loc; cd.lens = lens
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(DRAFT, "skin4b_%s.png" % name)
    bpy.ops.render.render(write_still=True)
    log("render", name)


def evt(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    pts = [o.matrix_world @ v.co for v in m.vertices]
    t = BVHTree.FromPolygons(pts, [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear()
    return pts, t


def checks(tag):
    bp, _ = evt(blo); _, tc_ = evt(car); _, tb_ = evt(body); _, tt_ = evt(tro); np_, tn_ = evt(neck)
    out = near = 0; inbody = intro = 0; mind = 1.0; inneck = 0
    for p in bp:
        loc, n, ti, d = tb_.find_nearest(p)
        if d is None:
            continue
        # inside the body: the nearest normal points away from p
        if p.z < 1.12 and (p - loc).dot(n) < 0 and d > 0.0005:
            inbody += 1
        if p.z < 1.10 and p.y < 0:
            mind = min(mind, d)
        if p.z < ztop - 0.07 and d > 1e-6:
            dirv = (p - loc) / d
            hc = tc_.ray_cast(loc + dirv * 0.0005, dirv, 0.12)
            if hc[0] is not None and hc[3] < d:
                out += 1
            # trousers in front of the blouse vertex
            ht = tt_.ray_cast(loc + dirv * 0.0005, dirv, 0.06)
            if ht[0] is not None and ht[3] > d + 0.0003 and p.z < 1.02:
                intro += 1
        ln, nn, _, dn = tn_.find_nearest(p)
        if dn is not None and (p - ln).dot(nn) < 0 and p.z > 1.15:
            inneck += 1
    log("%s: blouse verts in front of no cardigan cover? outside-cardigan %d, inside body %d, under trousers %d, inside neck %d, min body gap front %.1f mm"
        % (tag, out, inbody, intro, inneck, mind * 1000))


def nose():
    pb = arm.pose.bones["head"]
    pf = HD + Vector((0, -0.12, 0))
    return arm.matrix_world @ (pb.matrix @ pb.bone.matrix_local.inverted() @ pf)

pose([])
checks("A pose")
shot("rest_neck_front", (N0.x - 0.12, N0.y - 0.62, N0.z + 0.06), (N0.x, N0.y, N0.z - 0.04), 50, 760, 1140)
pose(ROUND)
checks("rounded pose")
nk, sp = pw("neck_01"), pw("spine_04")
shot("round_front", (0, -2.6, 0.75), (0, 0, 0.68), 50, 760, 1140)
shot("round_tq", (-1.84, -1.84, 0.8), (0, 0, 0.68), 50, 760, 1140)
shot("neck_front", (nk.x - 0.12, nk.y - 0.62, nk.z + 0.06), (nk.x, nk.y, nk.z - 0.04), 50, 760, 1140)
shot("neck_back", (nk.x + 0.12, nk.y + 0.62, nk.z + 0.08), (nk.x, nk.y, nk.z - 0.04), 50, 760, 1140)
# close views where the fall meets the cardigan (character right = -x, left = +x)
shot("shoulder_charR", (nk.x - 0.24, nk.y - 0.30, nk.z + 0.12), (nk.x - 0.075, nk.y - 0.01, nk.z - 0.045), 50, 760, 1140)
shot("shoulder_charL", (nk.x + 0.24, nk.y - 0.30, nk.z + 0.12), (nk.x + 0.075, nk.y - 0.01, nk.z - 0.045), 50, 760, 1140)
for sgn in (1, -1):
    rots = ROUND + [("neck_01", (0, 0, 1), 10 * sgn), ("neck_02", (0, 0, 1), 10 * sgn), ("head", (0, 0, 1), 10 * sgn)]
    pose(rots)
    side = "L" if nose().x > nk.x else "R"
    checks("head turn 30 to character %s" % side)
    nk2 = pw("neck_01")
    cx = -0.30 if side == "R" else 0.30
    shot("neck_turn_char" + side, (nk2.x + cx, nk2.y - 0.52, nk2.z + 0.06), (nk2.x, nk2.y, nk2.z - 0.03), 50, 760, 1140)
log("DONE %.0fs" % (time.time() - T0))