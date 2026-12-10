"""v13c (copy of post_v13b.py + a second cut where the gap is too small, a deeper push and a left-clavicle stress pose):
blender -b --factory-startup -P post_v13c.py -- --export 1
Writes: v13c_final.blend, numbers_v13c.json, renders/v13c/, export/MariaElder_Cardigan_v13c.fbx
--- v13b text below ---
v13b: cardigan only. Opens v13_final.blend, removes the cardigan faces hidden under the blouse collar leaf
(every vertex >= cut_in (1.2 cm) inside the leaf outline, measured along the body normal), pushes the hidden band
inward so the leaf-to-cardigan gap is >= push_gap (0.3 cm), keeps weights / UVs / slots / normals of the remaining faces.
blender -b --factory-startup -P post_v13b.py -- [--export 1] [--render 1] [--tag x] [--cut_in 0.012] [--push_gap 0.003]
Writes: v13b_final.blend, numbers_v13b.json, renders/v13b/, export/MariaElder_Cardigan_v13b.fbx"""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C

A_ = C.args(); fA = lambda k, d: float(A_.get(k, d))
CHAR = C.CHAR
OUTD = os.path.join(CHAR, "garments", "v13")
TAG = ("_" + A_["tag"]) if "tag" in A_ else ""
REND = os.path.join(OUTD, "renders", "v13c" + TAG)
EXPD = os.path.join(OUTD, "export")
os.makedirs(REND, exist_ok=True)
t0 = time.time()
NUM = {"src": "v13_final.blend"}
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUTD, "v13_final.blend"))
arm = bpy.data.objects["root"]; body = bpy.data.objects["Body"]; fit = bpy.data.objects["FitBody"]
bl = bpy.data.objects["Blouse"]; car = bpy.data.objects["Cardigan"]; tr = bpy.data.objects["Trousers"]
head = bpy.data.objects.get("FaceHead"); face = bpy.data.objects.get("FaceRef")
C.reset_pose(arm); bpy.context.view_layer.update()
CUT, PG = fA("cut_in", 0.012), fA("push_gap", 0.008)


def bh(n):
    return arm.matrix_world @ arm.data.bones[n].head_local


O = bh("neck_01"); AX = (bh("neck_02") - O).normalized()


def evco(ob):
    dg = bpy.context.evaluated_depsgraph_get(); e = ob.evaluated_get(dg); m = e.to_mesh()
    a = np.zeros(len(m.vertices) * 3); m.vertices.foreach_get("co", a); a = a.reshape(-1, 3)
    M = np.array(e.matrix_world); X = a @ M[:3, :3].T + M[:3, 3]; e.to_mesh_clear(); return X


def tree(ob, X=None):
    X = evco(ob) if X is None else X
    return BVHTree.FromPolygons(X.tolist(), [list(p.vertices) for p in ob.data.polygons]), X


ANG = np.radians(np.arange(0, 360, 22.5)); RS = np.arange(0.002, 0.0241, 0.002)


def frame(X, btree, idx):
    """outward direction per vertex = normal of the nearest body face (same for both cardigan shells)."""
    D = np.zeros((len(X), 3))
    for i in idx:
        h = btree.find_nearest(Vector(X[i]), 0.2)
        if h[0] is not None:
            D[i] = h[1]
    return D


def center_hit(X, D, ltree, idx):
    G = np.full(len(X), np.nan)
    for i in idx:
        h = ltree.ray_cast(Vector(X[i]), Vector(D[i]), 0.06)
        if h[0] is not None: G[i] = h[3]
    return G


def widths(X, D, ltree, idx):
    """band width: the min over 16 tangent directions of the largest offset whose outward ray still hits the blouse."""
    W = np.zeros(len(X))
    for i in idx:
        p = Vector(X[i]); d = Vector(D[i]); t1 = d.orthogonal().normalized(); t2 = d.cross(t1); wm = 1.0
        for a in ANG:
            t = t1 * math.cos(a) + t2 * math.sin(a); w = RS[-1]
            for r in RS:
                if ltree.ray_cast(p + t * r, d, 0.06)[0] is None:
                    w = r - 0.002; break
            wm = min(wm, w)
            if wm <= 0: break
        W[i] = wm
    return W


# ============================================================================ rest measure
NT0 = sum(len(p.vertices) - 2 for p in car.data.polygons)
Xc = evco(car); btree, Xb = tree(body); ltree, Xl = tree(bl)
cand = np.nonzero(Xc[:, 2] > 1.0)[0]
D = frame(Xc, btree, cand)
G0 = center_hit(Xc, D, ltree, cand)
cov = np.nonzero(~np.isnan(G0))[0]
W = widths(Xc, D, ltree, cov)
NUM["rest_covered_verts"] = int(len(cov))
def rot_bone(bn, R_):
    Mw = arm.matrix_world; Mi = Mw.inverted(); pb = arm.pose.bones[bn]; hw = Mw @ pb.head
    pb.matrix = Mi @ Matrix.Translation(hw) @ R_ @ Matrix.Translation(-hw) @ Mw @ pb.matrix
    bpy.context.view_layer.update()


def pose(turn=0.0, nod=0.0, shrug=0.0):
    C.reset_pose(arm); bpy.context.view_layer.update()
    if isinstance(shrug, tuple):   # left clavicle only: (raise deg, forward deg)
        rot_bone("clavicle_l", Matrix.Rotation(math.radians(-shrug[1]), 4, Vector((0, 0, 1))) @
                 Matrix.Rotation(math.radians(-shrug[0]), 4, Vector((0, 1, 0))))
        shrug = 0
    for bn, sg in (("clavicle_l", -1), ("clavicle_r", 1)):
        if shrug and bn in arm.pose.bones:
            rot_bone(bn, Matrix.Rotation(math.radians(sg * shrug), 4, Vector((0, 1, 0))))
    for bn, f in (("neck_01", 0.35), ("neck_02", 0.35), ("head", 0.30)):
        rot_bone(bn, Matrix.Rotation(math.radians(turn * f), 4, AX) @ Matrix.Rotation(math.radians(nod * f), 4, Vector((1, 0, 0))))


POSES = [("turnL20", 20, 0, 0), ("turnR20", -20, 0, 0), ("shrug8", 0, 0, 8), ("turnL20_shrug8", 20, 0, 8),
         ("turnL20_clavL3f", 20, 0, (fA("clav_up", 3), fA("clav_fwd", 3)))]   # stress pose near the UE f311 fault
WP = np.full(len(Xc), 1.0); GP = np.full(len(Xc), np.inf)
for pn, tu, nd, sh in POSES:
    pose(tu, nd, sh)
    Xq = evco(car); bt, _ = tree(body); lt, _ = tree(bl)
    Dq = frame(Xq, bt, cov); Wq = widths(Xq, Dq, lt, cov)
    WP[cov] = np.minimum(WP[cov], Wq[cov])
    Gq_ = center_hit(Xq, Dq, lt, cov); Gq_ = np.where(np.isnan(Gq_), np.inf, Gq_); GP = np.minimum(GP, Gq_)
C.reset_pose(arm); bpy.context.view_layer.update()
WPOSE = fA("cut_pose", 0.009)
AZ = np.degrees(np.arctan2(Xc[:, 0] - O.x, -(Xc[:, 1] - O.y)))
AZOK = np.abs(AZ) >= fA("rm_az_min", 70)   # the front: keep (a camera can look under the leaf tips into the V)
rm1 = [p.index for p in car.data.polygons if all(W[v] >= CUT - 1e-6 and WP[v] >= WPOSE - 1e-6 and AZOK[v] for v in p.vertices)]
# v13c second cut: where the gap (rest or any pose) is under gap_need, cut faces that stay >= cut2 (0.6 cm) inside the leaf
# edge in rest and in every pose, and are not in the open front V (|az| >= rm2_az)
GM = np.where(np.isnan(G0), np.inf, G0); GM = np.minimum(GM, GP)
NEED = GM < fA("gap_need", 0.0045); C2 = fA("cut2", 0.006); AZ2 = np.abs(AZ) >= np.where(AZ >= 0, fA("rm2_az", 50), fA("rm2_az_r", 60))   # her left (+az) goes further to the front
rs1 = set(rm1)
rm2 = [p.index for p in car.data.polygons if p.index not in rs1 and any(NEED[v] for v in p.vertices)
       and all(W[v] >= C2 - 1e-6 and WP[v] >= C2 - 1e-6 and AZ2[v] for v in p.vertices)]
NUM["faces_removed_cut1"] = len(rm1); NUM["faces_removed_cut2"] = len(rm2)
NUM["rest_gap_covered_before_cm"] = {"min": round(float(np.nanmin(G0[cov])) * 100, 3), "p5": round(float(np.nanpercentile(G0[cov], 5)) * 100, 3),
                                     "under_0p3": int((G0[cov] < 0.003).sum())}
rm = rm1 + rm2
rm_old_unused = [p.index for p in car.data.polygons if all(W[v] >= CUT - 1e-6 for v in p.vertices)]
rms = set(rm)
NUM["faces_removed"] = len(rm)
C.log("covered", len(cov), "faces to remove", len(rm))

# remaining verts that touched a removed face = hole border; band = covered verts that stay
used_keep = np.zeros(len(Xc), bool); used_rm = np.zeros(len(Xc), bool)
for p in car.data.polygons:
    (used_rm if p.index in rms else used_keep)[list(p.vertices)] = True
border = np.nonzero(used_keep & used_rm)[0]
band = np.array([i for i in cov if used_keep[i]])
NUM["border_verts"] = int(len(border)); NUM["band_verts"] = int(len(band))
NUM["rest_border_width_cm"] = {"min": round(float(W[border].min()) * 100, 2) if len(border) else None,
                               "p5": round(float(np.percentile(W[border], 5)) * 100, 2) if len(border) else None}
NUM["rest_gap_band_before_cm"] = {"min": round(float(np.nanmin(G0[band])) * 100, 3), "p5": round(float(np.nanpercentile(G0[band], 5)) * 100, 3)}

# ============================================================================ delete faces, keep normals
me = car.data
CN = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", CN); CN = CN.reshape(-1, 3)
LS = [p.loop_start for p in me.polygons]
bm = bmesh.new(); bm.from_mesh(me)
pid = bm.faces.layers.int.new("pid_tmp")
for f in bm.faces: f[pid] = f.index
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in rm], context='FACES_ONLY')
loose = [v for v in bm.verts if not v.link_faces]
loose_e = [e for e in bm.edges if not e.link_faces]
bmesh.ops.delete(bm, geom=loose_e, context='EDGES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.is_valid and not v.link_faces], context='VERTS')
# old vertex index of each kept vertex (for the push), via an int layer
bm.to_mesh(me); bm.free(); me.update()
P_ = np.zeros(len(me.polygons), int); me.attributes["pid_tmp"].data.foreach_get("value", P_)
newN = []
for p in me.polygons:
    s = LS[P_[p.index]]
    for k in range(p.loop_total):
        newN.append(CN[s + k])
me.attributes.remove(me.attributes["pid_tmp"])

# map new verts -> old verts by position (exact)
X0 = Xc  # rest = original coordinates (armature in rest)
kd0 = KDTree(len(X0))
for i, p in enumerate(X0): kd0.insert(Vector(p), i)
kd0.balance()
Xn = np.array([car.matrix_world @ v.co for v in me.vertices])
old = np.array([kd0.find(Vector(p))[1] for p in Xn])
NUM["tris"] = {"before": NT0, "after": sum(len(p.vertices) - 2 for p in me.polygons)}
NUM["verts"] = {"before": len(X0), "after": len(me.vertices)}

# ============================================================================ push the hidden band inward
Wn = W[old]; Gn = G0[old]; Dn = D[old]
vn = np.array([car.matrix_world.to_3x3() @ v.normal for v in me.vertices])
isband = ~np.isnan(Gn)
outer = isband & ((vn * Dn).sum(1) > 0)
inner = isband & ~outer
tap = np.clip((Wn + fA("tap_off", 0.002)) / fA("push_taper", 0.004), 0, 1); tap = tap * tap * (3 - 2 * tap)
# no push at the front V: a pushed band there shows as a faceted strip under the leaf tips (v13b_t8 turnR20 view)
taz = np.clip((np.abs(AZ[old]) - np.where(AZ[old] >= 0, fA("push_az0", 30), fA("push_az0_r", 50))) / np.where(AZ[old] >= 0, fA("push_az_w", 15), fA("push_az_w_r", 20)), 0, 1); tap = tap * taz * taz * (3 - 2 * taz)
dl = np.zeros(len(Xn))
GPn = GP[old] if fA("push_pose", 1) > 0 else np.full(len(old), np.inf)
dl[outer] = np.clip(PG - np.minimum(Gn[outer], GPn[outer]), 0, None) * tap[outer]
# inner shell follows its outer partner
oi = np.nonzero(outer)[0]
if len(oi):
    kdo = KDTree(len(oi))
    for j, i in enumerate(oi): kdo.insert(Vector(Xn[i]), j)
    kdo.balance()
    for i in np.nonzero(inner)[0]:
        co, j, dd = kdo.find(Vector(Xn[i]))
        if dd < 0.006: dl[i] = dl[oi[j]]
# limit: stay >= body_clr from the body and do not cross the blouse yoke below (ray inward)
lim = 0
for i in np.nonzero(dl > 0)[0]:
    p = Vector(Xn[i]); d = Vector(Dn[i])
    h = btree.find_nearest(p, 0.1)
    room = (h[3] - fA("body_clr", 0.003)) if h[0] is not None else dl[i]
    hb = ltree.ray_cast(p - d * 0.0002, -d, 0.05)
    if hb[0] is not None: room = min(room, hb[3] - 0.001)
    if dl[i] > room:
        dl[i] = max(room, 0.0); lim += 1
Xp = Xn - Dn * dl[:, None]
Mi = np.array(car.matrix_world.inverted())
loc = Xp @ Mi[:3, :3].T + Mi[:3, 3]
me.vertices.foreach_set("co", loc.ravel()); me.update()
me.normals_split_custom_set([tuple(n) for n in newN]); me.update()
NUM["push"] = {"moved": int((dl > 1e-5).sum()), "max_mm": round(float(dl.max()) * 1000, 2), "limited": lim}
bpy.context.view_layer.update()

# re-measure rest after the push
Xc2 = evco(car); idx2 = np.nonzero(isband)[0]
G2 = center_hit(Xc2, Dn, ltree, idx2)
NUM["rest_gap_band_after_cm"] = {"min": round(float(np.nanmin(G2[outer])) * 100, 3),
                                 "p5": round(float(np.nanpercentile(G2[outer], 5)) * 100, 3),
                                 "under_0p3_deep": int(((G2 < 0.003 - 1e-5) & outer & (Wn >= fA("push_taper", 0.004))).sum()), "under_0p3_all": int(((G2 < 0.003 - 1e-5) & outer).sum()), "under_0p35_all": int(((G2 < 0.0035 - 1e-5) & outer).sum())}
lowg = np.nonzero((G2 < 0.0035 - 1e-5) & outer)[0]
NUM["under_0p35_where"] = [[round(float(Wn[i]) * 100, 2), int(AZ[old][i]), round(float(G2[i]) * 100, 3), round(float(dl[i]) * 1000, 1)] for i in lowg]
# hidden band = outer band verts >= 0.5 cm inside the leaf edge (the UE specks sat 0.5-1.5 cm inside)
hb_ = outer & (Wn >= 0.005 - 1e-6)
NUM["rest_gap_hidden_band_cm"] = {"verts": int(hb_.sum()), "min": round(float(np.nanmin(G2[hb_])) * 100, 3),
                                  "p5": round(float(np.nanpercentile(G2[hb_], 5)) * 100, 3), "under_0p3": int(((G2 < 0.003 - 1e-5) & hb_).sum()),
                                  "under_0p35": int(((G2 < 0.0035 - 1e-5) & hb_).sum())}
# the pushed zone only (shoulder and back, full push weight); the front V band is left as in v13 on purpose
pz = outer & (taz >= 1 - 1e-6) & (Wn >= fA("push_taper", 0.004))
if pz.any():
    NUM["rest_gap_pushed_zone_cm"] = {"verts": int(pz.sum()), "min": round(float(np.nanmin(G2[pz])) * 100, 3),
                                      "p5": round(float(np.nanpercentile(G2[pz], 5)) * 100, 3),
                                      "under_0p3": int(((G2 < 0.003 - 1e-5) & pz).sum())}
bdist = np.array([btree.find_nearest(Vector(p), 0.1)[3] for p in Xc2[idx2]])
NUM["rest_band_body_clear_min_mm"] = round(float(bdist.min()) * 1000, 2)
bord_n = np.array([i for i in range(len(old)) if old[i] in set(border.tolist())], dtype=int)
C.log("REST", json.dumps(NUM))
OUTBLEND = os.path.join(OUTD, "v13c_final%s.blend" % TAG)
bpy.ops.wm.save_as_mainfile(filepath=OUTBLEND)

# ============================================================================ poses (the face/head is skinned from the dump weights)
FACE_X = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face_X.f64")
FACE_W = os.path.join(CHAR, "scripts", "v3_scratch", "data", "n4", "d", "R3N_Face.json")


def skin_face(ob):
    if ob is None or not os.path.exists(FACE_W): return False
    if ob.modifiers: return True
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


skin_face(head)
NUM["poses"] = {}
for pn, tu, nd, sh in POSES:
    pose(tu, nd, sh)
    Xq = evco(car); bt, _ = tree(body); lt, _ = tree(bl)
    Dq = frame(Xq, bt, bord_n)
    Wq = widths(Xq, Dq, lt, bord_n)
    Dq2 = frame(Xq, bt, idx2); Gq = center_hit(Xq, Dq2, lt, idx2)
    NUM["poses"][pn] = {"border_width_min_cm": round(float(Wq[bord_n].min()) * 100, 2) if len(bord_n) else None,
                        "border_width_p5_cm": round(float(np.percentile(Wq[bord_n], 5)) * 100, 2) if len(bord_n) else None,
                        "border_under_0p8": int((Wq[bord_n] < 0.008 - 1e-6).sum()),
                        "band_gap_min_cm": round(float(np.nanmin(Gq[outer])) * 100, 3), "band_gap_p5_cm": round(float(np.nanpercentile(Gq[outer], 5)) * 100, 3), "band_under_0p3": int((Gq[outer] < 0.003).sum()),
                        "band_uncovered": int(np.isnan(Gq[idx2]).sum()),
                        "under_0p8_at": [[round(float(math.degrees(math.atan2(Xq[i,0], -(Xq[i,1]-O.y)))),0), round(float(Xq[i,2]),3)] for i in bord_n if Wq[i] < 0.008 - 1e-6][:12]}
    C.log("POSE", pn, json.dumps(NUM["poses"][pn]))
C.reset_pose(arm); bpy.context.view_layer.update()
json.dump(NUM, open(os.path.join(OUTD, "numbers_v13c%s.json" % TAG), "w"), indent=1)

# ============================================================================ renders
if A_.get("render", "1") != "0":
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    sc = C.setup_render("EEVEE", 900, 1.0)
    try: sc.eevee.taa_render_samples = 16
    except Exception: pass
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy *= 0.3
    skin = C.flat_mat("R_skin", "#c9b29c", 0.7)
    for ob in (body, fit, head, face):
        if ob is None: continue
        ob.data.materials.clear(); ob.data.materials.append(skin)
        for p in ob.data.polygons: p.material_index = 0
    fit.hide_render = True
    if face is not None: face.hide_render = True
    if head is not None: head.hide_render = False
    MARK = {"M_blouse": "#5c8fd6", "M_collar": "#2f5fb0", "M_btn_b": "#ffffff", "M_cardigan": "#e08a3c",
            "M_rib": "#c06a20", "M_btn_c": "#5a3a10", "M_trousers": "#606060", "M_waistband": "#505050"}
    REAL = {"M_blouse": "#ece2cf", "M_collar": "#ece2cf", "M_btn_b": "#f4efe6", "M_cardigan": "#b07a7e",
            "M_rib": "#b07a7e", "M_btn_c": "#7a5a60", "M_trousers": "#3a3a3d", "M_waistband": "#3a3a3d"}

    def paint(cm):
        for m in bpy.data.materials:
            if m.name in cm: C.flat_mat(m.name, cm[m.name], 0.85 if "btn" not in m.name else 0.4)

    def shot(name, az, el, center, ortho, folder):
        cam = sc.camera
        d = Vector((math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.cos(math.radians(az)) * math.cos(math.radians(el)),
                    math.sin(math.radians(el))))
        cam.location = Vector(center) + d * 5.0
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = ortho; cam.data.clip_end = 20
        sc.render.resolution_x = sc.render.resolution_y = 900
        sc.render.filepath = os.path.join(folder, name + ".png")
        bpy.ops.render.render(write_still=True)
        return sc.render.filepath

    SH = [("01_front_bust", 0, 0, (0, 0, 1.10), 0.40), ("02_q34_left", 45, 5, (0, 0, 1.12), 0.40),
          ("03_q34_right", -45, 5, (0, 0, 1.12), 0.40), ("07_top_shoulders", 0, 80, (0, 0.0, 1.18), 0.48),
          ("06_back_nape", 180, 15, (0, 0.03, 1.18), 0.32), ("13_leaf_left_close", 55, 25, (0.07, -0.01, 1.17), 0.20)]
    if A_.get("quick"): SH = [s for s in SH if s[0] in A_["quick"].split(",")]
    out = []
    paint(MARK if A_.get("paint") == "mark" else REAL)   # --paint mark: ID colours, to name a surface in a test run
    for pn, tu, nd, sh in [("rest", 0, 0, 0)] + POSES[:2] + (POSES[3:5] if not A_.get("quick") or A_.get("allposes") else [POSES[4]]):
        pose(tu, nd, sh)
        for s in SH:
            out.append(shot(pn + "_" + s[0], *s[1:], REND))
    C.reset_pose(arm); bpy.context.view_layer.update()
    paint(MARK); bl.hide_render = True
    out.append(shot("marker_hole_top", 20, 70, (0.0, 0.0, 1.19), 0.40, REND))
    out.append(shot("marker_hole_left", 55, 25, (0.07, -0.01, 1.17), 0.20, REND))
    bl.hide_render = False
    NUM["renders"] = out
    json.dump(NUM, open(os.path.join(OUTD, "numbers_v13c%s.json" % TAG), "w"), indent=1)

# ============================================================================ export (cardigan only, same settings as v13)
if A_.get("export", "0") == "1":
    bpy.ops.wm.open_mainfile(filepath=OUTBLEND)
    arm = bpy.data.objects["root"]
    C.export_fbx(arm, [bpy.data.objects["Cardigan"]], os.path.join(EXPD, "MariaElder_Cardigan_v13c%s.fbx" % TAG))
    json.dump(NUM, open(os.path.join(OUTD, "numbers_v13c%s.json" % TAG), "w"), indent=1)
C.log("DONE", round(time.time() - t0, 1))
