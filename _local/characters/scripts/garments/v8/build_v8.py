"""v8 garments entry script.
blender -b -P build_v8.py -- --body <MariaElder_body.fbx> [--only cardigan,trousers,blouse] [--norender] [--noexport]
Builds the cardigan, trousers and blouse (under-cardigan part) from the body, skins them to the body armature,
checks clearances in four poses, renders the views + a contact sheet, exports cm FBX files and proves the scale."""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
import v8common as C
import v8shape as S
import v8garm as G
from v8common import log

A = C.args()
BODY = A.get("body", C.DEFAULT_BODY)
ONLY = set(str(A.get("only", "cardigan,trousers,blouse")).split(","))
os.makedirs(C.OUT, exist_ok=True); os.makedirs(C.EXP, exist_ok=True)
LOOK = os.path.join(C.OUT, "renders"); os.makedirs(LOOK, exist_ok=True)

arm, body = C.load_body(BODY)
F = S.make_fit(body, arm)
F.N = S.vertex_normals(F.P, F.tris)
L = S.measure(F, arm)
D = G.design(F, L)
Wt = G.Weights(F, body)

# fit body as a deforming object (the skin for checks and renders; the body FBX has no head)
fit = C.new_obj("FitBody", F.P, F.tris)
for n in Wt.names:
    fit.vertex_groups.new(name=n)
for i, w in enumerate(F.W):
    for g, x in w.items():
        fit.vertex_groups[g].add([i], float(x), 'REPLACE')
fit.parent = arm
fit.modifiers.new("Armature", 'ARMATURE').object = arm
for p in fit.data.polygons:
    p.use_smooth = True
fit.data.materials.append(C.flat_mat("Skin", C.COL["body"]))
body.hide_render = True; body.hide_viewport = True

M = {k: C.flat_mat("M_" + k, C.COL[k]) for k in ("cardigan", "trousers", "blouse")}
MB = {"cardigan": C.flat_mat("M_btn_c", C.COL["button"], 0.4), "blouse": C.flat_mat("M_btn_b", C.COL["bbutton"], 0.4),
      "trousers": C.flat_mat("M_btn_t", C.COL["trousers"])}
GAR, SHELL, UV = {}, {}, {}


def push_out(ob, dmin=0.003):
    """Rest pose: any garment vert closer than dmin to the skin (or inside it) moves out along the skin normal."""
    # the push is spread over 1.5 cm with a falloff so rims and folds move with their neighbours (no crushed rims)
    mw = ob.matrix_world; mi = mw.inverted()
    Pw = [mw @ v.co for v in ob.data.vertices]
    req = []
    for i, p in enumerate(Pw):
        loc, n, fi, d = F.tree.find_nearest(p, 0.03)
        if loc is not None and (p - loc).dot(n) < dmin:
            req.append((i, n * (dmin - (p - loc).dot(n))))
    kd = KDTree(len(Pw))
    for i, p in enumerate(Pw):
        kd.insert(p, i)
    kd.balance()
    R_ = 0.015
    disp = {}
    for i, dv in req:
        for (co_, j, dist) in kd.find_range(Pw[i], R_):
            w = 1.0 if dist < 0.003 else max(0.0, 1.0 - (dist - 0.003) / (R_ - 0.003))
            cand = dv * w
            if j not in disp or cand.length > disp[j].length:
                disp[j] = cand
    for j, dv in disp.items():
        ob.data.vertices[j].co = mi @ (Pw[j] + dv)
    n_ = len(req)
    ob.data.update()
    log("push_out %s: %d verts moved to %.1f cm off the skin" % (ob.name, n_, dmin * 100))


if "trousers" in ONLY:
    GAR["trousers"], SHELL["trousers"] = G.trousers(F, L, D, Wt, arm, [M["trousers"], MB["trousers"]])
    push_out(GAR["trousers"])
    UV["trousers"] = G.uv_trousers(GAR["trousers"], L)
if "cardigan" in ONLY:
    # the cardigan hangs over the trousers: its shell is pushed out of the trouser shell below the waist
    GAR["cardigan"], SHELL["cardigan"] = G.cardigan(F, L, D, Wt, arm, [M["cardigan"], MB["cardigan"]],
                                                    under=SHELL.get("trousers"))
    push_out(GAR["cardigan"])
    UV["cardigan"] = G.uv_cardigan(GAR["cardigan"], L, D)
if "blouse" in ONLY:
    GAR["blouse"], SHELL["blouse"] = G.blouse(F, L, D, Wt, arm, [M["blouse"], MB["blouse"]])
    push_out(GAR["blouse"])
    UV["blouse"] = G.uv_blouse(GAR["blouse"], L, D)


# ----------------------------------------------------------------------------- mesh facts
def facts(ob):
    me = ob.data
    nq = sum(1 for p in me.polygons if len(p.vertices) == 4)
    bm = bmesh.new(); bm.from_mesh(me)
    nb = sum(1 for e in bm.edges if e.is_boundary)
    comps = S.keep_largest(bm.copy())
    lens = [e.calc_length() for e in bm.edges if all(f.material_index == 0 for f in e.link_faces)]
    bm.free()
    btn = sum(1 for p in me.polygons if p.material_index == 1)
    return {"tris": C.tri_count(ob), "verts": len(me.vertices), "quads_pct": round(100 * nq / len(me.polygons), 1),
            "open_edges": nb, "parts": len(comps), "edge_cm_median": round(float(np.median(lens)) * 100, 2),
            "edge_cm_p10_p90": [round(float(np.percentile(lens, q)) * 100, 2) for q in (10, 90)],
            "button_faces": btn, "uv": UV.get(next(k for k, v in GAR.items() if v is ob))}


FACTS = {k: facts(o) for k, o in GAR.items()}
log("facts", json.dumps(FACTS))


# ----------------------------------------------------------------------------- checks
def cloth_data(ob):
    co, tris = C.world_mesh(ob)
    me = ob.data
    # loop triangles follow polygons; map each tri to its polygon material / rim flag
    me.calc_loop_triangles()
    tpoly = np.array([t.polygon_index for t in me.loop_triangles])
    mat = np.array([p.material_index for p in me.polygons])[tpoly]
    rim_attr = me.attributes.get("rim")
    rim = np.zeros(len(me.polygons), int)
    if rim_attr is not None:
        rim = np.array([d.value for d in rim_attr.data])
    rimt = rim[tpoly]
    cloth_v = np.zeros(len(co), bool)
    for p in me.polygons:
        if p.material_index == 0:
            cloth_v[list(p.vertices)] = True
    rim_v = np.zeros(len(co), bool)
    for p in me.polygons:
        if rim[p.index]:
            rim_v[list(p.vertices)] = True
    return co, tris, mat, rimt, cloth_v, rim_v


def near_boundary_tris(co, tris, rim_v, r=0.02):
    kd = KDTree(int(rim_v.sum()) or 1)
    for i in np.nonzero(rim_v)[0]:
        kd.insert(Vector(co[i]), int(i))
    kd.balance()
    if not rim_v.any():
        return np.zeros(len(tris), bool)
    cen = co[tris].mean(1)
    return np.array([kd.find(Vector(c))[2] < r for c in cen])


def sub_tree(co, tris, keep):
    T = tris[keep]
    return C.bvh_np(co, T) if len(T) else None, T


def poke(tree, pts, maxd=0.03):
    """+ = point is outside the surface (along its normal)."""
    return C.signed_dist(tree, pts, maxd)


def part_of_tris(ob, tris, kind, co):
    armw = np.array(ob["armw"]); legw = np.array(ob["legw"])
    a = armw[tris].mean(1); l = legw[tris].mean(1); x = co[tris][:, :, 0].mean(1)
    if kind == "cardigan":
        return np.where(a > 0.5, np.where(x > 0, 1, -1), 0)
    if kind == "trousers":
        return np.where(x > 0, 1, -1)
    return np.zeros(len(tris), int)


def check_pose(pose):
    info = C.set_pose(arm, pose)
    bco, btri = C.world_mesh(fit)
    btree = C.bvh_np(bco, btri)
    R = {"pose_info": info}
    data = {}
    for k, ob in GAR.items():
        co, tris, mat, rimt, cloth_v, rim_v = cloth_data(ob)
        sd = C.signed_dist(btree, co[cloth_v], 0.3)
        nb = near_boundary_tris(co, tris, rim_v)
        outer = (mat == 0) & (rimt == 0)
        part = part_of_tris(ob, tris, k, co)
        data[k] = (co, tris, outer, nb, part, cloth_v)
        r = {"min_cm": round(float(np.nanmin(sd)) * 100, 2), "under_0.2cm": int((sd < 0.002).sum()),
             "under_0.2cm_pct": round(100 * float((sd < 0.002).mean()), 2), "inside_body": int((sd < 0).sum()),
             "p50_cm": round(float(np.nanmedian(sd)) * 100, 2)}
        ins = np.nonzero(cloth_v)[0][sd < 0]
        if len(ins):
            # is the skin it is inside the body ARM (the posed arm sinks into its own trunk: arm-torso contact)?
            na = 0
            for p in co[ins]:
                hit = btree.find_nearest(Vector(p), 0.3)
                if hit[2] is not None and (F.lab[btri[hit[2]]] == S.ARM).any():
                    na += 1
            r["inside_nearest_skin_is_arm"] = na
        bad = np.nonzero(cloth_v)[0][sd < 0.002]
        if len(bad):
            aw = np.array(ob["armw"])[bad]
            zz = np.round((co[bad, 2] - L["floor"]) * 10) * 10   # 10 cm bands above the floor
            r["under_0.2cm_where"] = {"armw>0.5": int((aw > 0.5).sum()), "trunk": int((aw <= 0.5).sum()),
                                      "z_bands_cm": {str(int(b)): int((zz == b).sum()) for b in np.unique(zz)},
                                      "front(y<0)": int((co[bad, 1] < 0).sum())}
        # body poke-through, by part
        bl, bs = F.lab, np.sign(F.P[:, 0])
        pk, tested = 0, 0
        parts = {"cardigan": [(0, (bl != S.ARM)), (1, (bl == S.ARM) & (bs > 0)), (-1, (bl == S.ARM) & (bs < 0))],
                 "trousers": [(1, (bl != S.ARM) & (bs > 0)), (-1, (bl != S.ARM) & (bs < 0))],
                 "blouse": [(0, bl == S.TRUNK)]}[k]
        hand = np.zeros(len(F.P), bool)
        for pid, bmask in parts:
            keep = outer & (part == pid) & ~nb
            tr, T = sub_tree(co, tris, keep)
            if tr is None:
                continue
            idx = np.nonzero(bmask)[0]
            d = poke(tr, bco[idx], 0.03)
            ok = ~np.isnan(d)
            # only count a body point if its nearest face is not near an edge: re-test against the full outer set
            tested += int(ok.sum()); pk += int((d[ok] > 0).sum())
        r["body_points_tested"] = tested; r["body_poke_through"] = pk
        R[k] = r
    # cardigan vs blouse / trousers: inner-garment points must be inside the cardigan
    if "cardigan" in data:
        co, tris, outer, nb, part, cv = data["cardigan"]
        tr, _ = sub_tree(co, tris, outer & (part == 0) & ~nb)
        for k in ("blouse", "trousers"):
            if k not in data:
                continue
            co2, tris2, outer2, nb2, part2, cv2 = data[k]
            pts = co2[cv2]
            if k == "trousers":
                pts = pts[pts[:, 2] > D["hem_z"] + 0.005 - 0.0 + (0 if pose == "rest" else -0.02)]
            leaf = None
            if k == "blouse":
                # the collar leaves lie ON the cardigan band by design: test them the other way round
                me2 = GAR["blouse"].data
                la = me2.attributes.get("collar")
                if la is not None:
                    fc = np.zeros(len(me2.polygons), np.int32); la.data.foreach_get("value", fc)
                    cm = np.zeros(len(co2), bool)
                    for p in me2.polygons:
                        if fc[p.index]:
                            cm[list(p.vertices)] = True
                    leaf = co2[cv2 & cm]
                    pts = co2[cv2 & ~cm]
                    dl = poke(tr, leaf, 0.04); okl = ~np.isnan(dl)
                    R["collar_leaves_on_cardigan"] = {"tested": int(okl.sum()), "under_cardigan": int((dl[okl] < 0).sum()),
                                                      "min_cm": round(float(dl[okl].min()) * 100, 2) if okl.any() else None}
            d = poke(tr, pts, 0.04)
            ok = ~np.isnan(d)
            g = -d[ok]
            R["cardigan_vs_" + k] = {"tested": int(ok.sum()), "poke_through": int((g < 0).sum()),
                                     "min_gap_cm": round(float(g.min()) * 100, 2) if ok.any() else None,
                                     "under_0.4cm": int((g < 0.004).sum()),
                                     "p50_gap_cm": round(float(np.median(g)) * 100, 2) if ok.any() else None,
                                     "poke_at_cm": (np.round(pts[ok][g < 0] * 100, 1).tolist()[:6])}
        # hands against the cardigan (hand inside the trunk part = fault) and sleeve vs thigh
        handv = np.zeros(len(F.P), bool)
        for s in "lr":
            names = [n for n in Wt.names if n.endswith("_" + s) and any(x in n for x in ("hand", "thumb", "index", "middle", "ring", "pinky"))]
            cols = [Wt.gi[n] for n in names]
            handv |= Wt.WF[:, cols].sum(1) > 0.5
        d = poke(tr, bco[handv], 0.04)
        ok = ~np.isnan(d)
        R["hand_vs_cardigan_body"] = {"tested": int(ok.sum()), "hand_inside": int((d[ok] < 0).sum()),
                                      "min_cm": round(float(d[ok].min()) * 100, 2) if ok.any() else None}
        # unsigned gap of the right hand (palm) to the cardigan front (rforearm90: target about 2 cm)
        rh = handv & (F.P[:, 0] < 0)
        gaps = [tr.find_nearest(Vector(p), 0.3) for p in bco[rh]]
        gd = [g[3] for g in gaps if g[0] is not None]
        R["right_hand_gap_cm"] = round(min(gd) * 100, 2) if gd else None
    if "trousers" in data:
        co, tris, outer, nb, part, cv = data["trousers"]
        res = {}
        # faces that cross the centre line are the crotch seam itself (shared by both legs): not "the other leg"
        tx = co[tris][:, :, 0]
        bridge = (tx.min(1) < 0) & (tx.max(1) > 0)
        res["crotch_seam_faces_excluded"] = int((bridge & (co[tris][:, :, 2].mean(1) < L["crotch_z"] - 0.01)).sum())
        for sg in (1, -1):
            tr, _ = sub_tree(co, tris, outer & ~bridge & (part == -sg) & (co[tris][:, :, 2].mean(1) < L["crotch_z"] - 0.01))
            pts = co[cv & (np.sign(co[:, 0]) == sg) & (co[:, 2] < L["crotch_z"] - 0.01)]
            d = poke(tr, pts, 0.05)
            ok = ~np.isnan(d)
            res["LR"[sg < 0]] = {"tested": int(ok.sum()), "inside_other_leg": int((d[ok] < 0).sum()),
                                  "min_gap_cm": round(float(d[ok].min()) * 100, 2) if ok.any() else None}
        R["trouser_leg_vs_leg"] = res
        # inner thigh clearance (trouser inner leg to the skin)
        sd = C.signed_dist(btree, co[cv], 0.3)
        inner = (np.abs(co[cv][:, 0]) < 0.05) & (co[cv][:, 2] < L["crotch_z"]) & (co[cv][:, 2] > L["kn_l"].z)
        R["trousers"]["inner_thigh_min_cm"] = round(float(np.nanmin(sd[inner])) * 100, 2) if inner.any() else None
    return R, bco, data


def band(P, z, h=0.01, xm=None):
    m = np.abs(P[:, 2] - z) < h
    if xm is not None:
        m &= np.abs(P[:, 0]) < xm
    return P[m]


def silhouette(pose, bco, data):
    S_ = {}
    zd = L["sh_l"].z - 0.04
    B = band(bco, zd, 0.01)
    if "cardigan" in data:
        co = data["cardigan"][0][data["cardigan"][5]]
        Cd = band(co, zd, 0.01)
        S_["deltoid_width_cm"] = {"cardigan": round(float(np.ptp(Cd[:, 0])) * 100, 1), "body": round(float(np.ptp(B[:, 0])) * 100, 1)}
        Bc = band(bco, L["bust_z"], 0.01, 0.15); Cc = band(co, L["bust_z"], 0.01, 0.15)
        S_["chest_depth_cm"] = {"cardigan": round(float(np.ptp(Cc[:, 1])) * 100, 1), "body": round(float(np.ptp(Bc[:, 1])) * 100, 1)}
        btree = C.bvh_np(bco, C.world_mesh(fit)[1])
        back = co[(co[:, 1] > 0.02) & (np.abs(co[:, 0]) < 0.10) & (co[:, 2] > D["hem_z"] + 0.01) & (co[:, 2] < L["armpit_z"])]
        sd = C.signed_dist(btree, back, 0.3)
        sob = back[:, 2] < L["waist_z"] + 0.06
        sob &= back[:, 2] > L["waist_z"] - 0.06
        S_["back_standoff_max_cm"] = round(float(np.nanmax(sd)) * 100, 2)
        S_["small_of_back_standoff_max_cm"] = round(float(np.nanmax(sd[sob])) * 100, 2) if sob.any() else None
        # front plane: sag between the bust points and set-back below the bust
        bx = abs(L["bust"].x)
        fr = co[co[:, 1] < -0.05]
        def ymin(x, z, h=0.008):
            m = (np.abs(fr[:, 0] - x) < h) & (np.abs(fr[:, 2] - z) < h)
            return float(fr[m, 1].min()) if m.any() else float("nan")
        yb = min(ymin(bx, L["bust_z"]), ymin(-bx, L["bust_z"]))
        # the V is open at x = 0 at the bust line; measure the bridge just below the V point
        zq = D["zB"] - 0.012
        S_["front_bridge_sag_cm (centre vs bust points, below V)"] = round(
            (ymin(D["xA"], zq) - min(ymin(bx, zq), ymin(-bx, zq))) * 100, 2)
        prof = [(round((z - L["floor"]) * 100, 1), round((ymin(-bx, z) - yb) * 100, 2))
                for z in np.arange(L["bust_z"], D["hem_z"] + 0.02, -0.04)]
        S_["front_setback_below_bust_cm (z above floor, setback)"] = prof
        # neckline at the back: cardigan top edge vs blouse at the nape
    if "blouse" in data:
        co = data["blouse"][0][data["blouse"][5]]
        top = co[co[:, 2] > np.percentile(co[:, 2], 99)]
        zt = float(np.median(top[:, 2]))
        Bn = band(bco, zt, 0.006); Cn = band(co, zt, 0.006)
        S_["neck_width_at_collar_cm"] = {"collar": round(float(np.ptp(Cn[:, 0])) * 100, 1), "skin": round(float(np.ptp(Bn[:, 0])) * 100, 1),
                                         "z_above_floor": round((zt - L["floor"]) * 100, 1)}
        btree = C.bvh_np(bco, C.world_mesh(fit)[1])
        ob = GAR["blouse"]; me = ob.data
        lay = me.attributes.get("collar")
        if lay is not None:
            cf = [p for p in me.polygons if lay.data[p.index].value == 1]
            cvi = np.unique([i for p in cf for i in p.vertices])
            sd = C.signed_dist(btree, data["blouse"][0][cvi], 0.3)
            S_["collar_skin_gap_cm"] = {"min": round(float(np.nanmin(sd)) * 100, 2), "max": round(float(np.nanmax(sd)) * 100, 2),
                                        "p50": round(float(np.nanmedian(sd)) * 100, 2)}
        if "cardigan" in data:
            cco = data["cardigan"][0][data["cardigan"][5]]
            nape = cco[(cco[:, 1] > 0) & (np.abs(cco[:, 0]) < 0.03)]
            nt = nape[nape[:, 2] > nape[:, 2].max() - 0.01]
            bt = C.bvh_np(*data["blouse"][:2])
            d = [bt.find_nearest(Vector(p), 0.1)[3] for p in nt]
            d = [x for x in d if x is not None]
            S_["cardigan_back_neck_to_blouse_cm"] = round(float(max(d)) * 100, 2) if d else None
    if "trousers" in data:
        co = data["trousers"][0][data["trousers"][5]]
        S_["trouser_waist_above_floor_cm"] = round((co[:, 2].max() - L["floor"]) * 100, 1)
        for sg, nm in ((1, "L"), (-1, "R")):
            leg = co[(np.sign(co[:, 0]) == sg) & (co[:, 2] < 0.15)]
            cy = leg[:, 1].mean()
            S_["hem_above_floor_cm_" + nm] = {"front": round((leg[leg[:, 1] < cy, 2].min() - L["floor"]) * 100, 1),
                                              "back": round((leg[leg[:, 1] >= cy, 2].min() - L["floor"]) * 100, 1),
                                              "hem_width_x_cm": round(float(np.ptp(leg[leg[:, 2] < leg[:, 2].min() + 0.01, 0])) * 100, 1)}
        bt = C.bvh_np(bco, C.world_mesh(fit)[1])
        for nm, z in (("hip", L["hip_z"]), ("thigh", L["crotch_z"] - 0.05), ("knee", L["kn_l"].z)):
            P_ = band(co, z, 0.006)
            sd = C.signed_dist(bt, P_, 0.3)
            S_["trouser_ease_%s_cm" % nm] = {"min": round(float(np.nanmin(sd)) * 100, 2), "p50": round(float(np.nanmedian(sd)) * 100, 2),
                                            "max": round(float(np.nanmax(sd)) * 100, 2)}
    return S_


NUM = {"body": BODY, "landmarks_cm": {k: (round(v * 100, 1) if isinstance(v, float) else [round(c * 100, 1) for c in v])
                                       for k, v in L.items() if k != "P" and (isinstance(v, float) or hasattr(v, "x"))},
       "mesh": FACTS, "poses": {}}
POSES = ["rest", "armsdown", "rforearm90", "narrow"]
for pose in POSES:
    R, bco, data = check_pose(pose)
    if pose in ("rest", "armsdown", "narrow"):
        R["silhouette"] = silhouette(pose, bco, data)
    NUM["poses"][pose] = R
    log("pose", pose, json.dumps(R))
with open(os.path.join(C.OUT, "numbers.json"), "w") as f:
    json.dump(NUM, f, indent=1)

# ----------------------------------------------------------------------------- renders
if not A.get("norender"):
    C.setup_render("WORKBENCH", 1600, 0.6)
    sc = bpy.context.scene
    sc.display.shading.light = 'STUDIO'
    sc.display.shading.color_type = 'MATERIAL'
    sc.display.shading.show_specular_highlight = False    # matte cloth: no studio specular
    items = []
    cz = (L["top"] if "top" in L else 1.40)
    full_c, full_o = (0, 0, 0.62), 1.45
    for pose in ("rest", "armsdown", "rforearm90"):
        C.set_pose(arm, pose)
        for v in ("front", "left", "back", "tq"):
            p = os.path.join(LOOK, "%s_%s.png" % (pose, v)); C.shoot(p, v, full_c, full_o, 1600, 0.6)
            items.append((p, "%s %s" % (pose, v)))
    C.set_pose(arm, "narrow")
    for v in ("front", "tq"):
        p = os.path.join(LOOK, "narrow_%s.png" % v); C.shoot(p, v, full_c, full_o, 1600, 0.6)
        items.append((p, "narrow %s" % v))
    C.set_pose(arm, "armsdown")
    if "cardigan" in GAR:
        GAR["cardigan"].hide_render = True
        for v in ("front", "left", "back", "tq"):
            p = os.path.join(LOOK, "armsdown_nocardigan_%s.png" % v); C.shoot(p, v, full_c, full_o, 1600, 0.6)
            items.append((p, "no cardigan %s" % v))
        GAR["cardigan"].hide_render = False
    for v in ("front", "left", "tq", "back"):
        p = os.path.join(LOOK, "close_neck_%s.png" % v); C.shoot(p, v, (0, 0, 1.10), 0.42, 1600, 1.0)
        items.append((p, "neck %s" % v))
    for v, el in ((60.0, -25.0), (120.0, -25.0)):
        p = os.path.join(LOOK, "close_armpit_%d.png" % v)
        C.shoot(p, v, (0.17, 0.0, 1.00), 0.45, 1600, 1.0, elev=el)
        items.append((p, "armpit az %d" % v))
    for az in (145.0, -145.0):
        p = os.path.join(LOOK, "armsdown_tqback_%d.png" % az); C.shoot(p, az, full_c, full_o, 1600, 0.6)
        items.append((p, "armsdown 3/4 back %d" % az))
    C.set_pose(arm, "rest")
    for az, el in ((90.0, 0.0), (-90.0, 0.0), (35.0, -10.0)):
        p = os.path.join(LOOK, "close_hemwaist_%d.png" % az)
        C.shoot(p, az, (0.0, 0.0, 0.84), 0.40, 1600, 1.0, elev=el)
        items.append((p, "hem+waist side az %d" % az))
    p = os.path.join(LOOK, "close_armpit_rest.png"); C.shoot(p, 90.0, (0.17, 0.0, 1.00), 0.50, 1600, 1.0, elev=-20)
    items.append((p, "armpit rest"))
    import sheet
    sheet.make(os.path.join(C.OUT, "contact_sheet.png"), items, 6, 520, "MARIA V8 GARMENTS")

# ----------------------------------------------------------------------------- save + export + proof
C.reset_pose(arm)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(C.OUT, "maria_garments_v8.blend"))
if not A.get("noexport"):
    names = {"cardigan": "Maria_Cardigan_v8.fbx", "trousers": "Maria_Trousers_v8.fbx", "blouse": "Maria_BlouseUC_v8.fbx"}
    paths = {}
    for k, ob in GAR.items():
        for o in GAR.values():
            o.hide_set(False)
        paths[k] = os.path.join(C.EXP, names[k])
        C.export_fbx(arm, [ob], paths[k])
    proof = {}
    for k, p in paths.items():
        proof[k] = {"file": C.fbx_node_scales(p)}
    for k, p in paths.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.unit_settings.scale_length = 0.01
        bpy.ops.import_scene.fbx(filepath=p, use_anim=False)
        a = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        ms = [o for o in bpy.data.objects if o.type == 'MESH']
        bpy.context.view_layer.update()
        m = ms[0]
        co = np.array([(m.matrix_world @ v.co)[:] for v in m.data.vertices])
        proof[k]["reimport"] = {"root": a.name, "root_scale": [round(s, 5) for s in a.scale],
                                "bones": len(a.data.bones), "mesh": m.name, "mesh_scale": [round(s, 5) for s in m.scale],
                                "mesh_bounds_cm_min": [round(float(x), 1) for x in co.min(0)],
                                "mesh_bounds_cm_max": [round(float(x), 1) for x in co.max(0)],
                                "materials": [s.material.name if s.material else None for s in m.material_slots],
                                "vertex_groups": len(m.vertex_groups)}
    log("proof", json.dumps(proof))
    with open(os.path.join(C.OUT, "fbx_proof.json"), "w") as f:
        json.dump(proof, f, indent=1)
log("done")
