"""Neutral studio check renders of the body + every garment .blend in garments/Maria.
Run: blender -b -P render_check.py -- [--body PATH] [--only trousers,cardigan] [--tag NAME] [--samples 64]
Writes drafts/garments/<tag>_<view>.png ; compose with compose_sheet.py (system Python + PIL)."""
import bpy, math, os, sys, glob
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

A = G.args()
G.reset_scene()
body, L = G.load_body(A.get("body"))
tag = A.get("tag", "Maria_outfit")
only = A.get("only")
order = A.get("order", "Maria_Trousers,Maria_Blouse,Maria_Cardigan").split(",")
for base in order:
    if only and not any(k.lower() in base.lower() for k in only.split(",")):
        continue
    p = os.path.join(G.OUT_DIR, base + ".blend")
    if not os.path.exists(p):
        continue
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n != "Body" and not n.startswith("Body")]
    for o in dst.objects:
        if o is not None and o.type == 'MESH':
            bpy.context.scene.collection.objects.link(o)
            G.log("loaded", o.name, G.tri_count(o))

sc = G.setup_cycles(int(A.get("samples", 96)))
if A.get("cpu"):            # round 3: keep the GPU free for the Unreal Editor
    sc.cycles.device = 'CPU'
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = max(2, (os.cpu_count() or 4) - 2)
if A.get("scale"):
    sc.render.resolution_percentage = int(A.get("scale"))
sc.cycles.use_denoising = True
try:
    sc.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
# round 2: true colour. Standard view transform, white lights, exposure calibrated on an 18 % grey card
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.view_settings.exposure = 0.0
sc.view_settings.gamma = 1.0
w = bpy.data.worlds.new("W")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.18, 0.18, 0.185, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.35
sc.world = w
# floor
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0.0))
fl = bpy.context.active_object
fm = bpy.data.materials.new("Floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.32, 0.32, 0.33, 1)
fm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
fl.data.materials.append(fm)
# body skin-ish neutral
for m in body.data.materials:
    pass


def area(name, loc, energy, size, target=(0, 0, 1.0)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc)
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return o


MAIN = [area("Key", (-1.6, -2.4, 2.3), 230, 1.6),
        area("Fill", (2.2, -1.8, 1.4), 80, 2.2),
        area("Rim", (0.6, 2.6, 2.4), 150, 1.4)]
SOFT = []


def soft_lights(t, side):
    """Close views at 0.5 m: large soft front light + side light (folds read), same irradiance as the main key
    so the grey-card exposure still holds. side = -1 light from her right, +1 from her left."""
    for o in SOFT:
        bpy.data.objects.remove(o)
    SOFT.clear()
    t = Vector(t)
    SOFT.append(area("SoftFront", tuple(t + Vector((0.15 * side, -0.85, 0.30))), 21, 1.0, tuple(t)))
    SOFT.append(area("SoftSide", tuple(t + Vector((0.85 * side, -0.25, 0.15))), 12, 0.8, tuple(t)))
    for o in MAIN:
        o.hide_render = True


def main_lights():
    for o in SOFT:
        bpy.data.objects.remove(o)
    SOFT.clear()
    for o in MAIN:
        o.hide_render = False

cam_d = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam


def shoot(name, loc, target, lens, res):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = lens
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(G.DRAFT_DIR, f"{tag}_{name}.png")
    bpy.ops.render.render(write_still=True)
    G.log("render", sc.render.filepath)


def calibrate():
    """Grey card (albedo 0.18) at chest height facing -Y; set exposure so it renders linear 0.18."""
    bpy.ops.mesh.primitive_plane_add(size=0.12, location=(0, -0.45, 1.0), rotation=(math.radians(90), 0, 0))
    card = bpy.context.active_object
    cm = bpy.data.materials.new("Grey18"); cm.use_nodes = True
    bs = cm.node_tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.18, 0.18, 0.18, 1)
    bs.inputs["Roughness"].default_value = 1.0
    card.data.materials.append(cm)
    cam.location = (0, -D, 1.0)
    cam.rotation_euler = (Vector((0, -0.45, 1.0)) - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
    cam_d.lens = 2400
    sc.render.resolution_x = sc.render.resolution_y = 32
    ff = sc.render.image_settings.file_format
    sc.render.image_settings.file_format = 'OPEN_EXR'
    p = os.path.join(G.DRAFT_DIR, "_calib.exr")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    sc.render.image_settings.file_format = ff
    img = bpy.data.images.load(p)
    px = list(img.pixels)
    n = len(px) // 4
    m = sum(px[i * 4 + 1] for i in range(n)) / n
    bpy.data.images.remove(img)
    os.remove(p)
    bpy.data.objects.remove(card)
    ev = math.log2(0.18 / max(m, 1e-4))
    sc.view_settings.exposure = ev
    G.log("calibration: grey card linear %.4f -> exposure %+.2f EV" % (m, ev))


views = A.get("views", "front,side,back,threequarter,cuff,collar,blousecollar,forearm,rcuff,vneck").split(",")
mid = (0, 0, 0.78)
full = (720, 1280)
D = 4.2
calibrate()
for v in views:
    if v == "front":
        shoot(v, (0, -D, 0.85), mid, 50, full)
    elif v == "side":          # camera on the character's right -> she faces image right (Neda sheet)
        shoot(v, (-D, 0, 0.85), mid, 50, full)
    elif v == "back":
        shoot(v, (0, D, 0.85), mid, 50, full)
    elif v == "threequarter":
        shoot(v, (-D * 0.70, -D * 0.71, 0.9), mid, 50, full)
    elif v == "cuff":          # 0.5 m from the left wrist, slightly above and in front
        W = L["wrist_l"]
        E = L["elbow_l"]
        t = W.lerp(E, 0.3)
        shoot(v, (t.x + 0.30, t.y - 0.38, t.z + 0.12), tuple(t), 50, (900, 900))
    elif v.startswith("cam"):     # cam:x:y:z:tx:ty:tz:lens
        q = [float(k) for k in v.split(":")[1:]]
        shoot(A.get("name", "custom") + v.split(":")[0][3:], tuple(q[0:3]), tuple(q[3:6]), q[6], (900, 900))
    elif v == "collar":
        nb = L["neck_base"]
        t = (nb.x, nb.y - 0.06, nb.z - 0.08)
        shoot(v, (t[0] - 0.12, t[1] - 0.48, t[2] + 0.06), t, 50, (900, 900))
    elif v == "blousecollar":   # 0.38 m from the blouse collar and placket, slightly from her left
        nb = L["neck_base"]
        t = (nb.x, nb.y - 0.075, nb.z - 0.07)
        shoot(v, (t[0] + 0.10, t[1] - 0.36, t[2] + 0.05), t, 50, (900, 900))
    elif v == "forearm":        # player view of her hands, forearms and cuffs: 0.5 m, from in front and above
        W = L["wrist_r"]
        E = L["elbow_r"]
        t = W.lerp(E, 0.35)
        shoot(v, (t.x - 0.08, t.y - 0.42, t.z + 0.26), tuple(t), 35, (900, 900))
    elif v == "rcuff":          # round 2 close view: right cuff with the hand, 0.5 m, soft front + side light
        W = L["wrist_r"]
        E = L["elbow_r"]
        t = W.lerp(E, 0.12)
        soft_lights(t, -1)
        shoot(v, (t.x - 0.22, t.y - 0.42, t.z + 0.14), tuple(t), 50, (900, 900))
        main_lights()
    elif v == "elbow":          # round 3: right elbow at 0.5 m, from her right side and a little behind
        E = L["elbow_r"]
        t = tuple(E)
        soft_lights(t, -1)
        shoot(v, (E.x - 0.44, E.y + 0.18, E.z + 0.10), t, 50, (900, 900))
        main_lights()
    elif v == "hem":            # round 3: trouser hem on the right foot, 0.5 m
        An = L["ankle_r"]
        t = (An.x, An.y - 0.03, An.z + 0.01)
        soft_lights(t, -1)
        shoot(v, (An.x - 0.20, An.y - 0.45, An.z + 0.16), t, 50, (900, 900))
        main_lights()
    elif v == "vneck":          # round 2 close view: blouse collar in the cardigan V, 0.5 m, soft light
        nb = L["neck_base"]
        t = (nb.x, nb.y - 0.07, nb.z - 0.09)
        soft_lights(t, 1)
        shoot(v, (t[0] + 0.12, t[1] - 0.48, t[2] + 0.04), t, 50, (900, 900))
        main_lights()
