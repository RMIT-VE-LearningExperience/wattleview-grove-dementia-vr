"""v14 shared helpers: face skinning (dump weights), evaluated coords, render scene, paint modes, clip renders."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C
import uepose as U

CHAR = C.CHAR
FACE_X = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face_X.f64")
FACE_W = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face.json")

MARK = {"M_blouse": "#5c8fd6", "M_collar": "#2f5fb0", "M_btn_b": "#ffffff", "M_cardigan": "#e08a3c",
        "M_rib": "#c06a20", "M_btn_c": "#5a3a10", "M_trousers": "#606060", "M_waistband": "#505050"}
REAL = {"M_blouse": "#ece2cf", "M_collar": "#ece2cf", "M_btn_b": "#f4efe6", "M_cardigan": "#b07a7e",
        "M_rib": "#b07a7e", "M_btn_c": "#7a5a60", "M_trousers": "#3a3a3d", "M_waistband": "#3a3a3d"}
# ID mode: cardigan bright red, collar leaf yellow, blouse body cyan, skin green
IDC = {"M_blouse": "#00d0ff", "M_collar": "#ffe000", "M_btn_b": "#ffffff", "M_cardigan": "#ff0000",
       "M_rib": "#c00060", "M_btn_c": "#400000", "M_trousers": "#606060", "M_waistband": "#505050"}


def evco(ob):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); m = e.to_mesh()
    a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
    M = np.array(e.matrix_world); X = a @ M[:3, :3].T + M[:3, 3]; e.to_mesh_clear(); return X


def tree(ob, X=None):
    X = evco(ob) if X is None else X
    return BVHTree.FromPolygons(X.tolist(), [list(p.vertices) for p in ob.data.polygons]), X


def skin_face(arm, ob):
    if ob is None or not os.path.exists(FACE_W): return False
    if any(m.type == 'ARMATURE' for m in ob.modifiers): return True
    Wd = json.load(open(FACE_W)); bones = Wd["bones"]
    UF = np.fromfile(FACE_X).reshape(-1, 3) * np.array([1, -1, 1]) * 0.01
    kd_ = KDTree(len(UF))
    for i, p in enumerate(UF): kd_.insert(Vector(p), i)
    kd_.balance()
    Wmap = {e[0]: e[1] for e in Wd["W"]}; par = Wd.get("parent", [])

    def body_bone(bi):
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
    return True


def scene(res=900):
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    sc = C.setup_render("EEVEE", res, 1.0)
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.3
    return sc


def skin_mats(objs, hexcol="#c9b29c"):
    skin = C.flat_mat("R_skin", hexcol, 0.7)
    for ob in objs:
        if ob is None: continue
        ob.data.materials.clear(); ob.data.materials.append(skin)
        for p in ob.data.polygons: p.material_index = 0
    return skin


def paint(cm, skin=None):
    for m in bpy.data.materials:
        if m.name in cm: C.flat_mat(m.name, cm[m.name], 0.85 if "btn" not in m.name else 0.4)
    if skin is not None and "R_skin" in bpy.data.materials:
        C.flat_mat("R_skin", skin, 0.7)


def emission_mode(on):
    """flat unlit colours (exact ID pixels) for the marker modes."""
    sc = bpy.context.scene
    if on:
        sc.render.engine = 'BLENDER_WORKBENCH'
        sh = sc.display.shading; sh.light = 'FLAT'; sh.color_type = 'MATERIAL'; sh.show_cavity = False
        sc.display.render_aa = '8'
        sc.view_settings.view_transform = 'Standard'
    else:
        sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
