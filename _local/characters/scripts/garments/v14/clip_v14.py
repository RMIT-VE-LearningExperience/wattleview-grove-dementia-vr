"""v14 clip proof: put a garment blend into the real Unreal poses (ue_poses/pose_fNNNN.json) and render the
Studio_Capture camera views (and offset cameras), in REAL, ID and SKIN-marker modes.
blender -b --factory-startup -P clip_v14.py -- --blend <file.blend> --out <dir> [--frames 0,311] [--modes real,id,skin]
       [--offsets 1] [--scale 1.0] [--close 1] [--cardigan <other.blend to take the Cardigan from>]"""
import bpy, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C
import uepose as U
import v14lib as L

A_ = C.args(); t0 = time.time()
OUT = os.path.abspath(A_["out"]); os.makedirs(OUT, exist_ok=True)   # absolute: Blender reads '..' against the blend
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A_["blend"]))
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]; fit = bpy.data.objects.get("FitBody")
bl = bpy.data.objects["Blouse"]; car = bpy.data.objects["Cardigan"]; tr = bpy.data.objects.get("Trousers")
head = bpy.data.objects.get("FaceHead"); face = bpy.data.objects.get("FaceRef")
C.reset_pose(arm)
L.skin_face(arm, head)
FR = [int(x) for x in A_.get("frames", ",".join(map(str, U.FRAMES))).split(",")]
MODES = A_.get("modes", "real,id").split(",")
SCL = float(A_.get("scale", 1.0))
sc = L.scene(900)
skin = L.skin_mats([body, fit, head, face])
for o in (fit, face):
    if o is not None: o.hide_render = True
body.hide_render = False; body.hide_viewport = False   # the MetaHuman body is saved hidden in the build blend
camd = bpy.data.cameras.new("Clip"); cam = bpy.data.objects.new("Clip", camd); sc.collection.objects.link(cam)
sc.camera = cam
LOG = {"frames": {}}

# calibration on the first frame
P = U.load(FR[0]); mats = U.bl_bone_mats(U.comp(P))
B, e_mean, e_max = U.calibrate(arm, mats)
LOG["B"] = B[:3, :3].tolist(); LOG["calib_child_head_err_cm"] = [round(e_mean * 100, 4), round(e_max * 100, 4)]
C.log("calib B", B[:3, :3].tolist(), "err mean/max cm", e_mean * 100, e_max * 100)
# check against the UE bind pose: S M_ref S @ B must equal the Blender rest matrix of every bone
REF = json.load(open(os.path.join(U.PDIR, "pose_ref.json")))
rmats = U.bl_bone_mats(REF); dl, da = [], []
for b in arm.data.bones:
    if b.name not in rmats: continue
    Mr = rmats[b.name] @ B; Mb = np.array(b.matrix_local)
    dl.append(np.linalg.norm(Mr[:3, 3] - Mb[:3, 3]) * 100)
    da.append(math.degrees(math.acos(max(-1, min(1, (np.trace(Mr[:3, :3].T @ Mb[:3, :3]) - 1) / 2)))))
LOG["ref_vs_blender_rest"] = {"loc_cm_max": round(max(dl), 4), "rot_deg_max": round(max(da), 4), "n": len(dl)}
C.log("ref check", LOG["ref_vs_blender_rest"])
OFFS = [("c", 0, 0)]
if A_.get("offsets") == "1":
    OFFS += [("L15", 15, 0), ("R15", -15, 0), ("U10", 0, 10), ("D10", 0, -10)]


def orbit(cam, aim, dyaw, dpitch):
    """turn the camera about the aim point: yaw about world Z, pitch about the camera right axis."""
    if dyaw == 0 and dpitch == 0: return
    M = cam.matrix_world.copy(); p = M.translation - aim
    Rz = Matrix.Rotation(math.radians(dyaw), 4, 'Z')
    right = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Rx = Matrix.Rotation(math.radians(dpitch), 4, right)
    R = Rz @ Rx
    cam.matrix_world = Matrix.Translation(aim) @ R @ Matrix.Translation(p) @ M.to_3x3().to_4x4()


def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); return path


for f in FR:
    P = U.load(f); mats = U.bl_bone_mats(U.comp(P))
    U.apply(arm, mats, B)
    hd = np.array(arm.pose.bones["head"].head); ue = np.array(next(b for b in U.comp(P)["bones"] if b["name"] == "head")["loc"])
    pos, fwd = U.set_camera(P, cam, sc, SCL)
    aim = Vector(U.world_to_bl(P, P["camera"]["aim_point"]))
    LOG["frames"][f] = {"head_bl_m": hd.round(4).tolist(), "head_ue_cm": ue.tolist(), "cam_bl": np.round(pos, 4).tolist()}
    M0 = cam.matrix_world.copy()
    for on, dy, dp in OFFS:
        cam.matrix_world = M0; orbit(cam, aim, dy, dp)
        for md in MODES:
            if md == "real":
                L.emission_mode(False); sc.render.resolution_x = int(1920 * SCL); sc.render.resolution_y = int(1080 * SCL)
                L.paint(L.REAL, "#c9b29c")
            elif md == "id":
                L.emission_mode(True); L.paint(L.IDC, "#00ff00")
            elif md == "skin":
                L.emission_mode(True); L.paint(L.REAL, "#00ff00")
            render(os.path.join(OUT, "f%04d_%s_%s.png" % (f, on, md)))
    cam.matrix_world = M0
    C.log("frame", f, "done")
json.dump(LOG, open(os.path.join(OUT, "clip_log.json"), "w"), indent=1)
C.log("DONE", round(time.time() - t0, 1))
