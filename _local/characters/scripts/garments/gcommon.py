"""Shared garment library for Blender 4.5 (headless: blender -b -P <script> -- [--body PATH]).

Method: shell-from-body.
  1. Copy the body, push every vertex out along its normal by an ease value (per region).
  2. Optional "hang": below a reference height the cloth cannot follow the body inward
     (fabric hangs from bust / shoulder blades instead of following the waist).
  3. Voxel remesh -> clean, watertight, uniform quad-dominant shell.
  4. Delete faces outside the garment, snap the cut loops to clean planes / lines.
  5. Cloth simulation (Blender cloth) against the body for drape and compression folds.
  6. Bands (rib hem, rib cuff, front bands, waistband, collar) extruded from the boundary loops.
  7. UV: seams from the body-part map + a wrap seam, conformal unwrap, grain aligned,
     islands averaged and packed to one fixed texel density.
  8. Procedural material (node expressions) baked to base colour / roughness / normal PNGs.
  9. Rim thickness (Solidify rim only), buttons, FBX export.

Body: the stand-in from make_body_standin.py, or any FBX / OBJ / .blend with a mesh
(MetaHuman body export).  Landmarks come from MetaHuman bone names when an armature is
present, else from "<body file>.landmarks.json".
Convention: Z up, metres, the character faces -Y, character left = +X.
"""
import bpy, bmesh, math, json, os, sys, time
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", ".."))          # _local/characters
OUT_DIR = os.path.join(CHAR, "garments", "Maria")
BODY_DIR = os.path.join(CHAR, "garments", "Body")
DRAFT_DIR = os.path.join(CHAR, "drafts", "garments")
STANDIN = os.path.join(BODY_DIR, "Body_Standin_154.blend")
TEX_RES = 2048
TEXEL_DENSITY = 1400.0      # px per metre on every garment (14 px/cm)

for d in (OUT_DIR, BODY_DIR, DRAFT_DIR):
    os.makedirs(d, exist_ok=True)


def log(*a):
    print("[garment]", *a, flush=True)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = {}
    i = 0
    while i < len(argv):
        if argv[i].startswith("--"):
            k = argv[i][2:]
            if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
                out[k] = argv[i + 1]; i += 2
            else:
                out[k] = True; i += 1
        else:
            i += 1
    return out


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 1.0
    return sc


# ----------------------------------------------------------------------------- mesh utils
def new_object(name, me):
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bm_to_object(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    me.update()
    return new_object(name, me)


def apply_modifiers(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    return ob


def voxel_remesh(ob, size):
    m = ob.modifiers.new("vox", 'REMESH')
    m.mode = 'VOXEL'
    m.voxel_size = size
    m.adaptivity = 0.0
    m.use_smooth_shade = True
    return apply_modifiers(ob)


def smooth_mod(ob, factor=0.5, reps=5, group=None):
    m = ob.modifiers.new("sm", 'SMOOTH')
    m.factor = factor
    m.iterations = reps
    if group:
        m.vertex_group = group
    return apply_modifiers(ob)


def shade_smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def bvh_of(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    t = BVHTree.FromBMesh(bm)
    bm.free()
    return t


def select_only(ob):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def join(objs, name):
    select_only(objs[0])
    for o in objs[1:]:
        o.select_set(True)
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


# ----------------------------------------------------------------------------- body + landmarks
MH_BONES = {
    "shoulder": "upperarm_{s}", "elbow": "lowerarm_{s}", "wrist": "hand_{s}", "hand_end": "middle_03_{s}",
    "hip": "thigh_{s}", "knee": "calf_{s}", "ankle": "foot_{s}",
}


def load_body(path=None):
    """Return (body_object, landmarks dict of Vectors / floats)."""
    path = path or STANDIN
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = [n for n in src.objects]
        for o in dst.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path, use_anim=False)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path, forward_axis='NEGATIVE_Y', up_axis='Z')
    else:
        raise RuntimeError("unknown body format " + path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    body = max(meshes, key=lambda o: len(o.data.vertices))
    # FBX from UE is in cm with a 0.01 object scale; if the result is still 100x, fix it
    mw0 = body.matrix_world
    hz = max((mw0 @ v.co).z for v in body.data.vertices) - min((mw0 @ v.co).z for v in body.data.vertices)
    if hz > 10.0:
        log("body height %.1f -> assume cm, scale 0.01" % hz)
        for o in new:
            if o.parent is None:
                o.scale = o.scale * 0.01
        bpy.context.view_layer.update()
    # bake world transform into the mesh, drop armature deform (bind pose = rest pose)
    for m in list(body.modifiers):
        body.modifiers.remove(m)
    mw = body.matrix_world.copy()
    body.parent = None
    body.data.transform(mw)
    body.matrix_world = Matrix.Identity(4)
    for o in meshes:
        if o is not body:
            bpy.data.objects.remove(o)
    body.name = "Body"
    L = None
    if arm is not None and any(b.name.startswith("upperarm_") for b in arm.data.bones):
        L = landmarks_from_armature(arm)
    if arm is not None:
        bpy.data.objects.remove(arm)
    if L is None:
        jp = os.path.splitext(path)[0] + ".landmarks.json"
        with open(jp) as f:
            raw = json.load(f)
        L = {k: (Vector(v) if isinstance(v, list) else v) for k, v in raw.items()}
    # round 2: the MetaHuman export has its root ~5 cm above the soles -> put the soles on z = 0
    fz = min(v.co.z for v in body.data.vertices)
    if abs(fz) > 0.01:
        log("floor at z %.3f -> shift body and landmarks by %+.3f" % (fz, -fz))
        body.data.transform(Matrix.Translation((0, 0, -fz)))
        for k, v in L.items():
            if isinstance(v, Vector):
                L[k] = v + Vector((0, 0, -fz))
            elif k.endswith("_z") and isinstance(v, (int, float)):
                L[k] = v - fz
    close_body(body)
    add_neck_proxy(body, L)
    measure_body(body, L)
    return body, L


def add_neck_proxy(body, L):
    """round 2: the MetaHuman body mesh has no neck at the front (the head mesh owns the neck; the
    body opening dips to ~8 cm under neck_01). Without a neck the collar has nothing to stand on.
    Add a closed lofted neck (old-woman proportions) inside the opening. Garment-fit use only."""
    if "neck_base" not in L:
        return
    nb = L["neck_base"]
    front = [v.co.z for v in body.data.vertices if abs(v.co.x) < 0.02 and v.co.y < nb.y - 0.03]
    if not front or max(front) > nb.z - 0.04:
        return
    bm = bmesh.new()
    bm.from_mesh(body.data)
    rings = [(-0.125, 0.088, 0.085, -0.008), (-0.075, 0.080, 0.075, -0.006), (-0.035, 0.064, 0.062, -0.004),
             (0.005, 0.055, 0.056, -0.004), (0.125, 0.050, 0.054, -0.009)]
    N = 32
    vr = []
    for dz, rx, ry, dy in rings:
        vr.append([bm.verts.new((nb.x + rx * math.sin(2 * math.pi * k / N),
                                 nb.y + dy - ry * math.cos(2 * math.pi * k / N), nb.z + dz)) for k in range(N)])
    for a, b in zip(vr[:-1], vr[1:]):
        for k in range(N):
            bm.faces.new((a[k], a[(k + 1) % N], b[(k + 1) % N], b[k]))
    bm.faces.new(list(reversed(vr[0])))
    bm.faces.new(vr[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    log("neck proxy added (body mesh has no front neck: top of front %.3f, neck_01 %.3f)" % (max(front), nb.z))


def close_body(body):
    """round 2: a MetaHuman body mesh is split at its UV seams and open at the neck. The shell method
    (offset + voxel remesh) needs a closed surface: weld the seams, fill the remaining holes."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    nb0 = sum(1 for e in bm.edges if e.is_boundary)
    if nb0 == 0:
        bm.free(); return
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    nb1 = sum(1 for e in bm.edges if e.is_boundary)
    if nb1:
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    nb2 = sum(1 for e in bm.edges if e.is_boundary)
    bm.to_mesh(body.data)
    bm.free()
    body.data.update()
    log("body closed: boundary edges %d -> %d (welded) -> %d (filled)" % (nb0, nb1, nb2))


def landmarks_from_armature(arm):
    mw = arm.matrix_world
    L = {}
    for key, pat in MH_BONES.items():
        for s, sl in (("l", "l"), ("r", "r")):
            b = arm.data.bones.get(pat.format(s=s))
            if b:
                L[f"{key}_{sl}"] = mw @ b.head_local
    nb = arm.data.bones.get("neck_01")
    hd = arm.data.bones.get("head")
    if nb:
        L["neck_base"] = mw @ nb.head_local
    if hd:
        L["neck_top"] = mw @ hd.head_local
    if "hand_end_l" not in L:
        for s in "lr":
            d = (L[f"wrist_{s}"] - L[f"elbow_{s}"]).normalized()
            L[f"hand_end_{s}"] = L[f"wrist_{s}"] + d * 0.17
    return L


def measure_body(body, L):
    """Add derived heights: crotch_z, hip_z, waist_z, bust_z, cy (torso axis y), height."""
    vs = [v.co for v in body.data.vertices]
    L["height"] = max(v.z for v in vs)
    L["floor"] = min(v.z for v in vs)
    sh = (L["shoulder_l"].z + L["shoulder_r"].z) / 2
    cr = L.get("crotch_z") or (L["hip_l"].z - 0.07)
    L["crotch_z"] = cr
    # torso samples: |x| small enough to avoid arms
    def band(z0, z1):
        return [v for v in vs if z0 <= v.z < z1 and abs(v.x) < 0.25]
    best = None
    for i in range(40):
        z = cr + (sh - cr) * (0.62 + 0.28 * i / 39)
        b = [v for v in band(z - 0.006, z + 0.006) if abs(v.x) < 0.14]
        if b:
            fy = min(v.y for v in b)
            if best is None or fy < best[1]:
                best = (z, fy)
    L["bust_z"] = L.get("bust_z") or best[0]
    # hip = widest x between crotch and crotch + 0.25
    best = None
    for i in range(30):
        z = cr + 0.02 + 0.25 * i / 29
        b = [v for v in band(z - 0.006, z + 0.006) if abs(v.x) < 0.20]   # round 2: keep the forearms out
        if b:
            w = max(abs(v.x) for v in b)
            if best is None or w > best[1]:
                best = (z, w)
    L["hip_z"] = L.get("hip_z") or best[0]
    L["waist_z"] = L.get("waist_z") or (L["hip_z"] + 0.55 * (L["bust_z"] - L["hip_z"]))
    b = band(L["waist_z"] - 0.01, L["waist_z"] + 0.01)
    L["cy"] = L.get("cy") if L.get("cy") is not None else (min(v.y for v in b) + max(v.y for v in b)) / 2
    for s in "lr":
        L[f"len_up_{s}"] = (L[f"elbow_{s}"] - L[f"shoulder_{s}"]).length
        L[f"len_fo_{s}"] = (L[f"wrist_{s}"] - L[f"elbow_{s}"]).length
    log("landmarks: bust %.3f waist %.3f hip %.3f crotch %.3f height %.3f" %
        (L["bust_z"], L["waist_z"], L["hip_z"], L["crotch_z"], L["height"]))
    return L


# ----------------------------------------------------------------------------- body part map
def seg(p, a, b):
    ab = b - a
    t = (p - a).dot(ab) / ab.length_squared
    tc = min(1.0, max(0.0, t))
    return (p - (a + ab * tc)).length, t


def classify(p, L):
    """('arm', side, s) | ('hand', side, s) | ('leg', side, z) | ('head',) | ('neck',) | ('torso',)
    s = distance along the arm from the shoulder joint (metres)."""
    for s_ in "lr":
        S, E, W, H = L[f"shoulder_{s_}"], L[f"elbow_{s_}"], L[f"wrist_{s_}"], L[f"hand_end_{s_}"]
        if (p.x > 0) != (S.x > 0):
            continue
        d1, t1 = seg(p, S, E)
        d2, t2 = seg(p, E, W)
        d3, t3 = seg(p, W, H)
        lu, lf = L[f"len_up_{s_}"], L[f"len_fo_{s_}"]
        u = t1 * lu
        if min(d1, d2, d3) < 0.095 and u > -0.005 and abs(p.x) > abs(S.x) - 0.03:
            if t2 > 1.0 and d3 <= d2 + 0.01:
                return ("hand", s_, lu + lf + max(0.0, t3) * (H - W).length)
            if d1 <= d2 and t1 < 1.0:
                return ("arm", s_, u)
            return ("arm", s_, lu + max(0.0, t2) * lf)
    if "neck_top" in L and p.z > L["neck_top"].z - 0.03:
        return ("head",)
    nb = L["neck_base"]
    if p.z > nb.z - 0.005 and math.hypot(p.x - nb.x, p.y - nb.y) < 0.085:
        return ("neck",)
    if p.z < L["crotch_z"]:
        return ("leg", "l" if p.x > 0 else "r", p.z)
    return ("torso",)


def arm_point(L, s_, s):
    """Point on the arm axis at arc length s and the local axis direction."""
    S, E, W, H = L[f"shoulder_{s_}"], L[f"elbow_{s_}"], L[f"wrist_{s_}"], L[f"hand_end_{s_}"]
    lu, lf = L[f"len_up_{s_}"], L[f"len_fo_{s_}"]
    if s <= lu:
        d = (E - S).normalized()
        return S + d * s, d
    if s <= lu + lf:
        d = (W - E).normalized()
        return E + d * (s - lu), d
    d = (H - W).normalized()
    return W + d * (s - lu - lf), d


# ----------------------------------------------------------------------------- shell
def build_shell(body, L, ease_fn, hang=None, voxel=0.011, name="shell"):
    """ease_fn(co, part) -> metres. hang = dict(z_ref, z_min, taper, exclude_fn) radial hang."""
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bm.normal_update()
    parts = [classify(v.co, L) for v in bm.verts]
    for v, part in zip(bm.verts, parts):
        v.co = v.co + v.normal * ease_fn(v.co, part)
    if hang:
        cy = L["cy"]
        nb = 72
        ref = [0.0] * nb
        zr = hang["z_ref"]
        for v, part in zip(bm.verts, parts):
            if part[0] == "torso" and abs(v.co.z - zr) < 0.012:
                a = math.atan2(v.co.x, -(v.co.y - cy))
                k = int((a + math.pi) / (2 * math.pi) * nb) % nb
                ref[k] = max(ref[k], math.hypot(v.co.x, v.co.y - cy))
        for v, part in zip(bm.verts, parts):
            if part[0] != "torso" or not (hang["z_min"] <= v.co.z < zr):
                continue
            dx, dy = v.co.x, v.co.y - cy
            r = math.hypot(dx, dy)
            a = math.atan2(dx, -dy)
            k = int((a + math.pi) / (2 * math.pi) * nb) % nb
            lim = ref[k] - hang.get("taper", 0.04) * (zr - v.co.z)
            if r < lim and r > 1e-4:
                f = lim / r
                v.co.x = dx * f
                v.co.y = cy + dy * f
    ob = bm_to_object(bm, name)
    bm.free()
    voxel_remesh(ob, voxel)
    smooth_mod(ob, 0.5, 8)
    shade_smooth(ob)
    return ob


def cut(ob, L, keep_fn):
    """keep_fn(face_center, part) -> bool. Removes small loose pieces afterwards."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    kill = [f for f in bm.faces if not keep_fn(f.calc_center_median(), classify(f.calc_center_median(), L))]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    # remove loose pieces (< 3% of faces)
    bm.faces.ensure_lookup_table()
    seen, comps = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack, comp = [f], []
        seen.add(f.index)
        while stack:
            g = stack.pop()
            comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        comps.append(comp)
    total = len(bm.faces)
    small = [f for c in comps if len(c) < 0.03 * total for f in c]
    if small:
        bmesh.ops.delete(bm, geom=small, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    # remove "ear" faces on the boundary (face with 3+ boundary edges -> spikes)
    for _ in range(3):
        ears = [f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= len(f.edges) - 1]
        if not ears:
            break
        bmesh.ops.delete(bm, geom=ears, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # remove bow-tie vertices (more than 2 boundary edges) so every boundary is one clean loop
    for _ in range(6):
        bad = [v for v in bm.verts if sum(1 for e in v.link_edges if e.is_boundary) > 2]
        if not bad:
            break
        bmesh.ops.delete(bm, geom=list({f for v in bad for f in v.link_faces}), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        ears = [f for f in bm.faces if sum(1 for e in f.edges if e.is_boundary) >= len(f.edges) - 1]
        bmesh.ops.delete(bm, geom=ears, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    log(name_of(ob), "after cut: faces", len(ob.data.polygons), "pieces", len(comps))
    return ob


def name_of(ob):
    return ob.name


def boundary_loops(bm):
    bm.verts.ensure_lookup_table()
    bedges = [e for e in bm.edges if e.is_boundary]
    adj = {}
    for e in bedges:
        a, b = e.verts
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    loops, used = [], set()
    for start in adj:
        if start in used:
            continue
        loop = [start]
        used.add(start)
        prev, cur = None, start
        while True:
            nxt = [n for n in adj[cur] if n is not prev and n not in used]
            if not nxt:
                break
            prev, cur = cur, nxt[0]
            loop.append(cur)
            used.add(cur)
        if len(loop) > 2 and loop[0] not in adj[loop[-1]]:
            log("WARNING open boundary chain, verts", len(loop))
        loops.append(loop)
    return loops


def relax_boundary(ob, snap_fn, iters=12, surface=None):
    """Tangential smoothing of every boundary loop + snap_fn(vertex_co, L) -> new co or None."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    tree = surface or BVHTree.FromBMesh(bm)
    loops = boundary_loops(bm)
    for _ in range(iters):
        for loop in loops:
            n = len(loop)
            new = []
            for i, v in enumerate(loop):
                a, b = loop[i - 1].co, loop[(i + 1) % n].co
                new.append(v.co * 0.5 + (a + b) * 0.25)
            for v, c in zip(loop, new):
                s = snap_fn(c)
                c = s if s is not None else c
                hit = tree.find_nearest(c)
                if hit[0] is not None and s is None:
                    c = hit[0]
                v.co = c
    # pull the first inner ring a little to even out the strip next to the loop
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


# ----------------------------------------------------------------------------- cloth
def cloth_sim(ob, colliders, frames=30, pin=None, shrink=None, shrink_val=0.0,
              mass=0.08, tension=12.0, bending=0.3, thickness=0.004, quality=6, self_col=False):
    """pin / shrink: dict vertex_index -> weight."""
    t0 = time.time()
    if pin:
        g = ob.vertex_groups.new(name="pin")
        for i, w in pin.items():
            if w > 0:
                g.add([i], min(1.0, w), 'REPLACE')
    if shrink:
        g2 = ob.vertex_groups.new(name="shrink")
        for i, w in shrink.items():
            if w > 0:
                g2.add([i], min(1.0, w), 'REPLACE')
    for c, th in colliders:
        cm = c.modifiers.new("Collision", 'COLLISION')
        c.collision.thickness_outer = th
        c.collision.cloth_friction = 3.0
        c.collision.damping = 0.5
    m = ob.modifiers.new("Cloth", 'CLOTH')
    s = m.settings
    s.quality = quality
    s.mass = mass
    s.tension_stiffness = tension
    s.compression_stiffness = tension
    s.shear_stiffness = tension * 0.4
    s.bending_stiffness = bending
    s.air_damping = 2.0
    if pin:
        s.vertex_group_mass = "pin"
        s.pin_stiffness = 2.0
    if shrink:
        s.vertex_group_shrink = "shrink"
        # Blender: factor = 1 - shrink_min + (shrink_min - shrink_max) * weight
        s.shrink_min = 0.0
        s.shrink_max = shrink_val
    cs = m.collision_settings
    cs.use_collision = True
    cs.distance_min = thickness
    cs.collision_quality = 4
    cs.use_self_collision = self_col
    if self_col:
        cs.self_distance_min = 0.003
    sc = bpy.context.scene
    sc.frame_start = 1
    sc.frame_end = frames
    m.point_cache.frame_start = 1
    m.point_cache.frame_end = frames
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    for c, _ in colliders:
        for mm in list(c.modifiers):
            if mm.type == 'COLLISION':
                c.modifiers.remove(mm)
    sc.frame_set(1)
    log(ob.name, "cloth %d frames %.1fs" % (frames, time.time() - t0))
    return ob


def hang_folds(ob, L, z_top, z_full, amp, n_folds=9, seed=0.0, mask=None):
    """Sculpted vertical drape folds: displacement along the normal, 0 at z_top, full at z_full.
    Folds run down from the shoulder blades / bust; irregular spacing and depth."""
    me = ob.data
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    cy = L["cy"]
    for v in me.vertices:
        if mask is not None and not mask(v.co):
            continue
        z = v.co.z
        if z >= z_top:
            continue
        t = min(1.0, (z_top - z) / max(1e-4, z_top - z_full))
        t = t * t * (3 - 2 * t)
        a = math.atan2(v.co.x, -(v.co.y - cy))
        ph = a * n_folds + 1.7 * math.sin(a * 3.0 + seed) + 0.6 * math.sin(z * 9.0 + a * 2 + seed)
        f = math.sin(ph)
        f = math.copysign(abs(f) ** 0.7, f)                # rounder crests, sharper valleys
        depth = 0.65 + 0.35 * math.sin(a * 2.3 + 1.1 + seed)
        v.co = v.co + v.normal * (amp * t * f * depth)
    me.update()
    return ob


# ----------------------------------------------------------------------------- bands
def outward_dirs(bm, chain):
    """Per boundary vertex: direction that continues the surface past the edge (unit)."""
    dirs = []
    for v in chain:
        acc = Vector()
        for e in v.link_edges:
            if e.is_boundary:
                f = e.link_faces[0]
                c = f.calc_center_median()
                ev = (e.other_vert(v).co - v.co).normalized()
                inn = c - v.co
                inn = inn - ev * inn.dot(ev)
                acc -= inn.normalized() if inn.length > 1e-9 else Vector()
        dirs.append(acc.normalized() if acc.length > 1e-9 else Vector((0, 0, 1)))
    return dirs


def smooth_list(vals, closed, n=3):
    for _ in range(n):
        m = len(vals)
        out = []
        for i in range(m):
            if not closed and (i == 0 or i == m - 1):
                out.append(vals[i]); continue
            out.append((vals[i - 1] + vals[i] * 2 + vals[(i + 1) % m]) / 4)
        vals = out
    return vals


def extrude_rows(bm, chain, rows_fn, closed, tag_layer=None, tag_val=1.0):
    """rows_fn(i, v0co) -> list of positions (one per new row). Builds quads chain x rows.
    Returns list of rows (lists of BMVerts), row 0 = chain."""
    rows = [chain]
    positions = [rows_fn(i, v.co.copy()) for i, v in enumerate(chain)]
    nrows = len(positions[0])
    for r in range(nrows):
        rows.append([bm.verts.new(positions[i][r]) for i in range(len(chain))])
    faces = []
    for r in range(nrows):
        A, B = rows[r], rows[r + 1]
        m = len(chain)
        for i in range(m if closed else m - 1):
            j = (i + 1) % m
            try:
                f = bm.faces.new((A[i], A[j], B[j], B[i]))
                faces.append(f)
            except ValueError:
                pass
    if tag_layer is not None:
        for f in faces:
            f[tag_layer] = tag_val
    bm.normal_update()
    return rows, faces


def order_chain_by(loop, key):
    """Rotate a closed loop so it starts at the vertex minimizing key."""
    i = min(range(len(loop)), key=lambda k: key(loop[k].co))
    return loop[i:] + loop[:i]


# ----------------------------------------------------------------------------- UV
def mark_seams_and_unwrap(ob, L, part_fn, wrap_fn):
    """part_fn(face_center) -> island label; wrap_fn(label, co) -> angle in [0, 2pi) for the
    wrap seam (or None). Seams = label changes + angle wrap. Conformal unwrap, grain aligned,
    average scale, pack, fixed texel density. Also writes 'KnitUV' (metres, grain = +V)."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    lab = [part_fn(f.calc_center_median(), f) for f in bm.faces]
    ang = {}
    for e in bm.edges:
        lf = e.link_faces
        seam = False
        if len(lf) == 2 and lab[lf[0].index] != lab[lf[1].index]:
            seam = True
        elif len(lf) == 2:
            l = lab[lf[0].index]
            a0 = wrap_fn(l, e.verts[0].co)
            a1 = wrap_fn(l, e.verts[1].co)
            if a0 is not None and a1 is not None and abs(a0 - a1) > math.pi:
                seam = True
        e.seam = seam
    bm.to_mesh(me)
    bm.free()
    if "UVMap" not in me.uv_layers:
        me.uv_layers.new(name="UVMap")
    select_only(ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='CONFORMAL', margin=0.002)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    # round 2: sleeves get an explicit cylinder map (arc length x axial length, metres). A conformal
    # unwrap of a tapered tube drifts in scale ~10x along its length -> the knit read as giant
    # chevrons ("moire") on the forearm. Every other island is scaled to metres per island.
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    uvb = bm.loops.layers.uv["UVMap"]
    armf = [f for f in bm.faces if isinstance(lab[f.index], str) and lab[f.index].startswith("arm")]
    pend = []
    for f in armf:
        s_ = lab[f.index][-1]
        S_, W_ = L[f"shoulder_{s_}"], L[f"wrist_{s_}"]
        ax = (W_ - S_).normalized()
        vals = []
        for l in f.loops:
            co = l.vert.co
            part = classify(co, L)
            s = part[2] if part[0] in ("arm", "hand") else 0.05
            c, d = arm_point(L, s_, s)
            q = co - c
            r = (q - d * q.dot(d)).length
            vals.append([arm_angle(co, L, s_), r, (co - S_).dot(ax)])
        angs = [a for a, _, _ in vals]
        if max(angs) - min(angs) > math.pi:
            for v_ in vals:
                if v_[0] < math.pi:
                    v_[0] += 2 * math.pi
        for l, v_ in zip(f.loops, vals):
            v_.append(s_)
            pend.append((l, v_))
    # arc length from the mean radius of the sleeve at that station (1 cm bins), not the per-vertex
    # radius: folds then do not twist the stitch columns
    rbin = {}
    for _, (a, r, t, s_) in pend:
        rbin.setdefault((s_, round(t * 100)), []).append(r)
    rbin = {k: sum(v) / len(v) for k, v in rbin.items()}
    for l, (a, r, t, s_) in pend:
        l[uvb].uv = (a * max(rbin[(s_, round(t * 100))], 0.01), -t)
    armset = set(f.index for f in armf)
    for e in bm.edges:
        lf = e.link_faces
        if len(lf) == 2 and lf[0].index in armset and lf[1].index in armset and not e.seam:
            for v in e.verts:
                u0 = next(l[uvb].uv for l in lf[0].loops if l.vert == v)
                u1 = next(l[uvb].uv for l in lf[1].loops if l.vert == v)
                if (u0 - u1).length > 1e-5:
                    e.seam = True
    bm.to_mesh(me)
    bm.free()
    islands = uv_islands(ob)
    uvl = me.uv_layers["UVMap"].data
    for faces in islands:
        if faces[0] in armset:
            continue
        a3i = sum(me.polygons[fi].area for fi in faces)
        aui = 0.0
        for fi in faces:
            lis = list(me.polygons[fi].loop_indices)
            a_ = 0.0
            for k in range(len(lis)):
                u0, v0 = uvl[lis[k]].uv
                u1, v1 = uvl[lis[(k + 1) % len(lis)]].uv
                a_ += u0 * v1 - u1 * v0
            aui += abs(a_) / 2
        if aui > 1e-12:
            sc_ = math.sqrt(a3i / aui)
            for fi in faces:
                for li in me.polygons[fi].loop_indices:
                    uvl[li].uv = uvl[li].uv * sc_
    # grain alignment per island
    islands = uv_islands(ob)
    uvl = me.uv_layers["UVMap"].data
    for faces in islands:
        lab0 = lab[faces[0]]
        acc = Vector((0.0, 0.0))
        for fi in faces:
            p = me.polygons[fi]
            g = grain_dir(lab0, p.center, L)
            lis = list(p.loop_indices)
            for k in range(len(lis)):
                a, b = lis[k], lis[(k + 1) % len(lis)]
                va, vb = me.vertices[me.loops[a].vertex_index].co, me.vertices[me.loops[b].vertex_index].co
                w = (vb - va).dot(g)
                acc += (uvl[b].uv - uvl[a].uv) * w
        if acc.length < 1e-9:
            continue
        rot = math.pi / 2 - math.atan2(acc.y, acc.x)
        c, s = math.cos(rot), math.sin(rot)
        for fi in faces:
            for li in me.polygons[fi].loop_indices:
                u, v = uvl[li].uv
                uvl[li].uv = (u * c - v * s, u * s + v * c)
    # metre scale
    a3 = sum(p.area for p in me.polygons)
    auv = uv_area(me)
    k = math.sqrt(a3 / auv)
    knit = me.uv_layers.new(name="KnitUV")
    for i, d in enumerate(uvl):
        knit.data[i].uv = d.uv * k
    me.uv_layers.active = me.uv_layers["UVMap"]
    me.uv_layers["UVMap"].active_render = True
    # pack (keeps relative scale), then fix texel density
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=False, margin=0.006)
    bpy.ops.object.mode_set(mode='OBJECT')
    dens = math.sqrt(uv_area(me) / a3) * TEX_RES
    if dens > TEXEL_DENSITY:
        f = TEXEL_DENSITY / dens
        for d in me.uv_layers["UVMap"].data:
            d.uv = d.uv * f
        dens = TEXEL_DENSITY
    log(ob.name, "UV islands %d, texel density %.0f px/m at %d" % (len(islands), dens, TEX_RES))
    return dens


def uv_area(me, layer="UVMap"):
    uvl = me.uv_layers[layer].data
    tot = 0.0
    for p in me.polygons:
        lis = list(p.loop_indices)
        a = 0.0
        for k in range(len(lis)):
            u0, v0 = uvl[lis[k]].uv
            u1, v1 = uvl[lis[(k + 1) % len(lis)]].uv
            a += u0 * v1 - u1 * v0
        tot += abs(a) / 2
    return tot


def uv_islands(ob):
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        st, comp = [f], []
        seen.add(f.index)
        while st:
            g = st.pop()
            comp.append(g.index)
            for e in g.edges:
                if e.seam:
                    continue
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); st.append(h)
        out.append(comp)
    bm.free()
    return out


def grain_dir(label, co, L):
    if isinstance(label, str) and label.startswith("arm"):
        s_ = label[-1]
        part = classify(co, L)
        s = part[2] if part[0] in ("arm", "hand") else 0.1
        _, d = arm_point(L, s_, s)
        return -d
    return Vector((0, 0, 1))


def torso_angle(co, L, seam="front"):
    a = math.atan2(co.x, -(co.y - L["cy"]))         # 0 = front centre
    if seam == "front":
        return a % (2 * math.pi)
    return (a + math.pi) % (2 * math.pi)             # seam at back centre


def arm_angle(co, L, s_):
    part = classify(co, L)
    s = part[2] if part[0] in ("arm", "hand") else 0.05
    c, d = arm_point(L, s_, s)
    sign = 1 if s_ == "l" else -1
    ref = Vector((-sign, 0, -1))
    ref = (ref - d * ref.dot(d)).normalized()
    b = d.cross(ref)
    q = co - c
    return math.atan2(q.dot(b), q.dot(ref)) % (2 * math.pi)


# ----------------------------------------------------------------------------- node expressions
class NB:
    """Tiny helper to write shader math as code."""
    def __init__(self, mat):
        self.nt = mat.node_tree
        self.n = self.nt.nodes
        self.l = self.nt.links
        self.y = 0

    def _in(self, sock, val):
        if isinstance(val, (int, float)):
            sock.default_value = val
        else:
            self.l.new(val, sock)

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        m = self.n.new("ShaderNodeMath")
        m.operation = op
        m.use_clamp = clamp
        self._in(m.inputs[0], a)
        if len(m.inputs) > 1:
            self._in(m.inputs[1], b)
        if len(m.inputs) > 2 and op in ("MULTIPLY_ADD", "COMPARE", "SMOOTH_MIN", "SMOOTH_MAX", "WRAP"):
            self._in(m.inputs[2], c)
        return m.outputs[0]

    def add(self, a, b): return self.math("ADD", a, b)
    def sub(self, a, b): return self.math("SUBTRACT", a, b)
    def mul(self, a, b): return self.math("MULTIPLY", a, b)
    def div(self, a, b): return self.math("DIVIDE", a, b)
    def fract(self, a): return self.math("FRACT", a)
    def floor(self, a): return self.math("FLOOR", a)
    def abs(self, a): return self.math("ABSOLUTE", a)
    def sin(self, a): return self.math("SINE", a)
    def cos(self, a): return self.math("COSINE", a)
    def pow(self, a, b): return self.math("POWER", a, b)
    def mx(self, a, b): return self.math("MAXIMUM", a, b)
    def mn(self, a, b): return self.math("MINIMUM", a, b)
    def atan2(self, a, b): return self.math("ARCTAN2", a, b)
    def sqrt(self, a): return self.math("SQRT", a)
    def clamp01(self, a): return self.math("ADD", a, 0.0, clamp=True)

    def smooth(self, e0, e1, x):
        m = self.n.new("ShaderNodeMapRange")
        m.interpolation_type = 'SMOOTHSTEP'
        self._in(m.inputs["Value"], x)
        m.inputs["From Min"].default_value = e0
        m.inputs["From Max"].default_value = e1
        return m.outputs[0]

    def uv(self, name):
        u = self.n.new("ShaderNodeUVMap")
        u.uv_map = name
        s = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(u.outputs[0], s.inputs[0])
        return s.outputs[0], s.outputs[1]

    def position(self):
        g = self.n.new("ShaderNodeNewGeometry")
        s = self.n.new("ShaderNodeSeparateXYZ")
        self.l.new(g.outputs["Position"], s.inputs[0])
        return s.outputs[0], s.outputs[1], s.outputs[2]

    def attr(self, name):
        a = self.n.new("ShaderNodeAttribute")
        a.attribute_type = 'GEOMETRY'
        a.attribute_name = name
        return a.outputs["Fac"]

    def noise(self, x, y, scale, detail=2.0, z=0.0):
        c = self.n.new("ShaderNodeCombineXYZ")
        self._in(c.inputs[0], x); self._in(c.inputs[1], y); self._in(c.inputs[2], z)
        t = self.n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = detail
        self.l.new(c.outputs[0], t.inputs["Vector"])
        return t.outputs["Fac"]

    def white(self, x, y):
        c = self.n.new("ShaderNodeCombineXYZ")
        self._in(c.inputs[0], x); self._in(c.inputs[1], y)
        t = self.n.new("ShaderNodeTexWhiteNoise")
        t.noise_dimensions = '3D'
        self.l.new(c.outputs[0], t.inputs["Vector"])
        return t.outputs["Value"]

    def rgb_mix(self, fac, a, b):
        m = self.n.new("ShaderNodeMix")
        m.data_type = 'RGBA'
        self._in(m.inputs[0], fac)
        for sock, val in ((m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(val, tuple):
                sock.default_value = val
            else:
                self.l.new(val, sock)
        return m.outputs[2]

    def rgb_scale(self, col, fac):
        m = self.n.new("ShaderNodeMix")
        m.data_type = 'RGBA'
        m.blend_type = 'MULTIPLY'
        m.inputs[0].default_value = 1.0
        if isinstance(col, tuple):
            m.inputs[6].default_value = col
        else:
            self.l.new(col, m.inputs[6])
        c = self.n.new("ShaderNodeCombineColor")
        for i in range(3):
            self._in(c.inputs[i], fac)
        self.l.new(c.outputs[0], m.inputs[7])
        return m.outputs[2]


def srgb(h):
    """'#rrggbb' -> linear RGBA tuple."""
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (out[0], out[1], out[2], 1.0)


def proc_material(name, build):
    """build(nb) -> dict(color=socket, rough=socket, height=socket, height_scale=float)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    nb = NB(mat)
    res = build(nb)
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    nb._in(bsdf.inputs["Base Color"], res["color"])
    nb._in(bsdf.inputs["Roughness"], res["rough"])
    if res.get("height") is not None:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 1.0
        bump.inputs["Distance"].default_value = res.get("height_scale", 0.001)
        nb._in(bump.inputs["Height"], res["height"])
        nt.links.new(bump.outputs[0], bsdf.inputs["Normal"])
    if res.get("sheen"):
        bsdf.inputs["Sheen Weight"].default_value = res["sheen"]
    return mat


# ----------------------------------------------------------------------------- bake
def setup_cycles(samples=16):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev
                prefs.get_devices()
                if any(d.type == dev for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == dev
                    sc.cycles.device = 'GPU'
                    break
            except Exception:
                continue
    except Exception as ex:
        log("GPU setup failed, CPU", ex)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = False
    return sc


def bake_maps(ob, mat, base, res=TEX_RES, sheen=0.1, ss=1):
    """Bake color / roughness / normal of the procedural material to PNGs next to the FBX.
    ss=2: bake at 2x and box-filter down (Cycles bakes one point per texel, no anti-aliasing ->
    a fine knit pattern aliases into moire). Returns the final image material."""
    import numpy as np
    final_res = res
    res = res * ss
    setup_cycles(8)
    sc = bpy.context.scene
    sc.render.bake.margin = 12
    try:   # round 2: fill margins from the faces across the seam -> no colour / normal step at UV seams
        sc.render.bake.margin_type = 'ADJACENT_FACES'
    except Exception:
        pass
    out = {}
    for kind, cs, btype in (("BaseColor", "sRGB", "DIFFUSE"), ("Roughness", "Non-Color", "ROUGHNESS"),
                            ("Normal", "Non-Color", "NORMAL")):
        img = bpy.data.images.new(f"T_{base}_{kind}", res, res, alpha=False, float_buffer=False)
        img.colorspace_settings.name = cs
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        mat.node_tree.nodes.active = node
        select_only(ob)
        t0 = time.time()
        if btype == "DIFFUSE":
            sc.render.bake.use_pass_direct = False
            sc.render.bake.use_pass_indirect = False
            sc.render.bake.use_pass_color = True
            bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=12, use_clear=True)
        elif btype == "NORMAL":
            bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT', margin=12, use_clear=True)
        else:
            bpy.ops.object.bake(type=btype, margin=12, use_clear=True)
        if kind == "BaseColor":
            import numpy as np
            a = np.empty(res * res * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(-1, 4)[:, :3]
            m = a[(a.sum(1) > 0.003)].mean(0)
            log("albedo mean (sRGB 0-255):", [round(float(x) * 255) for x in m])
        if ss > 1:
            a = np.empty(res * res * 4, dtype=np.float32)
            img.pixels.foreach_get(a)
            a = a.reshape(final_res, ss, final_res, ss, 4).mean(axis=(1, 3))
            if kind == "Normal":
                n = a[..., :3] * 2 - 1
                n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
                a[..., :3] = n * 0.5 + 0.5
            bpy.data.images.remove(img)
            img = bpy.data.images.new(f"T_{base}_{kind}", final_res, final_res, alpha=False, float_buffer=False)
            img.colorspace_settings.name = cs
            img.pixels.foreach_set(a.ravel())
            del a
        if kind == "Normal":
            clean_normal(img)
        path = os.path.join(OUT_DIR, f"T_{base}_{kind}.png")
        img.filepath_raw = path
        img.file_format = 'PNG'
        img.save()
        mat.node_tree.nodes.remove(node)
        out[kind] = path
        log("baked", kind, "%.1fs" % (time.time() - t0))
    return image_material(f"M_{base}", out, sheen)


def clean_normal(img, max_tilt=0.55):
    """Fix bake outliers (tiny / flipped UV triangles): limit tilt, renormalise."""
    import numpy as np
    w, h = img.size
    a = np.empty(w * h * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(-1, 4)
    n = a[:, :3] * 2 - 1
    xy = n[:, :2]
    l = np.linalg.norm(xy, axis=1)
    bad = (n[:, 2] < 0.3) | ~np.isfinite(l)
    xy[bad] = 0
    l = np.linalg.norm(xy, axis=1)
    f = np.where(l > max_tilt, max_tilt / np.maximum(l, 1e-6), 1.0)
    xy *= f[:, None]
    z = np.sqrt(np.clip(1 - (xy ** 2).sum(1), 0, 1))
    n = np.concatenate([xy, z[:, None]], 1)
    a[:, :3] = n * 0.5 + 0.5
    img.pixels.foreach_set(a.ravel())
    img.update()
    log("normal clean: outliers", int(bad.sum()))


def image_material(name, paths, sheen=0.1):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    def tex(p, cs):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(p, check_existing=True)
        n.image.colorspace_settings.name = cs
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
        nt.links.new(uvn.outputs[0], n.inputs[0])
        return n
    c = tex(paths["BaseColor"], "sRGB")
    nt.links.new(c.outputs[0], bsdf.inputs["Base Color"])
    r = tex(paths["Roughness"], "Non-Color")
    nt.links.new(r.outputs[0], bsdf.inputs["Roughness"])
    n = tex(paths["Normal"], "Non-Color")
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "UVMap"
    nt.links.new(n.outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], bsdf.inputs["Normal"])
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Roughness"].default_value = 0.6
    return mat


# ----------------------------------------------------------------------------- finishing
def rim_thickness(ob, t):
    m = ob.modifiers.new("rim", 'SOLIDIFY')
    m.thickness = t
    m.offset = -1.0
    m.use_rim = True
    m.use_rim_only = True
    m.use_even_offset = True
    return apply_modifiers(ob)


def make_buttons(points, normals, radius, thick, name, mat, holes=4):
    """Flat sewing buttons: rim, slightly domed face, holes as dents (geometry, ~60 tris each)."""
    bm = bmesh.new()
    uvname = "UVMap"
    for p, n in zip(points, normals):
        n = n.normalized()
        t = n.orthogonal().normalized()
        b = n.cross(t)
        seg = 12
        rings = [(1.0, 0.0), (1.0, thick), (0.8, thick * 1.15), (0.55, thick * 0.85), (0.0, thick * 0.8)]
        vs = []
        for rf, h in rings[:-1]:
            ring = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                ring.append(bm.verts.new(p + (t * math.cos(a) + b * math.sin(a)) * radius * rf + n * h))
            vs.append(ring)
        cen = bm.verts.new(p + n * rings[-1][1])
        for r in range(len(vs) - 1):
            for i in range(seg):
                j = (i + 1) % seg
                bm.faces.new((vs[r][i], vs[r][j], vs[r + 1][j], vs[r + 1][i]))
        for i in range(seg):
            bm.faces.new((vs[-1][i], vs[-1][(i + 1) % seg], cen))
    ob = bm_to_object(bm, name)
    bm.free()
    ob.data.uv_layers.new(name="UVMap")
    ob.data.uv_layers.new(name="KnitUV")
    ob.data.materials.append(mat)
    shade_smooth(ob)
    return ob


def export(ob, base):
    blend = os.path.join(OUT_DIR, base + ".blend")
    fbx = os.path.join(OUT_DIR, base + ".fbx")
    select_only(ob)
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={'MESH'},
                             apply_scale_options='FBX_SCALE_NONE', mesh_smooth_type='FACE',
                             use_tspace=True, add_leaf_bones=False, bake_anim=False,
                             path_mode='STRIP', axis_forward='-Z', axis_up='Y')
    for img in bpy.data.images:
        if img.filepath:
            img.filepath = bpy.path.relpath(img.filepath_raw or img.filepath, start=OUT_DIR) if False else img.filepath
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    log("saved", blend, fbx, "tris", tri_count(ob))
    return blend, fbx


def write_stats(base, stats):
    p = os.path.join(OUT_DIR, base + "_stats.json")
    with open(p, "w") as f:
        json.dump(stats, f, indent=1)
