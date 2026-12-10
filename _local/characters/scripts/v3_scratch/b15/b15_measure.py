# B15: measure the bare body of MariaElder_R3N in rest pose. Read-only: imports FBX, measures, renders.
# No save of .blend, no export. Run: blender --background --python b15_measure.py
import bpy, json, math, os
import numpy as np
from mathutils import Vector

ROOT = "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/"
EXP = ROOT + "export/"
OUT_IMG = ROOT + "clips/b15_body/"
OUT_JSON = ROOT + "scripts/v3_scratch/b15/b15_numbers.json"
os.makedirs(OUT_IMG, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
objs = {}
for tag, f in [("body", "MariaElder_R3N_body.fbx"), ("face", "MariaElder_R3N_face.fbx")]:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=EXP + f)
    new = set(bpy.data.objects) - before
    objs[tag] = {o.type: o for o in new if o.type in ("MESH", "ARMATURE")}

def mesh_arrays(o):
    me = o.data
    me.calc_loop_triangles()
    M = np.array(o.matrix_world)
    V = np.array([v.co[:] for v in me.vertices])
    V = (V @ M[:3, :3].T) + M[:3, 3]
    T = np.array([t.vertices[:] for t in me.loop_triangles], dtype=np.int64)
    return V, T

BV, BT = mesh_arrays(objs["body"]["MESH"])
FV, FT = mesh_arrays(objs["face"]["MESH"])
arm = objs["body"]["ARMATURE"]
def bone(n, tail=False):
    b = arm.data.bones.get(n)
    if b is None:
        return None
    return np.array(arm.matrix_world @ (b.tail_local if tail else b.head_local))

SOLE = BV[:, 2].min()
VERTEX = max(FV[:, 2].max(), BV[:, 2].max())
STATURE = VERTEX - SOLE
H = lambda z: (z - SOLE) * 100.0  # height above sole, cm
cm = lambda d: d * 100.0
R = {"units": "FBX in cm (empty scale 0.01) -> Blender metres; values below in cm",
     "sole_z_m": float(SOLE), "vertex_z_m": float(VERTEX), "stature": cm(STATURE)}

# ---------- slicing ----------
def slice_mesh(V, T, p, n, u=None):
    n = np.array(n, float); n /= np.linalg.norm(n)  # copy: never normalise the caller's array
    p = np.asarray(p, float)
    d = (V - p) @ n
    d[np.abs(d) < 1e-7] = 1e-7
    s = d[T] > 0
    mask = ~(s.all(1) | (~s).all(1))
    segs = []
    for tri in T[mask]:
        pts = []
        for a, b in ((tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])):
            if (d[a] > 0) != (d[b] > 0):
                i, j = (a, b) if a < b else (b, a)
                t = d[i] / (d[i] - d[j])
                pt = V[i] + t * (V[j] - V[i])
                pts.append((tuple(np.round(pt / 2e-5).astype(np.int64)), pt))  # position key: joins UV-seam duplicates
        if len(pts) == 2:
            segs.append(pts)
    # components via union-find on edge keys
    parent = {}
    def find(k):
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]; k = parent[k]
        return k
    for (k1, _), (k2, _) in segs:
        parent[find(k1)] = find(k2)
    comps = {}
    for sg in segs:
        comps.setdefault(find(sg[0][0]), []).append((sg[0][1], sg[1][1]))
    if u is None:
        u = np.array([1.0, 0, 0]) if abs(n[0]) < 0.9 else np.array([0, 1.0, 0])
    u = u - n * (u @ n); u /= np.linalg.norm(u)
    w = np.cross(n, u)
    out = []
    for c in comps.values():
        A = np.array([s[0] for s in c]); B = np.array([s[1] for s in c])
        out.append({"A": A, "B": B, "per": float(np.linalg.norm(B - A, axis=1).sum()),
                    "a2": np.c_[(A - p) @ u, (A - p) @ w], "b2": np.c_[(B - p) @ u, (B - p) @ w]})
    return out, u, w

def contains(c, q2):
    a, b = c["a2"], c["b2"]
    y = q2[1]
    cond = (a[:, 1] > y) != (b[:, 1] > y)
    if not cond.any():
        return False
    xa = a[cond, 0] + (y - a[cond, 1]) * (b[cond, 0] - a[cond, 0]) / (b[cond, 1] - a[cond, 1])
    return int((xa > q2[0]).sum()) % 2 == 1

def hull_per(P):
    P = sorted(set(map(tuple, np.round(P, 6))))
    if len(P) < 3:
        return 0.0
    def cr(o, a, b): return (a[0]-o[0])*(b[1]-o[1]) - (a[1]-o[1])*(b[0]-o[0])
    lo, up = [], []
    for q in P:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(P):
        while len(up) >= 2 and cr(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    h = np.array(lo[:-1] + up[:-1])
    return float(np.linalg.norm(np.roll(h, -1, 0) - h, axis=1).sum())

def loop_at(V, T, p, n, q, u=None):
    comps, u, w = slice_mesh(V, T, p, n, u)
    q2 = np.array([(np.asarray(q) - p) @ u, (np.asarray(q) - p) @ w])
    best = None
    for c in comps:
        if contains(c, q2) and (best is None or c["per"] > best["per"]):
            best = c
    if best is None:
        return None
    P3 = np.vstack([best["A"], best["B"]])
    P2 = np.vstack([best["a2"], best["b2"]])
    return {"per": cm(best["per"]), "hull": cm(hull_per(P2)), "P3": P3,
            "wid_u": cm(P2[:, 0].ptp()), "wid_w": cm(P2[:, 1].ptp())}

Z = np.array([0, 0, 1.0])
def hslice(z, q=None, V=BV, T=BT):
    q = np.array([0, BV[:, 1].mean(), z]) if q is None else q
    L = loop_at(V, T, np.array([0, 0, z]), Z, q)
    if L:
        L["width"] = cm(L["P3"][:, 0].ptp()); L["depth"] = cm(L["P3"][:, 1].ptp())
    return L

def torso_ref(z):
    pts = BV[(np.abs(BV[:, 2] - z) < 0.005) & (np.abs(BV[:, 0]) < 0.02)]
    return np.array([0, pts[:, 1].mean() if len(pts) else -0.03, z])

def rec(name, L, z=None):
    if L is None:
        R[name] = None; return
    d = {k: round(L[k], 2) for k in ("per", "hull", "width", "depth", "wid_u", "wid_w") if k in L}
    if z is not None: d["z_h"] = round(H(z), 2)
    R[name] = d

# ---------- landmarks ----------
mid = BV[np.abs(BV[:, 0]) < 0.004]
# crotch: lowest midline vertex in pelvis range
crotch_z = mid[(mid[:, 2] > SOLE + 0.4) & (mid[:, 2] < SOLE + 0.95), 2].min()
R["crotch_h"] = H(crotch_z)

# bust points
def bust_pt(sign):
    m = (sign * BV[:, 0] > 0.03) & (sign * BV[:, 0] < 0.16) & (BV[:, 2] > SOLE + 0.85) & (BV[:, 2] < SOLE + 1.2)
    P = BV[m]; return P[np.argmin(P[:, 1])]
bl, br = bust_pt(1), bust_pt(-1)
bust_z = (bl[2] + br[2]) / 2
R["bust_point_l"] = [round(cm(x), 2) for x in bl]; R["bust_h"] = H(bust_z)
R["bust_spacing"] = cm(bl[0] - br[0])
# front profile through the bust x
def front_y(z, x0, hw=0.01):
    L = hslice(z, torso_ref(z))
    if not L: return np.nan
    P = L["P3"]; m = np.abs(P[:, 0] - x0) < hw
    return P[m, 1].min() if m.any() else np.nan
zs = np.arange(bust_z - 0.16, bust_z - 0.015, 0.002)
fy = np.array([front_y(z, bl[0]) for z in zs])
ub_z = zs[np.nanargmax(fy)]
R["underbust_h"] = H(ub_z)
R["bust_projection"] = cm(np.nanmax(fy) - bl[1])
R["bust_profile_below"] = [[round(H(z), 1), round(cm(y - bl[1]), 2)] for z, y in zip(zs[::5], fy[::5])]
rec("bust", hslice(bust_z, torso_ref(bust_z)), bust_z)
rec("underbust", hslice(ub_z, torso_ref(ub_z)), ub_z)

pelv = bone("pelvis")
# waist: narrowest torso perimeter between pelvis+5cm and underbust-3cm
best = None
for z in np.arange(pelv[2] + 0.05, ub_z - 0.03, 0.005):
    L = hslice(z, torso_ref(z))
    if L and (best is None or L["per"] < best[1]["per"]):
        best = (z, L)
waist_z = best[0]; rec("waist", best[1], waist_z); R["waist_h"] = H(waist_z)
# abdomen: most forward midline point between crotch+5 and waist
m = (np.abs(BV[:, 0]) < 0.04) & (BV[:, 2] > crotch_z + 0.05) & (BV[:, 2] < waist_z)
ab = BV[m][np.argmin(BV[m][:, 1])]
abd_z = ab[2]; rec("abdomen", hslice(abd_z, torso_ref(abd_z)), abd_z)
R["abdomen_forward_of_bust"] = cm(bl[1] - ab[1])
# buttock: most posterior point between crotch and waist
m = (np.abs(BV[:, 0]) < 0.12) & (BV[:, 2] > crotch_z) & (BV[:, 2] < waist_z) & (BV[:, 1] > 0)
bt = BV[m][np.argmax(BV[m][:, 1])]
hip_z = bt[2]; rec("hip_buttock", hslice(hip_z, torso_ref(hip_z)), hip_z)
backw = BV[(np.abs(BV[:, 0]) < 0.02) & (np.abs(BV[:, 2] - waist_z) < 0.005), 1].max()
R["buttock_projection_vs_back_waist"] = cm(bt[1] - backw)
# max hip width between crotch+2 and waist
mw = None
for z in np.arange(crotch_z + 0.02, waist_z, 0.005):
    L = hslice(z, torso_ref(z))
    if L and (mw is None or L["width"] > mw[1]["width"]): mw = (z, L)
R["hip_max_width"] = {"width": round(mw[1]["width"], 2), "z_h": round(H(mw[0]), 2), "per": round(mw[1]["per"], 2)}
prof_t = []
for hh in range(72, 112, 2):
    z = SOLE + hh / 100.0; L = hslice(z, torso_ref(z))
    if L: prof_t.append([hh, round(L["per"], 1), round(L["hull"], 1), round(L["width"], 1), round(L["depth"], 1)])
R["torso_profile_h_per_hull_w_d"] = prof_t
zw = SOLE + 0.60 * STATURE; rec("waist_at_0.60H", hslice(zw, torso_ref(zw)), zw)
R["waist_hip_ratio"] =R["waist"]["per"] / R["hip_buttock"]["per"]
R["waist_hip_ratio_hull"] = R["waist"]["hull"] / R["hip_buttock"]["hull"]

# ---------- legs (planes perpendicular to the bone axis) ----------
th, ca, ft = bone("thigh_l"), bone("calf_l"), bone("foot_l")
thr, car = bone("thigh_r"), bone("calf_r")
R["knee_h"] = H(ca[2]); R["ankle_joint_h"] = H(ft[2])
def on_axis(a, b, z):
    t = (z - a[2]) / (b[2] - a[2]); return a + t * (b - a)
def perp(a, b, z, side=None):
    n = b - a; q = on_axis(a, b, z)
    return loop_at(BV, BT, q, n, q)
zt = (crotch_z + ca[2]) / 2
L = perp(th, ca, zt); rec("mid_thigh", L, zt)
Lr = perp(thr, car, zt)
R["thigh_gap_mid"] = cm(L["P3"][:, 0].min() - Lr["P3"][:, 0].max()) if (L and Lr) else None
zg = crotch_z - 0.03
L1 = perp(th, ca, zg); L2 = perp(thr, car, zg)
R["thigh_gap_crotch-3cm"] = cm(L1["P3"][:, 0].min() - L2["P3"][:, 0].max()) if (L1 and L2) else None
rec("knee", perp(th, ca, ca[2] + 0.005), ca[2])
cbest, abest = None, None
for t in np.linspace(0.1, 0.55, 30):
    z = ca[2] + t * (ft[2] - ca[2]); L = perp(ca, ft, z)
    if L and (cbest is None or L["per"] > cbest[1]["per"]): cbest = (z, L)
for t in np.linspace(0.6, 0.93, 30):
    z = ca[2] + t * (ft[2] - ca[2]); L = perp(ca, ft, z)
    if L and (abest is None or L["per"] < abest[1]["per"]): abest = (z, L)
rec("calf_max", cbest[1], cbest[0]); rec("ankle_min", abest[1], abest[0])
fm = (BV[:, 0] > 0.02) & (BV[:, 2] < SOLE + 0.09)
R["foot_length"] = cm(BV[fm, 1].ptp())

# ---------- shoulder, arm, hand ----------
ua, la, hd = bone("upperarm_l"), bone("lowerarm_l"), bone("hand_l")
m1, m3h, m3t = bone("middle_01_l"), bone("middle_03_l"), bone("middle_03_l", True)
i1, p1 = bone("index_01_l"), bone("pinky_01_l")
# top silhouette profile (front view), left side
ALL = np.vstack([BV, FV])
prof = []
for x in np.arange(0.0, 0.30, 0.0025):
    mm = (np.abs(ALL[:, 0] - x) < 0.00125) & (ALL[:, 2] < bone("head")[2] - 0.02)
    if mm.any(): prof.append((x, ALL[mm, 2].max()))
prof = np.array(prof)
# neck mid: min perimeter of face-mesh neck loop between neck_01 z and menton
fm_mid = FV[np.abs(FV[:, 0]) < 0.004]
neck_front_y = fm_mid[np.abs(fm_mid[:, 2] - bone("neck_01")[2]) < 0.006, 1].min()
zz_ = np.arange(bone("neck_01")[2], bone("head")[2] - 0.01, 0.002)
fyz = []
for z in zz_:
    mm = np.abs(fm_mid[:, 2] - z) < 0.0015
    fyz.append(fm_mid[mm, 1].min() if mm.any() else np.nan)
fyz = np.array(fyz)
jump = fyz[1:] - fyz[:-1]  # most negative = profile jumps forward going up = underside of chin
jz = zz_[int(np.nanargmin(jump))]          # cervicomental junction (chin underside meets neck)
y_neck = fyz[int(np.nanargmin(jump))]
chin = fm_mid[(fm_mid[:, 2] > jz) & (fm_mid[:, 2] < jz + 0.05) & (fm_mid[:, 1] < y_neck - 0.03)]
menton_z = chin[:, 2].min()
R["cervicomental_junction_h"] = H(jz)
R["chin_h"] = H(menton_z); R["head_height"] = cm(VERTEX - menton_z)
R["heads_tall"] = STATURE / (VERTEX - menton_z)
# neck perpendicular to the neck axis, mid of neck_01 -> head joint
n0, hb = bone("neck_01"), bone("head")
qn = (n0 + hb) / 2
rec("neck_axis_mid", loop_at(FV, FT, qn, hb - n0, qn), qn[2])
nb = None
for z in np.arange(SOLE + 1.70 * 0 + bone("neck_01")[2] - 0.06, jz - 0.005, 0.0025):
    L = hslice(z, np.array([0, fm_mid[np.abs(fm_mid[:, 2] - z) < 0.004, 1].mean(), z]), FV, FT)
    if L and (nb is None or L["per"] < nb[1]["per"]): nb = (z, L)
rec("neck_min", nb[1], nb[0])
x_nb = nb[1]["width"] / 200.0 + 0.01
z_nb = np.interp(x_nb, prof[:, 0], prof[:, 1])
# turn point: first x beyond neck base where local top-line slope exceeds 30 deg down
slope = -np.degrees(np.arctan(np.gradient(prof[:, 1], prof[:, 0])))
xs = prof[:, 0]
cand = [i for i in range(len(xs)) if xs[i] > max(x_nb + 0.03, ua[0] - 0.01) and np.mean(slope[i:i+6]) > 30]
ia = cand[0] if cand else int(np.argmin(np.abs(xs - (ua[0] + 0.015))))
x_acr, z_acr = xs[ia], prof[ia, 1]
R["acromion_turn_point"] = {"x": round(cm(x_acr), 2), "h": round(H(z_acr), 2)}
R["acromion_h"] = H(z_acr)
R["shoulder_top_skin_width"] = cm(2 * x_acr)
R["gh_joint_breadth"] = cm(ua[0] - bone("upperarm_r")[0])
R["shoulder_slope_deg"] = math.degrees(math.atan2(z_nb - z_acr, x_acr - x_nb))
R["neck_base_point"] = {"x": round(cm(x_nb), 2), "h": round(H(z_nb), 2)}
acr = np.array([x_acr, ua[1], z_acr])
R["upper_arm_len_acromion_to_elbow_jc"] = cm(np.linalg.norm(la - acr))
R["upper_arm_len_joint_centres"] = cm(np.linalg.norm(la - ua))
R["forearm_len_joint_centres"] = cm(np.linalg.norm(hd - la))
R["arm_abduction_deg"] = math.degrees(math.acos(np.clip(((la - ua) / np.linalg.norm(la - ua)) @ np.array([0, 0, -1.0]), -1, 1)))
# mid upper arm (midpoint acromion-elbow, plane perpendicular to the humerus)
nu = la - ua; midp = (acr + la) / 2
q = ua + nu * (((midp - ua) @ nu) / (nu @ nu))
rec("mid_upper_arm", loop_at(BV, BT, q, nu, q), q[2])
dlt = ua + nu * 0.2
rec("deltoid_20pct_upper_arm", loop_at(BV, BT, dlt, nu, dlt), dlt[2])
nf = hd - la; fb, wb = None, None
for t in np.linspace(0.08, 0.5, 25):
    q = la + t * nf; L = loop_at(BV, BT, q, nf, q)
    if L and (fb is None or L["per"] > fb[1]["per"]): fb = (q[2], L)
for t in np.linspace(0.8, 1.0, 15):
    q = la + t * nf; L = loop_at(BV, BT, q, nf, q)
    if L and (wb is None or L["per"] < wb[1]["per"]): wb = (q[2], L)
rec("forearm_max", fb[1], fb[0]); rec("wrist_min", wb[1], wb[0])
# fingertip: farthest vertex along the distal phalanx line
d3 = (m3h - m1) / np.linalg.norm(m3h - m1)  # finger direction MCP -> distal joint
rel = BV - m3h; proj = rel @ d3
radial = np.linalg.norm(rel - np.outer(proj, d3), axis=1)
cm_ = (radial < 0.009) & (proj > 0) & (np.linalg.norm(rel, axis=1) < 0.04)
tip = BV[cm_][np.argmax(proj[cm_])]
R["hand_length_wrist_jc_to_tip"] = cm(np.linalg.norm(tip - hd))
R["middle_finger_mcp_jc_to_tip"] = cm(np.linalg.norm(tip - m1))
R["arm_total_acromion_to_tip_chain"] = R["upper_arm_len_acromion_to_elbow_jc"] + R["forearm_len_joint_centres"] + R["hand_length_wrist_jc_to_tip"]
R["fingertip_h"] = H(tip[2])
# hand breadth at the metacarpal heads
nh = m1 - hd; nh /= np.linalg.norm(nh)
qk = m1 - nh * 0.008
ub = (i1 - p1) if (i1 is not None and p1 is not None) else np.array([0, 1.0, 0])
L = loop_at(BV, BT, qk, nh, qk, u=ub)
if L:
    uu = ub - nh * (ub @ nh); uu /= np.linalg.norm(uu); ww = np.cross(nh, uu)
    P = L["P3"] - qk; pu, pw = P @ uu, P @ ww
    keep = np.abs(pw) < 0.018
    R["hand_breadth_mcp"] = cm(pu[keep].ptp())
    R["hand_loop_mcp_per"] = L["per"]
R["mcp_index_pinky_jc"] = cm(np.linalg.norm(i1 - p1)) if (i1 is not None and p1 is not None) else None

# ---------- sagittal: kyphosis, CVA ----------
def back_y(z):
    m = (np.abs(ALL[:, 0]) < 0.006) & (np.abs(ALL[:, 2] - z) < 0.004) & (ALL[:, 1] > 0)
    return ALL[m, 1].max() if m.any() else np.nan
def tangent_deg(z0):
    zz = np.arange(z0 - 0.03, z0 + 0.031, 0.005); yy = np.array([back_y(z) for z in zz]); ok = ~np.isnan(yy)
    k = np.polyfit(zz[ok], yy[ok], 1)[0]
    return math.degrees(math.atan(k))  # + means the back goes backward as z rises
c7z = bone("neck_01")[2]; t12z = bone("spine_02")[2] if bone("spine_02") is not None else waist_z + 0.05
R["kyphosis_surface_deg"] = abs(tangent_deg(t12z) - tangent_deg(c7z))
R["c7_h"] = H(c7z); R["t12_h"] = H(t12z)
ear = FV[(FV[:, 0] > 0.065) & (FV[:, 2] > bone("head")[2] - 0.05) & (FV[:, 2] < bone("head")[2] + 0.07) & (FV[:, 1] > -0.04)]
lat = ear[ear[:, 0] > ear[:, 0].max() - 0.025]
trag = np.array([0, lat[:, 1].min() + 0.003, (lat[:, 2].min() + lat[:, 2].max()) / 2])
c7 = np.array([0, back_y(c7z), c7z])
R["cva_deg_approx"] = math.degrees(math.atan2(trag[2] - c7[2], c7[1] - trag[1]))
R["occiput_y_minus_upperback_y"] = cm(FV[:, 1].max() - BV[(BV[:, 2] > t12z) & (BV[:, 2] < c7z), 1].max())
R["sitting_proxy_vertex_to_crotch"] = cm(VERTEX - crotch_z)
for k in ("crotch_h", "bust_h", "acromion_h", "waist_h"):
    R[k + "_ratio"] = R[k] / R["stature"]
R["sitting_proxy_ratio"] = R["sitting_proxy_vertex_to_crotch"] / R["stature"]
R["bust_minus_underbust"] = R["bust"]["per"] - R["underbust"]["per"]
R["pose"] = "A-pose rest (upper arm %.0f deg from vertical), from bone heads" % R["arm_abduction_deg"]

def clean(o):
    if isinstance(o, dict): return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)): return round(float(o), 2)
    if isinstance(o, np.integer): return int(o)
    return o
R = clean(R)
json.dump(R, open(OUT_JSON, "w"), indent=1)
print("B15JSON", json.dumps(R))

# ---------- renders ----------
LEVELS = [("neck (axis mid)", qn[2]), ("chin", menton_z), ("bust", bust_z), ("underbust", ub_z), ("waist", waist_z), ("abdomen", abd_z),
          ("hip", hip_z), ("crotch", crotch_z), ("mid thigh", zt), ("knee", ca[2]), ("calf", cbest[0]),
          ("ankle", abest[0]), ("acromion", z_acr)]
for tag in ("body", "face"):
    objs[tag]["MESH"].modifiers.clear() if False else None
grey = bpy.data.materials.new("b15grey"); grey.diffuse_color = (0.6, 0.6, 0.6, 1)
for tag in ("body", "face"):
    me = objs[tag]["MESH"]; me.data.materials.clear(); me.data.materials.append(grey); me.color = (0.62, 0.62, 0.62, 1)
    objs[tag]["ARMATURE"].hide_render = True
x0, x1 = BV[:, 0].min() - 0.05, BV[:, 0].max() + 0.05
y0, y1 = ALL[:, 1].min() - 0.05, ALL[:, 1].max() + 0.05
COLS = {"neck": (0.1, 0.5, 1), "acromion": (0.1, 0.5, 1)}
for name, z in LEVELS:
    cd = bpy.data.curves.new("lv_" + name, "CURVE"); cd.dimensions = "3D"; cd.bevel_depth = 0.0018
    sp = cd.splines.new("POLY"); sp.points.add(4)
    for i, (x, y) in enumerate([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]):
        sp.points[i].co = (x, y, z, 1)
    ob = bpy.data.objects.new("lv_" + name, cd); bpy.context.scene.collection.objects.link(ob)
    ob.color = (*COLS.get(name, (0.9, 0.15, 0.1)), 1)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "OBJECT"
sc.display.shading.show_cavity = False
sc.render.resolution_x, sc.render.resolution_y = 1100, 1800
sc.render.film_transparent = False
sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
sc.display.shading.background_type = "WORLD" if hasattr(sc.display.shading, "background_type") else None
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"; cam.data.ortho_scale = 1.72
cz = SOLE + 0.80
VIEWS = {"front": ((0, -4, cz), (math.radians(90), 0, 0)),
         "side": ((4, 0, cz), (math.radians(90), 0, math.radians(90))),
         "back": ((0, 4, cz), (math.radians(90), 0, math.radians(180)))}
texts = []
for v, (loc, rot) in VIEWS.items():
    for t in texts: bpy.data.objects.remove(t)
    texts = []
    for name, z in LEVELS:
        td = bpy.data.curves.new("t", "FONT"); td.body = "%s %.1f" % (name, H(z)); td.size = 0.025
        to = bpy.data.objects.new("t_" + name, td); sc.collection.objects.link(to)
        to.color = (0, 0, 0, 1); to.rotation_euler = rot
        if v == "front": to.location = (x1 - 0.17, y0 - 0.02, z + 0.004)
        elif v == "side": to.location = (x1 + 0.02, y1 - 0.17, z + 0.004)
        else: to.location = (x1 - 0.02, y1 + 0.02, z + 0.004)
        if v == "back": to.location = (x0 + 0.17, y1 + 0.02, z + 0.004)
        texts.append(to)
    cam.location = loc; cam.rotation_euler = rot
    sc.render.filepath = OUT_IMG + "b15_%s.png" % v
    bpy.ops.render.render(write_still=True)
# sheet
imgs = [np.array(bpy.data.images.load(OUT_IMG + "b15_%s.png" % v).pixels[:]).reshape(1800, 1100, 4) for v in ("front", "side", "back")]
sheet = np.concatenate(imgs, axis=1)
im = bpy.data.images.new("sheet", 3300, 1800, alpha=True)
im.pixels = sheet.ravel().tolist()
im.filepath_raw = OUT_IMG + "b15_sheet.png"; im.file_format = "PNG"; im.save()
print("B15DONE")
