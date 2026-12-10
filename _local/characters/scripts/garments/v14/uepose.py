"""v14: load the Unreal pose dumps (helper P14, garments/v14/ue_poses/pose_fNNNN.json) into the Blender rig.
UE: left-handed, Z-up, cm, component space. Blender: right-handed, Z-up, m. Conversion: y -> -y, x0.01.
A UE component-space bone matrix M_ue maps to Blender as  S M_ue S  (S = diag(1,-1,1)), times a constant
bone-axis correction B (found by calibration: the parent delta must carry the child head to its posed place)."""
import bpy, os, json, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion

S3 = np.diag([1.0, -1.0, 1.0])
HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
PDIR = os.path.join(CHAR, "garments", "v14", "ue_poses")
FRAMES = [0, 48, 96, 156, 192, 216, 240, 264, 288, 296, 304, 311]


def qmat(q):
    """UE quat [x, y, z, w] -> 3x3 (standard formula)."""
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def load(f):
    return json.load(open(os.path.join(PDIR, "pose_f%04d.json" % f)))


def comp(P, owner="R3N", name="Body"):
    for c in P["components"]:
        if c["owner"] == owner and (name is None or c["component"] == name):
            return c
    raise KeyError(owner)


def bl_bone_mats(c):
    """{bone: 4x4 numpy, Blender armature space (m), without the B correction}"""
    out = {}
    for b in c["bones"]:
        M = np.eye(4)
        M[:3, :3] = S3 @ qmat(b["quat"]) @ np.diag(b.get("scale", [1, 1, 1])) @ S3
        M[:3, 3] = S3 @ np.array(b["loc"]) * 0.01
        out[b["name"]] = M
    return out


def axis_rots():
    R = []
    import itertools
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            M = np.zeros((3, 3))
            for i in range(3): M[i, perm[i]] = sg[i]
            if np.linalg.det(M) > 0: R.append(M)
    return R


def calibrate(arm, mats):
    """pick the constant B (3x3) with the smallest child-head error; returns B, err_cm (mean), err_cm (max)."""
    rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
    best = None
    for Bc in axis_rots():
        B = np.eye(4); B[:3, :3] = Bc; errs = []
        for b in arm.data.bones:
            if b.parent is None or b.name not in mats or b.parent.name not in mats: continue
            D = mats[b.parent.name] @ B @ np.linalg.inv(rest[b.parent.name])
            h = D @ np.append(rest[b.name][:3, 3], 1)
            errs.append(np.linalg.norm(h[:3] - mats[b.name][:3, 3]))
        e = float(np.mean(errs))
        if best is None or e < best[1]: best = (B, e, float(np.max(errs)))
    return best


def apply(arm, mats, B):
    """set every pose bone so that its armature-space matrix = mats[n] @ B (parents first)."""
    Mw = arm.matrix_world
    rest = {b.name: b.matrix_local.copy() for b in arm.data.bones}
    posed = {}
    for b in arm.data.bones:   # bones are listed parents first in the FBX import order; check
        pass
    order = []
    def walk(b):
        order.append(b)
        for c in b.children: walk(c)
    for b in arm.data.bones:
        if b.parent is None: walk(b)
    for b in order:
        pb = arm.pose.bones[b.name]
        pb.rotation_mode = 'QUATERNION'
        if b.name in mats:
            Mp = Matrix((mats[b.name] @ B).tolist())
        else:   # not in the dump: follow the parent rigidly
            Mp = posed[b.parent.name] @ rest[b.parent.name].inverted() @ rest[b.name] if b.parent else rest[b.name]
        posed[b.name] = Mp
        if b.parent is None:
            basis = rest[b.name].inverted() @ Mp
        else:
            basis = (rest[b.parent.name].inverted() @ rest[b.name]).inverted() @ posed[b.parent.name].inverted() @ Mp
        pb.matrix_basis = basis
    bpy.context.view_layer.update()


def world_to_bl(P, p_world, c=None):
    """UE world point (cm) -> Blender component space (m)."""
    c = c or comp(P)
    Rw = qmat(c["world"]["quat"]); tw = np.array(c["world"]["loc"])
    pc = Rw.T @ (np.array(p_world) - tw)
    return S3 @ pc * 0.01


def world_dir_to_bl(P, d, c=None):
    c = c or comp(P)
    return S3 @ (qmat(c["world"]["quat"]).T @ np.array(d))


def set_camera(P, cam, sc=None, scale_res=1.0):
    """Blender camera = the UE Studio_Capture camera (H-FOV, 1920x1080)."""
    k = P["camera"]
    Rc = qmat(k["component_world"]["quat"])
    pos = world_to_bl(P, k["component_world"]["loc"])
    fwd = world_dir_to_bl(P, Rc @ np.array([1.0, 0, 0])); up = world_dir_to_bl(P, Rc @ np.array([0, 0, 1.0]))
    fwd /= np.linalg.norm(fwd); up -= fwd * fwd.dot(up); up /= np.linalg.norm(up)
    X = np.cross(fwd, up)
    M = np.eye(4); M[:3, 0] = X; M[:3, 1] = up; M[:3, 2] = -fwd; M[:3, 3] = pos
    cam.matrix_world = Matrix(M.tolist())
    cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.angle = math.radians(k["fov_angle_deg_horizontal"])
    cam.data.clip_start = 0.05; cam.data.clip_end = 20
    sc = sc or bpy.context.scene
    sc.render.resolution_x = int(k["resolution"][0] * scale_res); sc.render.resolution_y = int(k["resolution"][1] * scale_res)
    sc.render.resolution_percentage = 100
    return pos, fwd
