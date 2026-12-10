"""v14 pass-2 proof: close views of the hem (front, her left, her right) and both cuffs, at rest and in UE poses.
blender -b --factory-startup -P p2shots_v14.py -- --blend <file.blend> --out <abs dir> [--frames rest,0,240] [--modes real,id]
Cameras follow the posed bones (pelvis for the hem, hand for the cuffs)."""
import bpy, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C
import uepose as U
import v14lib as L

A_ = C.args(); t0 = time.time()
OUT = os.path.abspath(A_["out"]); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A_["blend"]))
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]; fit = bpy.data.objects.get("FitBody")
head = bpy.data.objects.get("FaceHead"); face = bpy.data.objects.get("FaceRef")
C.reset_pose(arm)
L.skin_face(arm, head)
FR = A_.get("frames", "rest,0,240").split(",")
C.log("objs", [(o.name, o.hide_render, len(o.data.vertices)) for o in bpy.data.objects if o.type == "MESH"])
MODES = A_.get("modes", "real,id").split(",")
sc = L.scene(900)
L.skin_mats([body, fit, head, face])
for o in (fit, face):
    if o is not None: o.hide_render = True
body.hide_render = False; body.hide_viewport = False   # the MetaHuman body is saved hidden in the build blend
camd = bpy.data.cameras.new("P2"); camd.lens = 50; camd.clip_start = 0.02
cam = bpy.data.objects.new("P2", camd); sc.collection.objects.link(cam); sc.camera = cam
sc.render.resolution_x = 900; sc.render.resolution_y = 900
B = None


def bone_w(n):
    pb = arm.pose.bones[n]; return arm.matrix_world @ pb.matrix


def rest_w(n):
    return arm.matrix_world @ arm.data.bones[n].matrix_local


def look(pos, aim, up=Vector((0, 0, 1))):
    d = (aim - pos).normalized(); r = d.cross(up).normalized(); u = r.cross(d)
    M = Matrix((r, u, -d)).transposed().to_4x4(); M.translation = pos; cam.matrix_world = M


def shots_collar():
    """close views of the collar: both shoulders, the front and the nape (frame from the posed spine_05 / neck)"""
    Rs = (bone_w("spine_05").to_3x3() @ rest_w("spine_05").to_3x3().inverted())
    fwd = Rs @ Vector((0, -1, 0)); lft = Rs @ Vector((1, 0, 0)); up = Rs @ Vector((0, 0, 1))
    nk = bone_w("neck_01").translation
    S = [("collar_front", nk + fwd * 0.55 + up * 0.08, nk + fwd * 0.03 - up * 0.03),
         ("nape", nk - fwd * 0.55 + up * 0.12, nk - fwd * 0.03),
         ("shoulder_l", nk + (lft * 0.8 + fwd * 0.45 + up * 0.35).normalized() * 0.55, nk + lft * 0.07 - up * 0.01),
         ("shoulder_r", nk + (-lft * 0.8 + fwd * 0.45 + up * 0.35).normalized() * 0.55, nk - lft * 0.07 - up * 0.01)]
    return S


def shots():
    """(name, pos, aim) list from the current pose"""
    if A_.get("set") == "collar": return shots_collar()
    if A_.get("set") == "full":
        a0 = Vector((0, 0, 0.83)); R = []
        for nm, az in (("full_front", 0), ("full_q34_left", 40), ("full_q34_right", -40)):
            t = math.radians(az); d = Vector((math.sin(t), -math.cos(t), 0))
            R.append((nm, a0 + d * 2.8 + Vector((0, 0, 0.05)), a0))
        return R
    Rp = (bone_w("pelvis").to_3x3() @ rest_w("pelvis").to_3x3().inverted())
    fwd = (Rp @ Vector((0, -1, 0))); fwd.z = 0; fwd.normalize()
    lft = (Rp @ Vector((1, 0, 0))); lft.z = 0; lft.normalize()
    Mp = bone_w("pelvis") @ rest_w("pelvis").inverted()
    aimh = Mp @ Vector((0, -0.12, 0.785))
    S = [("hem_front", aimh + fwd * 0.75 + Vector((0, 0, 0.12)), aimh),
         ("hem_left", aimh + (lft * 0.8 + fwd * 0.35).normalized() * 0.75 + Vector((0, 0, 0.1)), aimh - fwd * 0.03 + lft * 0.1),
         ("hem_right", aimh + (-lft * 0.8 + fwd * 0.35).normalized() * 0.75 + Vector((0, 0, 0.1)), aimh - fwd * 0.03 - lft * 0.1)]
    for s, sg in (("l", 1), ("r", -1)):
        hw = bone_w("hand_" + s).translation; ew = bone_w("lowerarm_" + s).translation
        a = (hw - ew).normalized(); aim = hw - a * 0.04
        side = lft * sg
        dirn = (fwd * 0.8 + side * 0.6); dirn = (dirn - a * a.dot(dirn)).normalized()
        S.append(("cuff_" + s, aim + dirn * 0.40 + Vector((0, 0, 0.04)), aim))
        dirn2 = (fwd * 0.7 - side * 0.2 - Vector((0, 0, 0.5))); dirn2 = (dirn2 - a * a.dot(dirn2)).normalized()
        S.append(("cuffin_" + s, aim + dirn2 * 0.35 + a * 0.06, aim))
    return S


for f in FR:
    if f == "rest":
        C.reset_pose(arm)
    else:
        P = U.load(int(f)); mats = U.bl_bone_mats(U.comp(P))
        if B is None: B = U.calibrate(arm, mats)[0]
        U.apply(arm, mats, B)
    bpy.context.view_layer.update()
    for nm, pos, aim in shots():
        look(pos, aim)
        for md in MODES:
            if md == "real":
                L.emission_mode(False); L.paint(L.REAL, "#c9b29c")
            elif md == "id":
                L.emission_mode(True); L.paint(L.IDC, "#00ff00")
            sc.render.filepath = os.path.join(OUT, "%s_%s_%s.png" % (f if f == "rest" else "f%04d" % int(f), nm, md))
            bpy.ops.render.render(write_still=True)
    C.log("frame", f, "done")
C.log("DONE", round(time.time() - t0, 1))
