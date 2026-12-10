# G19: apply the true editor pose (UE component space, cm, left-handed) to the Blender rig.
# Blender world (m) -> UE component (cm): p_u = C p_b, C = diag(100, -100, 100). Proven by bone-head fit (resid 2e-5 cm).
import bpy, json, numpy as np
from mathutils import Matrix
P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
PJ = P + "export/garments/v17/"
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
    Q = {b["name"]: tm(b) for b in json.load(open(PJ + "ue_pose_v3n_f%d.json" % frame))["bones"]}
    return {n: C4i @ Q[n] @ np.linalg.inv(R[n]) @ C4 for n in R}


def set_ue_pose(arm, frame):
    S = skin_mats(frame)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()
    depth = {}
    for b in arm.data.bones:
        d = 0; p = b.parent
        while p: d += 1; p = p.parent
        depth[b.name] = d
    for lvl in range(max(depth.values()) + 1):
        for pb in arm.pose.bones:
            if depth[pb.name] == lvl and pb.name in S:
                pb.matrix = Matrix((S[pb.name] @ np.array(pb.bone.matrix_local)).tolist())
        bpy.context.view_layer.update()
    return S


def check_pose(arm, S):
    err = 0.0
    for pb in arm.pose.bones:
        if pb.name in S:
            M = np.array(pb.matrix) @ np.linalg.inv(np.array(pb.bone.matrix_local))
            err = max(err, float(np.abs(M - S[pb.name]).max()))
    return err
