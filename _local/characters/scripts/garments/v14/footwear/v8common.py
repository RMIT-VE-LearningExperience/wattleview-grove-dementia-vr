"""v8 garments: shared helpers (body load, landmarks, posing, BVH distance checks, render, export).
Units inside Blender: metres, object scale 1. Front = -Y, her left = +X, up = +Z (UE export axes)."""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

T0 = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))          # _local/characters
OUT = os.path.join(CHAR, "garments", "v8")
EXP = os.path.join(CHAR, "export", "garments", "v8")
DEFAULT_BODY = os.path.join(CHAR, "export", "MariaElder_body.fbx")
BLENDER = bpy.app.binary_path


def log(*a):
    print("[v10 %5.0fs]" % (time.time() - T0), *a, flush=True)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    A, i = {}, 0
    while i < len(argv):
        k = argv[i].lstrip("-")
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            A[k] = argv[i + 1]; i += 2
        else:
            A[k] = True; i += 1
    return A


# ----------------------------------------------------------------------------- body
def load_body(path):
    """Import the UE body FBX, drop the 0.01 empty, apply scale: armature 'root' + mesh 'Body' in metres, scale 1.
    The body mesh keeps its armature modifier. Seams are NOT welded on the deforming mesh (weights stay exact)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path, use_anim=False)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    body = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o is not body]:
        bpy.data.objects.remove(o)
    top = arm.parent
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
    arm.name = arm.data.name = "root"
    body.name = body.data.name = "Body"
    if not any(m.type == 'ARMATURE' for m in body.modifiers):
        am = body.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
    log("body", path, "verts", len(body.data.vertices), "bones", len(arm.data.bones),
        "arm scale", tuple(round(s, 4) for s in arm.scale))
    return arm, body


def bone_head(arm, n, posed=False):
    if posed:
        return arm.matrix_world @ arm.pose.bones[n].head
    return arm.matrix_world @ arm.data.bones[n].head_local


def landmarks(arm, body):
    """Rest-pose landmarks (metres) from bones + body mesh."""
    L = {}
    for n in ("pelvis", "spine_01", "spine_02", "spine_03", "spine_04", "spine_05", "neck_01", "neck_02", "head"):
        L[n] = bone_head(arm, n)
    for s in "lr":
        for k, n in (("clav", "clavicle"), ("sh", "upperarm"), ("el", "lowerarm"), ("wr", "hand"), ("hip", "thigh"),
                     ("kn", "calf"), ("an", "foot"), ("ball", "ball")):
            L[f"{k}_{s}"] = bone_head(arm, f"{n}_{s}")
        L[f"mid_{s}"] = bone_head(arm, f"middle_01_{s}")
    P = np.array([v.co[:] for v in body.data.vertices])
    L["floor"] = float(P[:, 2].min())
    L["top"] = float(P[:, 2].max())
    L["P"] = P
    return L


def body_world_coords(body, posed=True):
    dg = bpy.context.evaluated_depsgraph_get()
    e = body.evaluated_get(dg) if posed else body
    me = e.to_mesh() if posed else body.data
    mw = body.matrix_world
    co = [mw @ v.co for v in me.vertices]
    me.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in me.loop_triangles]
    if posed:
        e.to_mesh_clear()
    return co, tris


def world_mesh(ob):
    """Evaluated world coords + triangles of any mesh object (armature applied)."""
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    mw = ob.matrix_world
    co = np.array([(mw @ v.co)[:] for v in me.vertices])
    me.calc_loop_triangles()
    tris = np.array([tuple(t.vertices) for t in me.loop_triangles], dtype=np.int64)
    e.to_mesh_clear()
    return co, tris


def bvh_np(co, tris):
    return BVHTree.FromPolygons([Vector(c) for c in co], [tuple(int(i) for i in t) for t in tris])


def signed_dist(tree, pts, maxd=0.25):
    """Signed distance of pts to a closed-ish surface: + outside (along face normal), - inside."""
    out = np.full(len(pts), np.nan)
    for i, p in enumerate(pts):
        loc, n, fi, d = tree.find_nearest(Vector(p), maxd)
        if loc is None:
            continue
        s = (Vector(p) - loc).dot(n)
        out[i] = d if s >= 0 else -d
    return out


# ----------------------------------------------------------------------------- posing
def reset_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def aim(arm, bone, child, d):
    """Rotate `bone` (pose, about its head, world space) so that head->child-head points along d."""
    pb, pc = arm.pose.bones[bone], arm.pose.bones[child]
    h, c = pb.head.copy(), pc.head.copy()
    cur = (c - h).normalized()
    R = cur.rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def twist(arm, bone, child, deg):
    pb, pc = arm.pose.bones[bone], arm.pose.bones[child]
    h = pb.head.copy(); ax = (pc.head - h).normalized()
    R = Matrix.Rotation(math.radians(deg), 4, ax)
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def angle_deg(a, b):
    return math.degrees(Vector(a).angle(Vector(b)))


def set_pose(arm, name):
    """'rest' | 'armsdown' (upper arm 8 deg to the trunk, elbow 18 deg) | 'rforearm90' (armsdown, right elbow 90)."""
    reset_pose(arm)
    info = {}
    if name == "rest":
        pass
    else:
        if name == "narrow":
            # stance narrower: ankle centres ~20 cm apart (legs turned in about the hip)
            for s, sg in (("l", 1), ("r", -1)):
                H = bone_head(arm, f"thigh_{s}", True); A = bone_head(arm, f"foot_{s}", True)
                tgt = Vector((sg * 0.10, A.y, A.z))
                aim(arm, f"thigh_{s}", f"calf_{s}", (tgt - H))
                # keep the shin along the same line
                K = bone_head(arm, f"calf_{s}", True)
                aim(arm, f"calf_{s}", f"foot_{s}", (tgt - K))
        for s, sg in (("l", 1), ("r", -1)):
            a8 = math.radians(12.0 if name == "narrow" else 8.0)
            fy = -0.02 if (name == "rforearm90" and s == "r") else 0.03   # the held arm: elbow a little forward
            d_up = Vector((sg * math.sin(a8), fy, -math.cos(a8))).normalized()   # slightly back of vertical
            aim(arm, f"upperarm_{s}", f"lowerarm_{s}", d_up)
            flex = 90.0 if (name == "rforearm90" and s == "r") else 18.0
            # forearm: flex forward in the plane of the upper arm and the forward axis
            fwd = Vector((0, -1, 0))
            side_axis = d_up.cross(fwd).normalized()          # rotation axis for flexion
            d_fo = Matrix.Rotation(math.radians(flex), 3, side_axis) @ d_up
            if d_fo.y > 0:
                d_fo = Matrix.Rotation(math.radians(-flex), 3, side_axis) @ d_up
            if flex > 60:
                # she holds the injured forearm in front of her: forearm turns 15 deg toward the midline
                d_fo = Matrix.Rotation(math.radians(-sg * 15.0), 3, Vector((0, 0, 1))) @ d_fo
            aim(arm, f"lowerarm_{s}", f"hand_{s}", d_fo)
            # hand continues the forearm
            aim(arm, f"hand_{s}", f"middle_01_{s}", d_fo)
    bpy.context.view_layer.update()
    for s in "lr":
        S, E, W = (bone_head(arm, n + "_" + s, True) for n in ("upperarm", "lowerarm", "hand"))
        info[f"upperarm_to_vertical_{s}"] = round(angle_deg(E - S, (0, 0, -1)), 1)
        info[f"elbow_flex_{s}"] = round(angle_deg(E - S, W - E), 1)
        info[f"wrist_{s}"] = [round(c * 100, 1) for c in W]
        info[f"ankle_{s}"] = [round(c * 100, 1) for c in bone_head(arm, "foot_" + s, True)]
    return info


# ----------------------------------------------------------------------------- mesh helpers
def new_obj(name, verts, faces, coll=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    return ob


def select_only(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ----------------------------------------------------------------------------- render
def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (1.0,)


COL = {"body": "#9a9590", "blouse": "#ece2cf", "cardigan": "#c08c92", "trousers": "#3a3a3d", "button": "#7a5a60",
       "bbutton": "#f4efe6"}


def flat_mat(name, hexcol, rough=0.9, spec=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = srgb(hexcol)
    bs.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bs.inputs:
        bs.inputs["Specular IOR Level"].default_value = spec
    m.diffuse_color = srgb(hexcol)
    m.roughness = rough
    m.metallic = 0.0
    return m


def setup_render(engine="EEVEE", res_y=1600, aspect=0.5):
    sc = bpy.context.scene
    if engine == "EEVEE":
        sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
        try:
            sc.eevee.taa_render_samples = 32
            sc.eevee.use_gtao = True
            sc.eevee.use_shadows = True
        except Exception:
            pass
    else:
        sc.render.engine = 'BLENDER_WORKBENCH'
        sh = sc.display.shading
        sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = False
    sc.render.resolution_y = res_y
    sc.render.resolution_x = int(res_y * aspect)
    sc.render.film_transparent = False
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.get("W") or bpy.data.worlds.new("W")
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.30, 0.30, 0.30, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
    sc.world = w
    if not bpy.data.objects.get("Cam"):
        cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam)
        cd.type = 'ORTHO'
        sc.camera = cam
        # neutral even light: big soft key from the camera side + fills, low contrast
        for nm, loc, e in (("Key", (-1.5, -3.0, 2.2), 600), ("Fill", (2.5, -2.0, 1.2), 300), ("Back", (0.0, 3.0, 2.0), 300),
                           ("Top", (0, 0, 3.5), 150), ("FillL", (-3.0, 1.0, 1.0), 200)):
            ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = e; ld.size = 3.0
            lo = bpy.data.objects.new(nm, ld); sc.collection.objects.link(lo); lo.location = loc
            lo.rotation_euler = (Vector((0, 0, 0.8)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return sc


VIEWS = {"front": (0.0,), "left": (90.0,), "back": (180.0,), "tq": (-35.0,), "right": (-90.0,)}


def shoot(path, view, center, ortho, res_y=1600, aspect=0.5, elev=0.0):
    """view = azimuth of the camera around the subject: 0 = in front of her (-Y), 90 = her left side (+X)."""
    sc = bpy.context.scene
    cam = sc.camera
    az = math.radians(VIEWS[view][0] if isinstance(view, str) else view)
    d = Vector((math.sin(az), -math.cos(az), math.sin(math.radians(elev))))
    cam.location = Vector(center) + d * 5.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = ortho
    cam.data.clip_end = 20
    sc.render.resolution_y = res_y
    sc.render.resolution_x = int(res_y * aspect)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ----------------------------------------------------------------------------- export + proof
def export_fbx(arm, meshes, path):
    """cm FBX, root scale 1: scale a copy of the scene by 100 with scene unit scale 0.01, export with unit scale on."""
    sc = bpy.context.scene
    old = sc.unit_settings.scale_length
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.01
    objs = [arm] + list(meshes)
    saved = {o.name: o.matrix_world.copy() for o in objs}
    reset_pose(arm)
    # scale by 100 and apply on armature and meshes (children keep their parent)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    arm.scale = (100, 100, 100)
    bpy.context.view_layer.update()
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={'ARMATURE', 'MESH'},
                             apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', global_scale=1.0,
                             add_leaf_bones=False, bake_anim=False, use_armature_deform_only=False,
                             mesh_smooth_type='FACE', use_tspace=True, path_mode='STRIP', embed_textures=False,
                             primary_bone_axis='Y', secondary_bone_axis='X', axis_forward='-Z', axis_up='Y',
                             use_mesh_modifiers=False)
    # undo: scale back by 0.01
    arm.scale = (0.01, 0.01, 0.01)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    sc.unit_settings.scale_length = old
    log("exported", path)


def fbx_node_scales(path):
    """Read the FBX file directly: UnitScaleFactor and Lcl Scaling of every Model node."""
    import importlib
    sys.path.append(os.path.join(os.path.dirname(bpy.app.binary_path), "%d.%d" % bpy.app.version[:2], "scripts", "addons_core"))
    try:
        from io_scene_fbx import parse_fbx
    except Exception:
        import addon_utils
        mod = [m for m in addon_utils.modules() if m.__name__.endswith("io_scene_fbx")][0]
        parse_fbx = importlib.import_module(mod.__name__ + ".parse_fbx")
    root, ver = parse_fbx.parse(path)
    res = {"version": ver, "unit": None, "models": {}}

    def props70(el):
        out = {}
        for c in el.elems:
            if c.id == b"Properties70":
                for p in c.elems:
                    k = p.props[0].decode() if isinstance(p.props[0], bytes) else p.props[0]
                    out[k] = p.props[4:]
        return out
    for el in root.elems:
        if el.id == b"GlobalSettings":
            pp = props70(el)
            res["unit"] = pp.get("UnitScaleFactor")
            res["orig_unit"] = pp.get("OriginalUnitScaleFactor")
        if el.id == b"Objects":
            for o in el.elems:
                if o.id == b"Model":
                    nm = o.props[1].split(b"\x00")[0].decode()
                    typ = o.props[2].decode()
                    pp = props70(o)
                    res["models"][nm] = {"type": typ, "scale": [round(float(x), 5) for x in pp.get("Lcl Scaling", (1, 1, 1))]}
    return res
