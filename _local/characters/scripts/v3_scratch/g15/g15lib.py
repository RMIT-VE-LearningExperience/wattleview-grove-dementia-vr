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
