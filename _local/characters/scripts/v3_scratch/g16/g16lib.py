# G15 shared helpers: arrays, raycast height maps, slices (B15 slicing code), measures, test pose.
import bpy, sys, os, math, json
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

P = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
sys.path.insert(0, P + "scripts/garments/v14")
import v8common as C  # noqa: E402

cm = lambda d: d * 100.0
Z = np.array([0, 0, 1.0])
NS = {}


def arrays(o, posed=False, skip_mats=()):
    if posed:
        dg = bpy.context.evaluated_depsgraph_get()
        e = o.evaluated_get(dg); me = e.to_mesh()
    else:
        me = o.data
    M = np.array(o.matrix_world)
    V = np.array([v.co[:] for v in me.vertices]); V = V @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles()
    T = np.array([t.vertices[:] for t in me.loop_triangles if t.material_index not in skip_mats], dtype=np.int64)
    if posed:
        e.to_mesh_clear()
    return V, T


def bvh(V, T):
    return BVHTree.FromPolygons([Vector(c) for c in V], [tuple(int(i) for i in t) for t in T])


def init_slicing(BV, BT):
    src = open(P + "scripts/v3_scratch/b15/b15_measure.py").read().split("\n")
    i0 = next(i for i, l in enumerate(src) if l.startswith("# ---------- slicing"))
    i1 = next(i for i, l in enumerate(src) if l.startswith("# ---------- landmarks"))
    seg = [l for l in src[i0:i1] if not l.startswith("def rec")]
    NS.update({"np": np, "cm": cm, "BV": BV, "BT": BT, "Z": Z})
    code = "\n".join(src[i0:i1])
    code = code.split("def rec(")[0]
    exec(code, NS)


def front_map(tree, xs, zs, y0=-1.0, sign=1.0):
    """y of the first hit of a ray from y0 along +y*sign for every (x,z); nan when no hit."""
    out = np.full((len(zs), len(xs)), np.nan)
    d = Vector((0, sign, 0))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            loc, n, fi, dist = tree.ray_cast(Vector((x, y0, z)), d, 3.0)
            if loc is not None:
                out[i, j] = loc.y
    return out


def bilinear(G, xs, zs, x, z):
    fx = np.clip((x - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001)
    fz = np.clip((z - zs[0]) / (zs[1] - zs[0]), 0, len(zs) - 1.001)
    j = fx.astype(int); i = fz.astype(int); a = fx - j; b = fz - i
    return (G[i, j] * (1 - a) * (1 - b) + G[i, j + 1] * a * (1 - b) + G[i + 1, j] * (1 - a) * b + G[i + 1, j + 1] * a * b)


def signed_dist(tree, pts, maxd=0.2):
    out = np.full(len(pts), np.nan); nrm = np.zeros((len(pts), 3)); near = np.zeros((len(pts), 3))
    for i, p in enumerate(pts):
        loc, n, fi, d = tree.find_nearest(Vector(p), maxd)
        if loc is None:
            continue
        s = (Vector(p) - loc).dot(n)
        out[i] = d if s >= 0 else -d; nrm[i] = n[:]; near[i] = loc[:]
    return out, nrm, near


def vg_weight(o, prefixes):
    """per-vertex sum of weights of the groups whose name starts with any prefix."""
    idx = {g.index for g in o.vertex_groups if any(g.name.startswith(p) for p in prefixes)}
    w = np.zeros(len(o.data.vertices))
    for v in o.data.vertices:
        for g in v.groups:
            if g.group in idx:
                w[v.index] += g.weight
    return np.clip(w, 0, 1)


def bone_w(arm, n, tail=False):
    b = arm.data.bones[n]
    return np.array(arm.matrix_world @ (b.tail_local if tail else b.head_local))


def bone_posed(arm, n):
    return np.array(arm.matrix_world @ arm.pose.bones[n].head)


# ------------------------------------------------------------------ measures (rest pose)
def front_profile(V, T, x, zlist):
    tr = bvh(V, T)
    return np.array([front_map(tr, [x], [z])[0, 0] for z in zlist])


def measure_rest(arm, objs, SOLE, N):
    """objs: dict tag -> (V, T) world rest. Returns dict of the G15 table numbers (cm)."""
    zw = lambda h: SOLE + h / 100.0
    R = {}
    BV, BT = objs["body"]
    xa = N["bust_point_l"][0] / 100.0
    hs = np.arange(84.0, 121.01, 0.5)
    for tag in ("body", "blouse", "cardigan"):
        V, T = objs[tag]
        tr = bvh(V, T)
        r = {}
        prof = {}
        for xn, x in (("apexL", xa), ("apexR", -xa), ("mid", 0.0)):
            y = front_map(tr, [x], [zw(h) for h in hs])[:, 0]
            prof[xn] = y
            ok = ~np.isnan(y)
            if ok.sum() < 5:
                r[xn] = None; continue
            band = ok & (hs >= 100) & (hs <= 112)
            if not band.any():
                r[xn] = None; continue
            ia = np.where(band)[0][np.nanargmin(y[band])]
            ha, ya = hs[ia], y[ia]
            below = ok & (hs < ha) & (hs >= ha - 10)
            ub = cm(np.nanmax(y[below]) - ya) if below.any() else None
            b88 = ok & (hs < ha) & (hs >= 88)
            step = cm(np.nanmax(y[b88]) - ya) if b88.any() else None
            r[xn] = {"apex_h": float(ha), "apex_y": round(cm(ya), 2), "bust_over_underbust": round(ub, 2) if ub is not None else None,
                     "inward_step_to_88": round(step, 2) if step is not None else None}
        # valley between the apexes, z 100..110
        xs = np.linspace(-xa, xa, 29)
        val = []
        for h in np.arange(100, 110.01, 1.0):
            y = front_map(tr, xs, [zw(h)])[0]
            if np.isnan(y[[0, -1]]).any() or np.isnan(y).sum() > 3:
                val.append(None); continue
            lin = y[0] + (y[-1] - y[0]) * (xs - xs[0]) / (xs[-1] - xs[0])
            val.append(round(cm(np.nanmax(y - lin)), 2))
        r["valley_100_110"] = val
        vv = [v for v in val if v is not None]
        r["valley_max"] = max(vv) if vv else None
        R[tag] = r
        R[tag + "_profile_apexL"] = [None if np.isnan(v) else round(cm(v), 2) for v in prof.get("apexL", [])]
    R["profile_h"] = hs.tolist()
    # sleeve girth at mid upper arm (plane perpendicular to the bone), and arm
    ex = {}
    for s in "lr":
        a, b = bone_w(arm, "upperarm_" + s), bone_w(arm, "lowerarm_" + s)
        q = (a + b) / 2; n = b - a
        row = {}
        for tag in ("body", "blouse", "cardigan"):
            V, T = objs[tag]
            L = NS["loop_at"](V, T, q, n, q)
            row[tag] = round(L["per"], 1) if L else None
        ex[s] = row
    R["mid_upper_arm_girth"] = ex
    # trousers girths
    TV, TT = objs["trousers"]
    tg = {}
    for lv in ("hip_buttock", "abdomen", "waist_at_0.60H"):
        z = zw(N[lv]["z_h"])
        q = np.array([0, BV[(np.abs(BV[:, 2] - z) < 0.005) & (np.abs(BV[:, 0]) < 0.02)][:, 1].mean(), z])
        Lb = NS["hslice"](z, q, BV, BT); Lt = NS["hslice"](z, q, TV, TT)
        tg[lv] = {"body": round(Lb["hull"], 1) if Lb else None, "trousers": round(Lt["hull"], 1) if Lt else None}
    th, ca, ft = bone_w(arm, "thigh_l"), bone_w(arm, "calf_l"), bone_w(arm, "foot_l")
    hem_h = cm(TV[TV[:, 0] > 0][:, 2].min() - SOLE)
    for lv, (a, b), h in (("mid_thigh", (th, ca), N["mid_thigh"]["z_h"]), ("knee", (th, ca), N["knee"]["z_h"]),
                          ("calf", (ca, ft), N["calf_max"]["z_h"]), ("hem+2", (ca, ft), hem_h + 2.0)):
        z = zw(h); t = (z - a[2]) / (b[2] - a[2]); q = a + t * (b - a); n = b - a
        Lb = NS["loop_at"](BV, BT, q, n, q); Lt = NS["loop_at"](TV, TT, q, n, q)
        tg[lv] = {"h": round(h, 1), "body": round(Lb["hull"], 1) if Lb else None, "trousers": round(Lt["hull"], 1) if Lt else None,
                  "trousers_wd": [round(Lt["wid_u"], 1), round(Lt["wid_w"], 1)] if Lt else None}
    tg["hem_h"] = round(hem_h, 1)
    R["trousers"] = tg
    return R


def clearance(objs, tags=("blouse", "cardigan", "trousers"), under=None):
    """min signed distance of garment verts to the body (cm): min, p1, count < 0.3 cm, count < 0."""
    BV, BT = objs["body"]
    tr = bvh(BV, BT)
    out = {}
    for tag in tags:
        V, _ = objs[tag]
        d, _, _ = signed_dist(tr, V, 0.05)
        d = d[~np.isnan(d)] * 100
        out[tag] = {"min": round(float(d.min()), 2), "p1": round(float(np.percentile(d, 1)), 2),
                    "n_lt03": int((d < 0.3).sum()), "n_lt0": int((d < 0).sum())}
    return out


# ------------------------------------------------------------------ test pose
def rot_bone_world(arm, name, axis, deg):
    pb = arm.pose.bones[name]
    h = pb.head.copy()
    R = Matrix.Rotation(math.radians(deg), 4, Vector(axis))
    pb.matrix = Matrix.Translation(h) @ R @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def test_pose(arm, arm_deg=8.0, elbow=15.0, knee=8.0, spine=20.0):
    C.reset_pose(arm)
    # upper back forward 20 deg in total over spine_03..05 (rotation about +X bends the top toward -Y = forward)
    for n, d in (("spine_03", spine * 0.4), ("spine_04", spine * 0.35), ("spine_05", spine * 0.25)):
        rot_bone_world(arm, n, (1, 0, 0), d)
    # head stays level: neck back by the same total
    rot_bone_world(arm, "neck_01", (1, 0, 0), -spine * 0.6)
    rot_bone_world(arm, "head", (1, 0, 0), -spine * 0.4)
    for s, sg in (("l", 1), ("r", -1)):
        a = math.radians(arm_deg)
        d_up = Vector((sg * math.sin(a), 0.02, -math.cos(a))).normalized()
        C.aim(arm, "upperarm_" + s, "lowerarm_" + s, d_up)
        side = d_up.cross(Vector((0, -1, 0))).normalized()
        d_fo = Matrix.Rotation(math.radians(elbow), 3, side) @ d_up
        if d_fo.y > 0:
            d_fo = Matrix.Rotation(math.radians(-elbow), 3, side) @ d_up
        C.aim(arm, "lowerarm_" + s, "hand_" + s, d_fo)
        C.aim(arm, "hand_" + s, "middle_01_" + s, d_fo)
        # knee flex: calf back (rotate about X so the foot goes +Y), thigh forward a little to keep the foot under the hip
        rot_bone_world(arm, "thigh_" + s, (1, 0, 0), -knee * 0.5)
        rot_bone_world(arm, "calf_" + s, (1, 0, 0), knee)
        rot_bone_world(arm, "foot_" + s, (1, 0, 0), -knee * 0.5)
    bpy.context.view_layer.update()
    info = {}
    for s in "lr":
        S, E, W = (bone_posed(arm, n + "_" + s) for n in ("upperarm", "lowerarm", "hand"))
        info["arm_to_vertical_" + s] = round(math.degrees(Vector(E - S).angle(Vector((0, 0, -1)))), 1)
        info["elbow_" + s] = round(math.degrees(Vector(E - S).angle(Vector(W - E))), 1)
        info["ankle_" + s] = [round(cm(c), 1) for c in bone_posed(arm, "foot_" + s)]
    return info


def posed_checks(objs_p, SOLE, N):
    """test pose: widest width at z 107 (all garments), body poke counts, cardigan in blouse, leg crossing."""
    zw = lambda h: SOLE + h / 100.0
    R = {}
    allV = np.vstack([objs_p[t][0] for t in ("blouse", "cardigan")])
    band = np.abs(allV[:, 2] - zw(107)) < 0.005
    R["width_z107_garments"] = round(cm(allV[band, 0].ptp()), 1) if band.any() else None
    BV = objs_p["body"][0]; bb = np.abs(BV[:, 2] - zw(107)) < 0.005
    R["width_z107_body"] = round(cm(BV[bb, 0].ptp()), 1)
    # widest over 100..115
    best = 0; bh = None
    for h in np.arange(100, 115.1, 1.0):
        b = np.abs(allV[:, 2] - zw(h)) < 0.005
        if b.any() and allV[b, 0].ptp() > best:
            best = allV[b, 0].ptp(); bh = h
    R["width_max_100_115"] = [round(cm(best), 1), bh]
    R["clearance"] = clearance(objs_p)
    # cardigan inside blouse
    BlV, BlT = objs_p["blouse"]; tb = bvh(BlV, BlT)
    d, _, _ = signed_dist(tb, objs_p["cardigan"][0], 0.02)
    d = d[~np.isnan(d)] * 100
    R["cardigan_vs_blouse"] = {"n_lt0": int((d < 0).sum()), "min": round(float(d.min()), 2) if len(d) else None}
    # trouser legs: per 1 cm slice below crotch-3, gap between leg loops (x of left min - x of right max)
    TV = objs_p["trousers"][0]
    side = objs_p["trousers_side"]
    gaps = []
    for h in np.arange(8, N["crotch_h"] - 3, 1.0):
        b = np.abs(TV[:, 2] - zw(h)) < 0.005
        L = TV[b & (side > 0)]; Rr = TV[b & (side < 0)]
        if len(L) and len(Rr):
            gaps.append((float(h), round(cm(L[:, 0].min() - Rr[:, 0].max()), 2)))
    R["leg_gap_min"] = min(gaps, key=lambda g: g[1]) if gaps else None
    R["leg_gap_mid_thigh"] = [g for g in gaps if abs(g[0] - 56) < 0.6]
    return R


# ------------------------------------------------------------------ extra measures (G15)
def radial_girth(tree, q, n, nd=36, maxd=0.25):
    n = Vector(n).normalized(); u = n.orthogonal().normalized(); w = n.cross(u)
    pts = []
    for k in range(nd):
        t = 2 * math.pi * k / nd
        d = u * math.cos(t) + w * math.sin(t)
        loc, nn, fi, dist = tree.ray_cast(Vector(q), d, maxd)
        if loc is None:
            return None, None
        pts.append(np.array(loc[:]))
    P_ = np.array(pts)
    per = float(np.linalg.norm(P_ - np.roll(P_, 1, axis=0), axis=1).sum())
    rad = float(np.mean([np.linalg.norm(p - np.array(q)) for p in P_]))
    return round(cm(per), 1), round(cm(rad), 2)


def extra_measures(arm, objs, SOLE, N):
    zw = lambda h: SOLE + h / 100.0
    R = {}
    trees = {t: bvh(*objs[t]) for t in ("body", "blouse", "cardigan")}
    sl = {}
    for s in "lr":
        a, b = bone_w(arm, "upperarm_" + s), bone_w(arm, "lowerarm_" + s)
        row = {}
        for f in (0.35, 0.5, 0.65):
            q = a + f * (b - a)
            row["t%.2f" % f] = {t: radial_girth(trees[t], q, b - a) for t in ("body", "blouse", "cardigan")}
        sl[s] = row
    R["sleeve_radial"] = sl
    # side silhouette (min y over |x|<15 cm) for outer layer (blouse+cardigan)
    hs = np.arange(84.0, 121.01, 0.5)
    out = {}
    for tag, tl in (("outer", ("blouse", "cardigan")), ("blouse", ("blouse",)), ("body", ("body",))):
        V = np.vstack([objs[t][0] for t in tl])
        V = V[np.abs(V[:, 0]) < 0.15]
        prof = []
        for h in hs:
            b = np.abs(V[:, 2] - zw(h)) < 0.0025
            prof.append(V[b, 1].min() if b.any() else np.nan)
        prof = np.array(prof)
        band = (hs >= 100) & (hs <= 112) & ~np.isnan(prof)
        if not band.any():
            out[tag] = None; continue
        ia = np.where(band)[0][np.nanargmin(prof[band])]
        ha = hs[ia]
        bel = (hs < ha) & (hs >= 88) & ~np.isnan(prof)
        # largest inward step going down: max over z<apex of (y - running min of y from the apex down)
        steps = []
        run = prof[ia]
        for i in range(ia - 1, -1, -1):
            if hs[i] < 88 or np.isnan(prof[i]):
                continue
            steps.append(prof[i] - run)
        out[tag] = {"apex_h": float(ha), "apex_y": round(cm(prof[ia]), 2),
                    "bust_over_underbust": round(cm(np.nanmax(prof[(hs < ha) & (hs >= ha - 10)]) - prof[ia]), 2),
                    "inward_step_to_88": round(cm(max(steps)), 2) if steps else None,
                    "profile": [None if np.isnan(v) else round(cm(v), 2) for v in prof]}
    out["h"] = hs.tolist()
    R["side_silhouette"] = out
    R["back_line"] = back_line(objs, SOLE)
    return R


def back_line(objs, SOLE, tags=("body", "cardigan")):
    """side slice at the spine (|x| < 1 cm): rearmost y per 1 cm, z 76..132 (cm). Also the rearmost point and hem y."""
    zw = lambda h: SOLE + h / 100.0
    hs = np.arange(76.0, 132.01, 1.0)
    out = {"h": hs.tolist()}
    for t in tags:
        V = objs[t][0]; V = V[np.abs(V[:, 0]) < 0.01]
        prof = []
        for h in hs:
            b = np.abs(V[:, 2] - zw(h)) < 0.005
            prof.append(round(cm(V[b, 1].max()), 2) if b.any() else None)
        out[t] = prof
    return out


# ------------------------------------------------------------------ G16 additions
def rot_local_axis(arm, name, axis, deg):
    rot_bone_world(arm, name, axis, deg)


def test_pose2(arm, P2=None):
    """test pose 2 (newer target pose). Angles in degrees. +X rotation = top goes forward (flexion)."""
    P2 = P2 or {}
    pel = P2.get("pelvis_post_tilt", 9.0)
    ext1 = P2.get("spine_01_ext", 5.0); ext2 = P2.get("spine_02_ext", 5.0)
    s3, s4, s5 = P2.get("spine_03", 9.0), P2.get("spine_04", 12.0), P2.get("spine_05", 11.0)
    protL, protR = P2.get("clav_prot_l", 6.5), P2.get("clav_prot_r", 10.0)
    drop = P2.get("clav_drop", 3.0)
    addL, addR = P2.get("add_l", 3.5), P2.get("add_r", 2.5)
    exL, exR = P2.get("ext_l", 6.0), P2.get("ext_r", 7.0)
    elbow = P2.get("elbow", 15.0)
    elbL, elbR = P2.get("elbow_l", elbow), P2.get("elbow_r", elbow)
    C.reset_pose(arm)
    # pelvis posterior tilt: top of the pelvis back (-X), legs counter-rotated so they stay vertical
    rot_bone_world(arm, "pelvis", (1, 0, 0), -pel)
    for s in "lr":
        rot_bone_world(arm, "thigh_" + s, (1, 0, 0), pel)
    rot_bone_world(arm, "spine_01", (1, 0, 0), -ext1)
    rot_bone_world(arm, "spine_02", (1, 0, 0), -ext2)
    rot_bone_world(arm, "spine_03", (1, 0, 0), s3)
    rot_bone_world(arm, "spine_04", (1, 0, 0), s4)
    rot_bone_world(arm, "spine_05", (1, 0, 0), s5)
    net = -pel - ext1 - ext2 + s3 + s4 + s5
    if P2.get("neck02_cancel") and "neck_02" in arm.pose.bones:
        rot_bone_world(arm, "neck_02", (1, 0, 0), -net)        # P16 run6: neck_01 0, neck_02 cancels the pitch, head level
    else:
        rot_bone_world(arm, "neck_01", (1, 0, 0), -net * 0.6)
        rot_bone_world(arm, "head", (1, 0, 0), -net * 0.4)
    # clavicles: protraction (lateral end forward) about Z, drop (lateral end down) about Y
    rot_bone_world(arm, "clavicle_l", (0, 0, 1), -protL)
    rot_bone_world(arm, "clavicle_r", (0, 0, 1), protR)
    rot_bone_world(arm, "clavicle_l", (0, 1, 0), drop)
    rot_bone_world(arm, "clavicle_r", (0, 1, 0), -drop)
    for s, sg, ad, ex, elbow in (("l", 1, addL, exL, elbL), ("r", -1, addR, exR, elbR)):
        abd = P2.get("abd_" + s)
        a = math.radians(abd if abd is not None else 8.0 - ad); e = math.radians(ex)
        d_up = Vector((sg * math.sin(a), math.sin(e), -math.cos(a) * math.cos(e))).normalized()
        C.aim(arm, "upperarm_" + s, "lowerarm_" + s, d_up)
        side = d_up.cross(Vector((0, -1, 0))).normalized()
        d_fo = Matrix.Rotation(math.radians(elbow), 3, side) @ d_up
        if d_fo.y > d_up.y:
            d_fo = Matrix.Rotation(math.radians(-elbow), 3, side) @ d_up
        C.aim(arm, "lowerarm_" + s, "hand_" + s, d_fo)
        C.aim(arm, "hand_" + s, "middle_01_" + s, d_fo)
    bpy.context.view_layer.update()
    info = {"net_trunk_flex": net}
    for s in "lr":
        S, E, W = (bone_posed(arm, n + "_" + s) for n in ("upperarm", "lowerarm", "hand"))
        info["arm_to_vertical_" + s] = round(math.degrees(Vector(E - S).angle(Vector((0, 0, -1)))), 1)
        info["elbow_" + s] = round(math.degrees(Vector(E - S).angle(Vector(W - E))), 1)
    return info


def set_named_pose(arm, pose):
    if pose == "rest":
        C.reset_pose(arm); return {}
    if pose == "test":
        return test_pose(arm)
    if pose == "test2":
        return test_pose2(arm, load_p16())
    raise ValueError(pose)


def load_p16():
    """P16_pose.md is read as data only; returns None (default values) unless a parsable json block exists."""
    p = P + "drafts/animtest/P16_pose.md"
    if not os.path.exists(p):
        return None
    # P16_pose.md (2026-11-24, run6 final) values, read as data and typed in here
    return {"pelvis_post_tilt": 10.0, "spine_01_ext": 4.0, "spine_02_ext": 5.0, "spine_03": 10.0, "spine_04": 12.0, "spine_05": 8.0,
            "neck02_cancel": True, "clav_prot_l": 6.5, "clav_prot_r": 10.0, "clav_drop": 3.0, "add_l": 3.5, "add_r": 2.5,
            "ext_l": 3.0, "ext_r": 3.0, "elbow_l": 17.6, "elbow_r": 13.8,
            "abd_l": 13.1, "abd_r": 11.4}   # P16 measured v3n abduction (A15 world, f150); replaces the 8-minus-adduction guess


def neighbours(o):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
    bm.free()
    return nb


def lap_rough(V, nb):
    return np.array([np.linalg.norm(V[i] - V[n].mean(0)) if n else 0.0 for i, n in enumerate(nb)])


# ---------------------------------------------------------------- G16 weights + posed poke
def weight_matrix(o):
    """dense (nV, nG) weight matrix and group names."""
    names = [g.name for g in o.vertex_groups]
    W = np.zeros((len(o.data.vertices), len(names)), np.float32)
    for v in o.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    return W, names


def set_weights(o, W, rows):
    """write rows of W (nV, nG in o.vertex_groups order) back to the object (only the given vertex rows)."""
    vgs = list(o.vertex_groups)
    rows = np.asarray(rows)
    for gi, vg in enumerate(vgs):
        vg.remove([int(i) for i in rows])
        col = W[rows, gi]
        nz = rows[col > 1e-6]
        for i in nz:
            vg.add([int(i)], float(W[i, gi]), 'REPLACE')


def limit_norm(W, k=4):
    """keep the k largest weights per row and normalise."""
    W = W.copy()
    if W.shape[1] > k:
        idx = np.argsort(-W, axis=1)[:, k:]
        np.put_along_axis(W, idx, 0.0, axis=1)
    s = W.sum(1, keepdims=True)
    return np.where(s > 1e-8, W / np.maximum(s, 1e-8), W)


def body_to_garment_map(arm, bnames, gnames):
    """body group index -> garment group index (same bone, else nearest ancestor present in the garment)."""
    gi = {n: i for i, n in enumerate(gnames)}
    out = np.full(len(bnames), -1)
    for j, n in enumerate(bnames):
        b = arm.data.bones.get(n)
        while b is not None and b.name not in gi:
            b = b.parent
        if b is not None:
            out[j] = gi[b.name]
        elif n in gi:
            out[j] = gi[n]
    return out


def transfer_body_weights(arm, body, BV, BT, btree, o, V):
    """per garment vertex: body weights at the nearest body point (barycentric), mapped into the garment groups. Returns (Wt, dist)."""
    WB, bn = weight_matrix(body)
    WG, gn = weight_matrix(o)
    mp = body_to_garment_map(arm, bn, gn)
    Wt = np.zeros_like(WG); dist = np.full(len(V), np.nan)
    for i, p in enumerate(V):
        loc, n, fi, d = btree.find_nearest(Vector(p), 0.3)
        if loc is None:
            continue
        a, b, c = BV[BT[fi]]
        v0, v1, v2 = b - a, c - a, np.array(loc[:]) - a
        d00, d01, d11 = v0 @ v0, v0 @ v1, v1 @ v1; d20, d21 = v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        if abs(den) < 1e-14:
            bw = np.array([1 / 3, 1 / 3, 1 / 3])
        else:
            vv = (d11 * d20 - d01 * d21) / den; ww = (d00 * d21 - d01 * d20) / den
            bw = np.clip(np.array([1 - vv - ww, vv, ww]), 0, 1); bw /= bw.sum()
        wb = bw @ WB[BT[fi]]
        for j in np.nonzero(wb > 1e-5)[0]:
            if mp[j] >= 0:
                Wt[i, mp[j]] += wb[j]
        dist[i] = d
    return Wt, dist


def poke(o_g, o_b, cut=-0.03, clr=0.0):
    """posed signed distance of garment verts to the posed body (evaluated meshes). Returns d (m), excluding nothing."""
    BV, BT = arrays(o_b, posed=True)
    tr = bvh(BV, BT)
    V = arrays(o_g, posed=True)[0]
    d, _, _ = signed_dist(tr, V, 0.05)
    return d, V
