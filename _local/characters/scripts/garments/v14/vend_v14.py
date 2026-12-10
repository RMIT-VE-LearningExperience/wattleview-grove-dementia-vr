"""close view of the far collar end at the V (her right), seen from her left-front like the UE clip camera.
blender -b --factory-startup -P vend_v14.py -- --blend <abs> --out <abs dir> [--frames rest,0,156] [--dist 0.30]"""
import bpy, os, sys, math, time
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
C.reset_pose(arm); L.skin_face(arm, head)
sc = L.scene(900); L.skin_mats([body, fit, head, face])
for o in (fit, face):
    if o is not None: o.hide_render = True
body.hide_render = False; body.hide_viewport = False
camd = bpy.data.cameras.new("VE"); camd.lens = 50; camd.clip_start = 0.01
cam = bpy.data.objects.new("VE", camd); sc.collection.objects.link(cam); sc.camera = cam
D = float(A_.get("dist", 0.30)); B = None


def bw(n): return arm.matrix_world @ arm.pose.bones[n].matrix
def rw(n): return arm.matrix_world @ arm.data.bones[n].matrix_local


def look(pos, aim, up=Vector((0, 0, 1))):
    d = (aim - pos).normalized(); r = d.cross(up).normalized(); u = r.cross(d)
    M = Matrix((r, u, -d)).transposed().to_4x4(); M.translation = pos; cam.matrix_world = M


for f in A_.get("frames", "rest,0,156").split(","):
    if f == "rest": C.reset_pose(arm)
    else:
        P = U.load(int(f)); mats = U.bl_bone_mats(U.comp(P))
        if B is None: B = U.calibrate(arm, mats)[0]
        U.apply(arm, mats, B)
    bpy.context.view_layer.update()
    Rs = bw("spine_05").to_3x3() @ rw("spine_05").to_3x3().inverted()
    fwd = Rs @ Vector((0, -1, 0)); lft = Rs @ Vector((1, 0, 0)); up = Rs @ Vector((0, 0, 1))
    nk = bw("neck_01").translation
    aim = nk + fwd * 0.07 - lft * 0.025 - up * 0.04
    for nm, dv in (("vend_a", lft * 0.6 + fwd * 0.75 + up * 0.15), ("vend_b", -lft * 0.2 + fwd * 1.0 + up * 0.1)):
        look(aim + dv.normalized() * D, aim)
        for md in ("real", "id"):
            if md == "real": L.emission_mode(False); L.paint(L.REAL, "#c9b29c")
            else: L.emission_mode(True); L.paint(L.IDC, "#00ff00")
            sc.render.filepath = os.path.join(OUT, "%s_%s_%s.png" % (f if f == "rest" else "f%04d" % int(f), nm, md))
            bpy.ops.render.render(write_still=True)
C.log("DONE", round(time.time() - t0, 1))
