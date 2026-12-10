# G20: blouse v19 from v16. Rest shape change only (collar + top of front), measured in the true UE pose.
import bpy, sys, os, json, math, bmesh
import numpy as np
from mathutils import Vector
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g20")
import g20lib as L
sys.path.insert(0, L.P + "scripts/garments/v14")
import v8common as C

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PHI_EDGE_TO = float(A[0]) if A else 0.4      # deg: front edge angle after the remap
CLR = 0.0035                                   # m: target clearance of the collar to neck/body skin
OUTD = L.P + "export/garments/v19b/"
FR = [None, 0, 150, 240]
arm, O, D = L.setup()
bl = O["blouse"]; V0 = D["blouse"]["V"].copy(); n = len(V0)
LOG = {}

# ---- islands / materials
bm = bmesh.new(); bm.from_mesh(bl.data); bm.verts.ensure_lookup_table()
lab = -np.ones(n, int); k = 0
for v in bm.verts:
    if lab[v.index] >= 0: continue
    st = [v]; lab[v.index] = k
    while st:
        a = st.pop()
        for e in a.link_edges:
            o = e.other_vert(a)
            if lab[o.index] < 0: lab[o.index] = k; st.append(o)
    k += 1
nbr = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
mi = np.zeros(n, int)
for p in bl.data.polygons:
    for vi in p.vertices: mi[vi] = p.material_index
collar = mi == 1
sizes = np.bincount(lab); main = np.argmax(np.where(np.arange(k) == lab[collar][0], 0, sizes))  # largest non-collar island
bodyisl = (lab == main)
plk = np.zeros(n, bool)
for i in range(k):
    s = lab == i
    if s.sum() > 300 and not collar[s].any() and i != main: plk |= s   # placket strip
btn = (mi == 2)

# ---- geometry around the neck (rest)
c = np.array(arm.data.bones["neck_01"].head_local)
th = np.degrees(np.arctan2(V0[:, 0] - c[0], -(V0[:, 1] - c[1])))
z = V0[:, 2]
ZLIM = c[2] - 0.063           # height limit: no move below this (rest), = top of the upper button
ZFULL = c[2] - 0.035
bz = np.clip((z - ZLIM) / (ZFULL - ZLIM), 0, 1); bz = bz * bz * (3 - 2 * bz)

# front edge angle of the collar (per side) near the stand front
cf = collar & (np.abs(z - (c[2] - 0.02)) < 0.025) & (np.abs(th) < 60)
eL = th[cf & (th > 0)].min(); eR = -th[cf & (th < 0)].max()
LOG["edge_deg_L_R"] = [float(eL), float(eR)]


def remap(t, e, e2):
    a = np.abs(t); s = np.sign(t)
    return s * np.where(a >= e, e2 + (a - e) * (180 - e2) / (180 - e), a * e2 / e)


V1 = V0.copy()
thn = th.copy()
for side, e in ((1, eL), (-1, eR)):
    s = (np.sign(th) == side)
    thn[s] = remap(th[s], e, PHI_EDGE_TO)
dth = thn - th
# collar: full remap; body / placket front: remap only near the front (|th| < 25 full, 0 at 45) -> nothing under the cardigan sides
wf = np.where(collar, 1.0, np.clip((45 - np.abs(th)) / 20.0, 0, 1))
wf = np.where(btn, 0.0, wf)
mask = (bz > 0) & (collar | bodyisl | plk) & ~btn
ang = np.radians(dth * wf * bz)
dx = V0[:, 0] - c[0]; dy = V0[:, 1] - c[1]
# rotation about the vertical neck axis; th measured from -y towards +x
ca, sa = np.cos(-ang), np.sin(-ang)
# th = atan2(dx, -dy): rotating by +ang in th means (dx, -dy) rotated by +ang
u = dx; w = -dy
u2 = u * np.cos(ang) + w * np.sin(ang); w2 = -u * np.sin(ang) + w * np.cos(ang)
V1[mask, 0] = c[0] + u2[mask]; V1[mask, 1] = c[1] - w2[mask]
# buttons on the placket top: carry with the nearest placket vert (rigid shift per island)
for i in range(k):
    s = (lab == i) & btn
    if s.any():
        cen = V0[s].mean(0); j = np.argmin(np.where(mask & ~btn, np.linalg.norm(V0 - cen, axis=1), 9))
        V1[s] += (V1[j] - V0[j])
LOG["remap_max_cm"] = float(np.linalg.norm(V1 - V0, axis=1).max() * 100)

# ---- posed push-out against neck (face) and body, all frames
Wb = D["blouse"]["W"]
_, Wm, names = L.lbs(V0, Wb, L.skin_mats(None))
movable = mask | (collar & (bz > 0))
idx = np.nonzero(movable & ~btn)[0]


def posed_trees(fr):
    X = L.pose_all(D, fr, tags=("body", "face", "card"))
    return X, L.bvh(X["body"], D["body"]["T"]), L.bvh(X["face"], D["face"]["T"])


TR = {fr: posed_trees(fr) for fr in FR}


def sd(tree, p, maxd=0.03):
    loc, nr, fi, d = tree.find_nearest(Vector(p), maxd)
    if loc is None: return None
    return (Vector(p) - loc).dot(nr), np.array(nr[:])


for it in range(8):
    disp = np.zeros((n, 3)); hit = 0
    for fr in FR:
        S = L.skin_mats(fr); X = L.lbs(V1, Wb, S)[0]; Am = L.lbs_mats(Wm, names, S)
        _, tb, tf = TR[fr]
        for i in idx:
            best = None
            for t in (tf, tb):
                r = sd(t, X[i])
                if r is not None and (best is None or r[0] < best[0]): best = r
            if best is None or best[0] >= CLR: continue
            dp = (CLR - best[0] + 0.0005) * best[1]
            dr = np.linalg.solve(Am[i, :3, :3], dp)
            if np.linalg.norm(dr) > np.linalg.norm(disp[i]): disp[i] = dr
            hit += 1
    if hit == 0: break
    # smooth the field over the movable verts (keeps the edge clean), keep peaks by max
    for _ in range(6):
        Dn = disp.copy()
        for i in idx:
            nb = [j for j in nbr[i] if movable[j]]
            if nb:
                m = disp[nb].mean(0)
                Dn[i] = m if np.linalg.norm(m) > np.linalg.norm(disp[i]) else 0.5 * (disp[i] + m) if np.linalg.norm(disp[i]) > 0 else m
        disp = Dn
    disp[~movable] = 0
    V1 += disp
    LOG.setdefault("push", []).append([it, hit, float(np.linalg.norm(disp, axis=1).max() * 100)])
    print("PUSH", it, hit, np.linalg.norm(disp, axis=1).max() * 100)

mv = np.linalg.norm(V1 - V0, axis=1) * 100
LOG["move_max_cm"] = float(mv.max()); LOG["moved_verts_gt_0p1mm"] = int((mv > 0.01).sum())
LOG["move_below_zlim_max_cm"] = float(mv[z < ZLIM].max())
LOG["ZLIM_rest_m"] = float(ZLIM); LOG["ZLIM_rel_neck01_cm"] = -6.3
LOG["zlim_height_above_sole_cm"] = float((ZLIM - D["body"]["V"][:, 2].min()) * 100)
np.save(L.G20 + "v19_blouse_rest.npy", V1)
json.dump(LOG, open(L.G20 + "build_log.json", "w"), indent=1)
print("LOG", json.dumps(LOG))

# ---- write rest shape into Blouse, save work blend + FBX
me = bl.data
me.vertices.foreach_set("co", np.ascontiguousarray(V1 @ np.linalg.inv(np.array(bl.matrix_world))[:3, :3].T + np.linalg.inv(np.array(bl.matrix_world))[:3, 3]).ravel()); me.update()
for nm in ("Cardigan17", "Face"):
    bpy.data.objects.remove(bpy.data.objects[nm])
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v19b_work.blend", copy=True)
C.export_fbx(arm, [bl], OUTD + "MariaElder_Blouse_v19.fbx")
print("BUILD DONE")
