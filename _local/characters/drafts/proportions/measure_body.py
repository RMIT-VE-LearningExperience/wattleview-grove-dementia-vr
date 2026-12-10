import bpy, bmesh, math, json, os
from mathutils import Vector, Matrix
ROOT = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters"
FBX = os.path.join(ROOT, "export", "MariaElder_body.fbx")
OUT = os.path.join(ROOT, "drafts", "proportions")
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=FBX, use_anim=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
body = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
bpy.context.view_layer.update()
mw = body.matrix_world
raw = [mw @ v.co for v in body.data.vertices]
rawh = max(p.z for p in raw) - min(p.z for p in raw)
K = 0.01 if rawh > 10 else 1.0


def bone(n):
    b = arm.data.bones[n]
    return (arm.matrix_world @ b.head_local) * K


bones = {b.name: bone(b.name) for b in arm.data.bones}
P = [p * K for p in raw]
fz = min(p.z for p in P)
off = Vector((0, 0, -fz))
P = [p + off for p in P]
bones = {k: v + off for k, v in bones.items()}
foot_raw = {s: bones['foot_' + s].z - off.z for s in 'lr'}
fwd = -1
if 'ball_l' in bones:
    fwd = 1 if bones['ball_l'].y > bones['foot_l'].y else -1
M = {}
M['checks'] = dict(raw_mesh_height=rawh, scale_applied=K, floor_shift_cm=-fz * 100,
                   foot_l_z_cm_before_floor_shift=foot_raw['l'] * 100, foot_r_z_cm_before_floor_shift=foot_raw['r'] * 100,
                   foot_l_z_cm=bones['foot_l'].z * 100, foot_r_z_cm=bones['foot_r'].z * 100,
                   head_bone_z_cm=bones['head'].z * 100, mesh_max_z_cm=max(p.z for p in P) * 100,
                   forward_sign_Y=fwd, left_is_plus_x=bones['upperarm_l'].x > 0)
gname = [g.name for g in body.vertex_groups]
dom = []
for v in body.data.vertices:
    if v.groups:
        g = max(v.groups, key=lambda x: x.weight)
        dom.append(gname[g.group])
    else:
        dom.append('')
armpre = ('upperarm', 'lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')
lowpre = armpre[1:]
isarm = [d.startswith(armpre) for d in dom]
islow = [d.startswith(lowpre) for d in dom]
N = len(P)


def sel(z0, z1, f=None):
    return [i for i in range(N) if z0 <= P[i].z < z1 and (f is None or f(i))]


def hull(pts):
    pts = sorted(set((round(a, 6), round(b, 6)) for a, b in pts))
    if len(pts) < 3:
        return []

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def perim(h):
    return sum(math.dist(h[i], h[(i + 1) % len(h)]) for i in range(len(h))) if h else 0


def torso(i):
    return not isarm[i]


HS = 0.005


def breadth(z, f=torso, xlim=0.30):
    ids = sel(z - HS, z + HS, lambda i: f(i) and abs(P[i].x) < xlim)
    if not ids:
        return None
    return max(P[i].x for i in ids) - min(P[i].x for i in ids)


def circ(z, f=torso, xlim=0.30):
    ids = sel(z - HS, z + HS, lambda i: f(i) and abs(P[i].x) < xlim)
    return perim(hull([(P[i].x, P[i].y) for i in ids]))


bz = lambda n: bones[n].z
top_ids = [i for i in range(N) if abs(P[i].x) < 0.08]
mesh_top = max(P[i].z for i in top_ids)
neck_z = bz('neck_01')
mid_neck = (neck_z + mesh_top) / 2
neck_above_top = neck_z > mesh_top
if neck_above_top:
    mid_neck = mesh_top - 0.02
base_z = min(neck_z, mesh_top - 0.01)
H = {}
H['head_bone'] = bz('head'); H['neck_01_bone'] = neck_z; H['mesh_top_at_neck'] = mesh_top
H['clavicle_l'] = bz('clavicle_l'); H['clavicle_r'] = bz('clavicle_r')
H['upperarm_l'] = bz('upperarm_l'); H['upperarm_r'] = bz('upperarm_r')
acro = {}
for s in 'lr':
    j = bones['upperarm_' + s]
    ids = [i for i in range(N) if abs(P[i].x - j.x) < 0.04 and abs(P[i].y - j.y) < 0.10 and P[i].z > j.z - 0.02]
    k = max(ids, key=lambda i: P[i].z)
    acro[s] = P[k]
    H['acromion_' + s] = P[k].z
s3, s5 = bz('spine_03'), bz('spine_05')
ids = sel(s3, s5, lambda i: torso(i) and abs(P[i].x) < 0.14)
kb = max(ids, key=lambda i: fwd * P[i].y)
H['bust_point'] = P[kb].z
bust_info = dict(x_cm=P[kb].x * 100, y_cm=P[kb].y * 100)
pz, s4 = bz('pelvis'), bz('spine_04')
best = None
z = pz
while z < s4:
    b = breadth(z, xlim=0.25)
    if b and (best is None or b < best[1]):
        best = (z, b)
    z += 0.005
H['waist'] = best[0]; waistb = best[1]
z = 0.55; crotch = None
while z < 1.0:
    if sel(z - 0.003, z + 0.003, lambda i: abs(P[i].x) < 0.008):
        crotch = z; break
    z += 0.003
H['crotch'] = crotch
best = None
z = crotch
while z < pz + 0.12:
    b = breadth(z, xlim=0.30)
    if b and (best is None or b > best[1]):
        best = (z, b)
    z += 0.005
H['hip'] = best[0]; hipb = best[1]
H['knee_calf_joint'] = bz('calf_l'); H['wrist_l'] = bz('hand_l'); H['wrist_r'] = bz('hand_r')
Hh = {k: round(v * 100, 1) for k, v in H.items()}
B = {}
B['shoulder_joint_distance'] = abs(bones['upperarm_l'].x - bones['upperarm_r'].x)
jz = (bz('upperarm_l') + bz('upperarm_r')) / 2
bs = None
z = jz - 0.03
while z < jz + 0.10:
    ids = sel(z - HS, z + HS, lambda i: not islow[i] and abs(P[i].x) < 0.30 and P[i].z < mesh_top - 0.02)
    if ids:
        w = max(P[i].x for i in ids) - min(P[i].x for i in ids)
        if bs is None or w > bs[1]:
            bs = (z, w)
    z += 0.005
B['widest_shoulder_breadth'] = bs[1]
nc = bones['neck_01']
nf = lambda i: abs(P[i].x - nc.x) < 0.09 and abs(P[i].y - nc.y) < 0.09
print("DBG", M["checks"], mesh_top, neck_z, mid_neck, nc, K)
idsn = sel(mid_neck - HS, mid_neck + HS, nf)
B['neck_breadth'] = max(P[i].x for i in idsn) - min(P[i].x for i in idsn)
B['neck_depth'] = max(P[i].y for i in idsn) - min(P[i].y for i in idsn)
B['chest_breadth_at_bust'] = breadth(H['bust_point'], xlim=0.25)
B['waist_breadth'] = waistb; B['hip_breadth'] = hipb
C = {}
C['neck'] = perim(hull([(P[i].x, P[i].y) for i in idsn]))
C['chest'] = circ(H['bust_point'], xlim=0.25); C['waist'] = circ(H['waist'], xlim=0.25); C['hip'] = circ(H['hip'])


def arm_circ(s):
    a, b = bones['upperarm_' + s], bones['lowerarm_' + s]
    ax = (b - a).normalized(); mid = (a + b) / 2
    ids = [i for i in range(N) if abs((P[i] - mid).dot(ax)) < 0.005 and (P[i] - mid).length < 0.12 and dom[i].startswith('upperarm')]
    u = ax.cross(Vector((0, 1, 0))).normalized(); w = ax.cross(u)
    return perim(hull([((P[i] - mid).dot(u), (P[i] - mid).dot(w)) for i in ids]))


def thigh_circ(s):
    zt = (bz('thigh_' + s) + bz('calf_' + s)) / 2
    sg = 1 if bones['thigh_' + s].x > 0 else -1
    ids = sel(zt - HS, zt + HS, lambda i: sg * P[i].x > 0.01 and abs(P[i].x - bones['thigh_' + s].x) < 0.12)
    return perim(hull([(P[i].x, P[i].y) for i in ids]))


for s in 'lr':
    C['upper_arm_' + s] = arm_circ(s); C['thigh_' + s] = thigh_circ(s)
Ls = {}
d = lambda a, b: (bones[a] - bones[b]).length
for s in 'lr':
    Ls['upper_arm_' + s] = d('lowerarm_' + s, 'upperarm_' + s); Ls['forearm_' + s] = d('hand_' + s, 'lowerarm_' + s)
    Ls['thigh_' + s] = d('calf_' + s, 'thigh_' + s); Ls['calf_' + s] = d('foot_' + s, 'calf_' + s)
Ls['torso_crotch_to_neck01'] = neck_z - crotch
SL = {}
for s in 'lr':
    sg = 1 if bones['upperarm_' + s].x > 0 else -1
    ids = sel(base_z - 0.005, base_z + 0.005, lambda i: torso(i) and sg * (P[i].x - nc.x) > 0 and abs(P[i].x - nc.x) < 0.10)
    if not ids:
        SL[s] = None
        continue
    base = max(ids, key=lambda i: sg * P[i].x); b = P[base]; a = acro[s]
    dx = abs(a.x - b.x); dz = b.z - a.z
    SL[s] = dict(base_x_cm=round(b.x * 100, 1), base_z_cm=round(b.z * 100, 1), acro_x_cm=round(a.x * 100, 1),
                 acro_z_cm=round(a.z * 100, 1), angle_deg=round(math.degrees(math.atan2(dz, dx)), 1))
stature = mesh_top + 0.215
R = dict(estimated_stature_cm=stature * 100, stature_over_head=stature / 0.215,
         shoulder_joint_over_head_breadth=B['shoulder_joint_distance'] / 0.145,
         widest_shoulder_over_head_breadth=B['widest_shoulder_breadth'] / 0.145,
         neck_breadth_over_head_breadth=B['neck_breadth'] / 0.145,
         bust_height_over_stature=H['bust_point'] / stature, shoulder_joint_height_over_stature=jz / stature,
         crotch_height_over_stature=crotch / stature, widest_shoulder_over_hip_breadth=B['widest_shoulder_breadth'] / hipb)
cm = lambda dct: {k: round(v * 100, 1) for k, v in dct.items()}
M.update(heights_cm=Hh, bust_point_xy_cm=bust_info, breadths_cm=cm(B), circumferences_cm=cm(C), lengths_cm=cm(Ls),
         shoulder_slope=SL, ratios={k: round(v, 3) if 'cm' not in k else round(v, 1) for k, v in R.items()},
         notes=dict(circ_method='convex hull perimeter, vertices in +-5 mm slab',
                    arm_exclusion='vertices whose dominant skin-weight bone is upperarm/lowerarm/hand/finger are dropped for torso slices; widest shoulder keeps upperarm verts, drops lowerarm/hand',
                    upper_arm_circ='slab perpendicular to upper arm axis at mid length, upperarm-weighted verts',
                    thigh_circ='horizontal slab at mid thigh-calf height, one side',
                    mid_neck_z_cm=round(mid_neck * 100, 1), neck_bone_above_mesh_top=neck_above_top, slope_base_z_cm=round(base_z*100,1), mesh_top_note='max z of vertices with abs(x)<8 cm'))
json.dump(M, open(os.path.join(OUT, 'measurements.json'), 'w'), indent=1)
print('RESULT', json.dumps(M, indent=1))
me = bpy.data.meshes.new('b')
me.from_pydata([tuple(p) for p in P], [], [tuple(p.vertices) for p in body.data.polygons]); me.update()
lft = 1 if bones['upperarm_l'].x > 0 else -1
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
ob = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(ob)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'SINGLE'; sh.single_color = (0.5, 0.5, 0.5); sh.background_type = 'WORLD'
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.82, 0.82, 0.82)
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_y = 1200; sc.render.resolution_x = 800; sc.render.film_transparent = False
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1.65; cam.data.clip_end = 20
for name, dirv in (('body_front', Vector((0, fwd, 0))), ('body_side', Vector((lft, 0, 0)))):
    cam.location = Vector((0, 0, 0.80)) + dirv * 5
    cam.rotation_euler = (-dirv).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
