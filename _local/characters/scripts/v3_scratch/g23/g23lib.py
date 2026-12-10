# G20: blouse collar repair. True UE pose (method of g19lib, copied) applied by numpy LBS to body, face, blouse, cardigan.
import bpy, sys, json, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
PJ = P + "export/garments/v17/"
G20 = P + "scripts/v3_scratch/g23/"
G23 = G20
C4 = np.diag([100.0, -100.0, 100.0, 1.0]); C4i = np.linalg.inv(C4)


def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def tm(b):
    M = np.eye(4); M[:3, :3] = q2m(b["quat"]) * np.array(b.get("scale", [1, 1, 1]))[None, :]; M[:3, 3] = b["loc"]; return M


def skin_mats(frame):
    R = {b["name"]: tm(b) for b in json.load(open(PJ + "ue_refpose.json"))["bones"]}
    if frame is None:
        return {n: np.eye(4) for n in R}
    Q = {b["name"]: tm(b) for b in json.load(open(PJ + "ue_pose_v3n_f%d.json" % frame))["bones"]}
    return {n: C4i @ Q[n] @ np.linalg.inv(R[n]) @ C4 for n in R}


def coords(ob):
    a = np.zeros(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", a)
    X = a.reshape(-1, 3); M = np.array(ob.matrix_world); return X @ M[:3, :3].T + M[:3, 3]


def weights(ob):
    gi = {g.index: g.name for g in ob.vertex_groups}
    rows = []
    for v in ob.data.vertices:
        rows.append([(gi[g.group], g.weight) for g in v.groups if g.weight > 0])
    return rows


def lbs(V, W, S):
    """V world rest (m), W per-vertex list (bone, w), S dict bone -> 4x4 world skin matrix."""
    X = np.zeros_like(V); ws = np.zeros(len(V))
    names = sorted({n for r in W for n, _ in r if n in S})
    idx = {n: i for i, n in enumerate(names)}
    Wm = np.zeros((len(V), len(names)))
    for i, r in enumerate(W):
        for n, w in r:
            if n in idx:
                Wm[i, idx[n]] += w
    for n, j in idx.items():
        w = Wm[:, j]; k = w > 0
        if k.any():
            M = S[n]; X[k] += w[k, None] * (V[k] @ M[:3, :3].T + M[:3, 3])
    ws = Wm.sum(1); ws[ws == 0] = 1
    return X / ws[:, None], Wm, names


def lbs_mats(Wm, names, S):
    """per-vertex blended 4x4 (for inverse LBS)."""
    A = np.zeros((Wm.shape[0], 4, 4))
    for j, n in enumerate(names):
        A += Wm[:, j, None, None] * S[n][None]
    s = Wm.sum(1); s[s == 0] = 1
    return A / s[:, None, None]


def tris(ob):
    me = ob.data; me.calc_loop_triangles()
    return np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64)


def bvh(V, T):
    return BVHTree.FromPolygons([Vector(c) for c in V], [tuple(int(i) for i in t) for t in T])


def import_face(arm):
    """Face FBX -> mesh 'Face' (world rest, m, no modifier) + its weights + face skin correction per bone
    Kf[n] = Bbody[n] @ inv(Bface[n]) so that S_face = S @ Kf (UE leader mode: Q @ inv(Rface))."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=P + "export/MariaElder_R3N_face.fbx", use_anim=False)
    new = [o for o in bpy.data.objects if o not in before]
    farm = next(o for o in new if o.type == 'ARMATURE')
    fm = max((o for o in new if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    for m in fm.modifiers:
        m.show_viewport = False; m.show_render = False
    bpy.context.view_layer.update()
    V = coords(fm); W = weights(fm); T = tris(fm)
    K = {}; dif = 0.0
    for b in farm.data.bones:
        if b.name in arm.data.bones:
            Bf = np.array(farm.matrix_world @ b.matrix_local); Bb = np.array(arm.matrix_world @ arm.data.bones[b.name].matrix_local)
            # normalise scale of the face armature matrix (it may carry 0.01 parent scale)
            for M in (Bf, Bb):
                for c in range(3):
                    M[:3, c] /= np.linalg.norm(M[:3, c])
            K[b.name] = Bb @ np.linalg.inv(Bf)
            if b.name in ("neck_01", "neck_02", "head", "spine_05", "clavicle_l", "clavicle_r"):
                dif = max(dif, float(np.abs(K[b.name] - np.eye(4)).max()))
    # bones of the face that the body skeleton lacks follow their nearest ancestor that the body has
    for b in farm.data.bones:
        if b.name not in K:
            a = b.parent
            while a is not None and not isinstance(K.get(a.name), np.ndarray):
                a = a.parent
            K[b.name] = ("anc", a.name if a else None)
    me = bpy.data.meshes.new("Face"); me.from_pydata(V.tolist(), [], [list(p.vertices) for p in fm.data.polygons]); me.update()
    face = bpy.data.objects.new("Face", me); bpy.context.scene.collection.objects.link(face)
    for o in new:
        bpy.data.objects.remove(o)
    return face, V, W, T, K, dif


def face_S(S, K):
    out = {}
    for n, k in K.items():
        if isinstance(k, tuple):
            a = k[1]
            out[n] = (S[a] @ K[a] if a else np.eye(4)) if MISSING == "anc" else np.eye(4)
        elif n in S:
            out[n] = S[n] @ k
    return out


# ------------------------------------------------------------------ scene
import os
MISSING = os.environ.get("G20_MISSING", "anc")
FRAMES = {"rest": None, "f0": 0, "f150": 150, "f240": 240}


def setup(src_blend=None):
    """Open v16_work.blend, add cardigan v17 and the face. Returns dict tag -> obj, data dict."""
    bpy.ops.wm.open_mainfile(filepath=src_blend or (P + "export/garments/v16/v16_work.blend"))
    arm = bpy.data.objects["root"]
    with bpy.data.libraries.load(P + "export/garments/v17/v17_work.blend") as (src, dst):
        dst.objects = ["Cardigan"]
    c17 = dst.objects[0]; c17.name = "Cardigan17"; bpy.context.scene.collection.objects.link(c17)
    face, FV, FW, FT, K, dif = import_face(arm)
    O = {"body": bpy.data.objects["Body"], "blouse": bpy.data.objects["Blouse"], "card": c17, "face": face, "trou": bpy.data.objects["Trousers"]}
    D = {}
    for t, o in O.items():
        if t == "face":
            D[t] = dict(V=FV, W=FW, T=FT)
        else:
            D[t] = dict(V=coords(o), W=weights(o), T=tris(o))
    D["K"] = K
    return arm, O, D


def pose_all(D, frame, tags=("body", "face", "blouse", "card"), blouseV=None):
    S = skin_mats(frame)
    out = {}
    for t in tags:
        SS = face_S(S, D["K"]) if t == "face" else S
        V = blouseV if (t == "blouse" and blouseV is not None) else D[t]["V"]
        out[t] = lbs(V, D[t]["W"], SS)[0]
    return out


def static_copy(o, name, X):
    me = o.data.copy(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if me.shape_keys:
        ob.shape_key_clear()
    me.vertices.foreach_set("co", np.ascontiguousarray(X, dtype=np.float64).ravel()); me.update()
    return ob


COLS = {"body": (0.95, 0.62, 0.66), "face": (0.76, 0.56, 0.48), "blouse": (0.93, 0.89, 0.80), "card": (0.72, 0.45, 0.50),
        "blouse19": (0.93, 0.89, 0.80), "trou": (0.35, 0.36, 0.40)}


def render_setup(res=900):
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_WORKBENCH'
    sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'OBJECT'; sh.show_cavity = False
    sh.show_shadows = True; sh.shadow_intensity = 0.4; sh.use_world_space_lighting = True; sh.studiolight_rotate_z = math.radians(-30)
    sc.display.render_aa = '8'; sc.display.light_direction = (-0.4, -0.6, 0.7)
    sc.render.resolution_x = res; sc.render.resolution_y = res; sc.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.get("G23Cam")
    if cam is None:
        cd = bpy.data.cameras.new("G23Cam"); cam = bpy.data.objects.new("G23Cam", cd); sc.collection.objects.link(cam)
    sc.camera = cam
    return cam


def shoot(path, center, az, elev, dist=0.9, lens=85):
    sc = bpy.context.scene; cam = sc.camera
    a = math.radians(az); e = math.radians(elev)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(center) + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.type = 'PERSP'; cam.data.lens = lens; cam.data.clip_start = 0.01; cam.data.clip_end = 20
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def load_px(path):
    im = bpy.data.images.load(path); w, h = im.size
    a = np.array(im.pixels[:]).reshape(h, w, 4); bpy.data.images.remove(im); return a


def resize_h(a, h):
    H, W = a.shape[:2]; w = int(round(W * h / H))
    yi = (np.arange(h) * H / h).astype(int); xi = (np.arange(w) * W / w).astype(int)
    return a[yi][:, xi]


def sbs(arrs, out, h=900, gap=8):
    arrs = [resize_h(a, h) for a in arrs]
    W = sum(a.shape[1] for a in arrs) + gap * (len(arrs) - 1)
    O = np.ones((h, W, 4)); x = 0
    for a in arrs:
        O[:, x:x + a.shape[1]] = a; x += a.shape[1] + gap
    im = bpy.data.images.new("sbs", W, h, alpha=True); im.pixels.foreach_set(O.ravel().astype(np.float32))
    im.filepath_raw = out; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
