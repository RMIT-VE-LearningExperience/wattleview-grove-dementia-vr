# G17 build: cardigan v17 = v16 with a new FRONT made in pose v3n (test2), brought back to rest by inverse LBS.
# Back, sleeves, shoulders: no vertex move (weight 0). Same topology, UVs, slots, groups, weights.
# args after --: [--export 1] [--ease 0.8] [--fill 0.6] [--sag 0.5]
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, "C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/g17")
import g17lib as G
C = G.C
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OPT = {A[i].lstrip("-"): A[i + 1] for i in range(0, len(A) - 1, 2)}
EXPORT = OPT.get("export", "0") == "1"
EASE = float(OPT.get("ease", "1.2")) / 100.0
FILL = float(OPT.get("fill", "0.6"))
SAG = float(OPT.get("sag", "0.5")) / 100.0
SRC = G.P + "export/garments/v16/v16_work.blend"
OUTD = G.P + "export/garments/v17/"
SD = G.P + "scripts/v3_scratch/g17/"
LOG = {"ease_cm": EASE * 100, "fill": FILL, "sag_cm": SAG * 100}

bpy.ops.wm.open_mainfile(filepath=SRC)
arm = bpy.data.objects["root"]
OB = {k: bpy.data.objects[n] for k, n in (("body", "Body"), ("blouse", "Blouse"), ("cardigan", "Cardigan"), ("trousers", "Trousers"))}
o = OB["cardigan"]
for m in o.modifiers:
    if m.type == 'ARMATURE':
        LOG["armmod"] = {"dq": m.use_deform_preserve_volume, "obj": m.object.name, "vg": m.use_vertex_groups}
LOG["arm_matrix"] = np.round(np.array(arm.matrix_world), 4).tolist()
C.reset_pose(arm); bpy.context.view_layer.update()
BV0, BT0 = G.arrays(OB["body"])
SOLE = BV0[:, 2].min()
hh = lambda z: (z - SOLE) * 100.0
zw = lambda h: SOLE + h / 100.0
V0 = np.array([v.co[:] for v in o.data.vertices])
nV = len(V0)
mat_of_poly = np.array([p.material_index for p in o.data.polygons])
names = [m.name for m in o.data.materials]
iRIB, iBTN = names.index("M_rib"), names.index("M_btn_c")
vmat = np.zeros(nV, int)
for p in o.data.polygons:
    for vi in p.vertices:
        vmat[vi] = max(vmat[vi], p.material_index) if p.material_index != 0 else vmat[vi]
nb = G.neighbours(o)

# ------------------------------------------------------------------ pose + LBS matrices
G.set_named_pose(arm, "test2"); bpy.context.view_layer.update()
W, gn = G.weight_matrix(o)
Aw = np.array(arm.matrix_world); Ow = np.array(o.matrix_world)
Mb = np.zeros((len(gn), 4, 4))
for gi, n in enumerate(gn):
    pb = arm.pose.bones.get(n)
    Mb[gi] = (Aw @ np.array(pb.matrix) @ np.linalg.inv(np.array(pb.bone.matrix_local)) @ np.linalg.inv(Aw) @ Ow) if pb else np.eye(4)
Wn = W / np.maximum(W.sum(1, keepdims=True), 1e-8)
Mv = np.einsum("vg,gij->vij", Wn, Mb)                         # per-vertex skin matrix (object -> world posed)
P_lbs = np.einsum("vij,vj->vi", Mv, np.c_[V0, np.ones(nV)])[:, :3]
PV, PT = G.arrays(o, posed=True)
LOG["lbs_check_max_cm"] = round(float(np.abs(P_lbs - PV).max()) * 100, 4)
print("G17 lbs check cm", LOG["lbs_check_max_cm"])

# posed under-layers
BLV, BLT = G.arrays(OB["blouse"], posed=True)
BDV, BDT = G.arrays(OB["body"], posed=True)
tbl, tbd = G.bvh(BLV, BLT), G.bvh(BDV, BDT)
# posed cardigan map, buttons out; record which material each hit is
tris_all = []
me = o.data; me.calc_loop_triangles()
Tm = np.array([t.vertices[:] for t in me.loop_triangles if t.material_index != iBTN], dtype=np.int64)
Tmat = np.array([t.material_index for t in me.loop_triangles if t.material_index != iBTN])
tc = G.bvh(PV, Tm)
XS = np.arange(-0.18, 0.1801, 0.005)
ZS = np.arange(zw(76.0), zw(126.0), 0.005)
HZ = hh(ZS)
Gm = np.full((len(ZS), len(XS)), np.nan); Mh = np.full(Gm.shape, -1)
for i, z in enumerate(ZS):
    for j, x in enumerate(XS):
        loc, n, fi, d = tc.ray_cast(Vector((x, -1.0, z)), Vector((0, 1, 0)), 3.0)
        if loc is not None and n.y < -0.05:
            Gm[i, j] = loc.y; Mh[i, j] = Tmat[fi]
Ebl = G.front_map(tbl, XS, ZS); Ebd = G.front_map(tbd, XS, ZS)
Env = np.fmin(np.where(np.isnan(Ebl), np.inf, Ebl), np.where(np.isnan(Ebd), np.inf, Ebd))   # y of the most forward under-layer
Env[np.isinf(Env)] = np.nan
F = -Gm                       # forwardness of cloth
U = -(Env) + EASE             # minimum forwardness
panel = (Mh == 0)
LOG["ease_now_median_cm"] = round(float(np.nanmedian((F - (-Env))[panel & (HZ[:, None] < 100) & (HZ[:, None] > 88)])) * 100, 2)

# ------------------------------------------------------------------ target per column (side view), then valley fill per row
Tg = F.copy()
apexH = np.full(len(XS), np.nan); loH = np.full(len(XS), np.nan)
for j in range(len(XS)):
    col = F[:, j]; pm = panel[:, j] & ~np.isnan(col)
    band = pm & (HZ >= 96) & (HZ <= 112)
    if band.sum() < 4:
        continue
    ia = np.where(band)[0][np.nanargmax(col[band])]
    rib = (Mh[:, j] == iRIB) & (HZ < 92)
    if not rib.any():
        continue
    il = np.where(rib)[0].max()                     # top of the hem band
    apexH[j] = HZ[ia]; loH[j] = HZ[il]
    seg = np.arange(il, ia + 1)
    u = np.where(pm[seg], U[seg, j], np.nan)
    u[0] = col[il]; u[-1] = col[ia]
    hull = G16hull = None
    # upper hull in (h, f)
    xs_, fs_ = HZ[seg], u
    ok = ~np.isnan(fs_)
    up = []
    for p in zip(xs_[ok], fs_[ok]):
        while len(up) >= 2 and (up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0]) >= 0:
            up.pop()
        up.append(p)
    hx, hf = np.array(up).T
    hv = np.interp(xs_, hx, hf)
    # sag: cloth hangs from the bust, so add a soft forward bulge a little below the apex (lowers the apparent bust point)
    t = (HZ[seg] - HZ[il]) / max(HZ[ia] - HZ[il], 1e-6)
    hv = hv + SAG * np.sin(np.pi * np.clip(t, 0, 1)) ** 2 * np.exp(-((HZ[seg] - (HZ[ia] - 4.0)) / 6.0) ** 2) * (np.abs(XS[j]) < 0.16)
    Tg[seg, j] = np.where(pm[seg], hv, Tg[seg, j])
LOG["apexH_range"] = [float(np.nanmin(apexH)), float(np.nanmax(apexH))]; LOG["hemtop_range"] = [float(np.nanmin(loH)), float(np.nanmax(loH))]
# valley between the two sides: partial upper hull across x in the bust band
for i in range(len(ZS)):
    if not (92 <= HZ[i] <= 112):
        continue
    r = np.where(panel[i] & (np.abs(XS) <= 0.13), Tg[i], np.nan)
    ok = ~np.isnan(r)
    if ok.sum() < 10:
        continue
    up = []
    for p in zip(XS[ok], r[ok]):
        while len(up) >= 2 and (up[-1][0] - up[-2][0]) * (p[1] - up[-2][1]) - (up[-1][1] - up[-2][1]) * (p[0] - up[-2][0]) >= 0:
            up.pop()
        up.append(p)
    hx, hf = np.array(up).T
    hv = np.interp(XS, hx, hf)
    wv = math.sin(math.pi * np.clip((HZ[i] - 92) / 20.0, 0, 1))
    Tg[i] = np.where(ok, r + FILL * wv * (hv - r), Tg[i])

# displacement field on the panel, smooth, keep >= U, extend to rib/placket/buttons by normalised convolution
def smooth2(D, M, sig):
    k = np.arange(-int(3 * sig), int(3 * sig) + 1); g = np.exp(-0.5 * (k / sig) ** 2)
    Dz = np.where(M, D, 0.0); Wt = M.astype(float)
    for ax in (0, 1):
        f = lambda r: np.convolve(r, g, mode="same")
        Dz = np.apply_along_axis(f, ax, Dz); Wt = np.apply_along_axis(f, ax, Wt)
    return np.where(Wt > 1e-6, Dz / np.maximum(Wt, 1e-6), 0.0), Wt


Mk = panel & ~np.isnan(Tg) & ~np.isnan(F)
D = np.where(Mk, Tg - F, 0.0)
for it in range(6):
    D, _ = smooth2(D, Mk, 3.0)
    D = np.where(Mk, np.maximum(D, np.nan_to_num(U - F, nan=-1)), D)
Dfull, Wt = smooth2(D, Mk, 2.0)
Dfull, _ = smooth2(Dfull, Wt > 0.05, 3.0)
Dfull = np.clip(Dfull, -0.04, 0.05)
LOG["grid_D_cm"] = [round(float(Dfull.min()) * 100, 2), round(float(Dfull.max()) * 100, 2)]

# ------------------------------------------------------------------ G17 method B: posed-space Taubin smoothing of the front panel + push-out
x0, y0, z0 = V0[:, 0], V0[:, 1], V0[:, 2]
H0 = hh(z0)
sstep = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
# trunk centre per height (rest body), angle around the trunk: 0 = straight front
hb = np.arange(70, 140.1, 1.0); yc = []
for h_ in hb:
    pts = BV0[(np.abs(BV0[:, 2] - zw(h_)) < 0.004) & (np.abs(BV0[:, 0]) < 0.12)]
    yc.append((pts[:, 1].min() + pts[:, 1].max()) / 2 if len(pts) else np.nan)
yc = np.array(yc); ok = ~np.isnan(yc); yc = np.interp(hb, hb[ok], yc[ok])
ycv = np.interp(H0, hb, yc)
ang = np.degrees(np.arctan2(np.abs(x0), -(y0 - ycv)))           # 0 front, 90 side
ARM = np.clip(G.vg_weight(o, ["upperarm", "lowerarm", "hand"]), 0, 1)
hem_top = float(OPT.get("hemtop", "0"))
rib = vmat == iRIB; btn = vmat == iBTN
wang = 1 - sstep(68.0, 96.0, ang)
wzt = 1 - sstep(float(OPT.get("ztop0", "112")), float(OPT.get("ztop1", "121")), H0)
w = wang * wzt * (1 - sstep(0.02, 0.15, ARM)) * (H0 > 70)
w[w < 0.01] = 0.0
# hem band: held (boundary)
w[rib & (H0 < 88)] = 0.0
pan = (w > 0) & ~rib & ~btn                     # verts that are smoothed
car = (w > 0) & (rib | btn) & (H0 >= 88)        # placket + buttons: carried by the panel displacement
E = np.array([(e.vertices[0], e.vertices[1]) for e in o.data.edges])
deg = np.bincount(E.ravel(), minlength=nV).astype(float)


def lap(P, mask_nb):
    """umbrella vector using only neighbours in mask_nb."""
    S = np.zeros_like(P); n = np.zeros(nV)
    a, b = E[:, 0], E[:, 1]
    ma, mb = mask_nb[b], mask_nb[a]
    np.add.at(S, a[ma], P[b[ma]]); np.add.at(n, a[ma], 1)
    np.add.at(S, b[mb], P[a[mb]]); np.add.at(n, b[mb], 1)
    return np.where(n[:, None] > 0, S / np.maximum(n, 1)[:, None] - P, 0.0)


nbmask = ~rib & ~btn | (rib & (H0 < 88))        # panel verts see panel + hem band (fixed) neighbours, not placket/buttons
nbmask = nbmask & ~btn
P1 = PV.copy()
wp = np.where(pan, w, 0.0)[:, None]
NIT = int(OPT.get("nit", "220")); LAM, MU = 0.6, -0.62
idx = np.where(pan)[0]


def push(P, idx, tree, clr, lo):
    d, nrm, _ = G.signed_dist(tree, P[idx], 0.09)
    bad = ~np.isnan(d) & (d < clr) & (d > lo)
    P[idx[bad]] += nrm[bad] * (clr - d[bad])[:, None]
    return int(bad.sum())


CLR = float(OPT.get("clr", "0.45")) / 100.0
# per-vertex inward limit: room along -n0 to the first under-layer hit (blouse or body), minus CLR
dg = bpy.context.evaluated_depsgraph_get(); e_ = o.evaluated_get(dg); mm_ = e_.to_mesh()
N0 = np.array([v.normal[:] for v in mm_.vertices]); e_.to_mesh_clear()
room = np.full(nV, 0.0)
for i in idx:
    best = 0.10
    for tr in (tbl, tbd):
        loc, nn, fi, dist = tr.ray_cast(Vector(PV[i] - N0[i] * 1e-4), Vector(-N0[i]), 0.10)
        if loc is not None:
            best = min(best, dist)
    room[i] = max(best - CLR, 0.0)
LOG["room_cm_p5_p50"] = [round(float(np.percentile(room[idx], 5)) * 100, 2), round(float(np.median(room[idx])) * 100, 2)]


def limit(P):
    s_ = np.einsum("ij,ij->i", P[idx] - PV[idx], N0[idx])
    lo_ = -room[idx]
    bad = s_ < lo_
    P[idx[bad]] += N0[idx[bad]] * (lo_[bad] - s_[bad])[:, None]
for it in range(NIT):
    P1 += LAM * wp * lap(P1, nbmask)
    P1 += MU * wp * lap(P1, nbmask)
    limit(P1)
# plain Laplacian finish (a few passes) to remove the last ripples
for it in range(int(OPT.get("nlap", "20"))):
    P1 += 0.5 * wp * lap(P1, nbmask)
    limit(P1)
# carry placket + buttons: displacement diffusion from the panel (panel fixed)
Dd = P1 - PV
cidx = np.where(car)[0]
fixed = ~car
for _ in range(80):
    L = lap(Dd, np.ones(nV, bool))
    Dd[cidx] += 0.8 * L[cidx]
# buttons: one rigid shift per button island (mean displacement) so they stay round
import bmesh
bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen = np.zeros(nV, bool)
for vi in np.where(btn & car)[0]:
    if seen[vi]:
        continue
    st = [vi]; isl = []
    seen[vi] = True
    while st:
        v = st.pop(); isl.append(v)
        for e_ in bm.verts[v].link_edges:
            u = e_.other_vert(bm.verts[v]).index
            if not seen[u] and btn[u]:
                seen[u] = True; st.append(u)
    Dd[isl] = Dd[isl].mean(0)
bm.free()
P1 = PV + Dd
sel = np.where((pan | car) & (np.linalg.norm(Dd, axis=1) > 1e-7))[0]
LOG["method"] = "B posed Taubin %d + lap %d, push clr %.2f cm" % (NIT, int(OPT.get("nlap", "20")), CLR * 100)

# ------------------------------------------------------------------ inverse LBS -> rest
Minv = np.linalg.inv(Mv[sel])
R1 = V0.copy()
R1[sel] = np.einsum("vij,vj->vi", Minv, np.c_[P1[sel], np.ones(len(sel))])[:, :3]
mv = np.linalg.norm(R1 - V0, axis=1) * 100
LOG["moved_n"] = int((mv > 1e-4).sum()); LOG["move_max_cm"] = round(float(mv.max()), 2); LOG["move_mean_cm_moved"] = round(float(mv[mv > 1e-4].mean()), 2)
LOG["move_outside_sel_max_cm"] = float(np.delete(mv, sel).max())
o.data.vertices.foreach_set("co", R1.astype(np.float32).ravel()); o.data.update()
# smooth normals: clear custom split normals if any, all faces smooth, no sharp edges on the knit panel
LOG["had_custom_normals"] = bool(o.data.has_custom_normals)
if o.data.has_custom_normals:
    bpy.context.view_layer.objects.active = o
    bpy.ops.mesh.customdata_custom_splitnormals_clear()
nsharp = 0
for ed in o.data.edges:
    if ed.use_edge_sharp:
        nsharp += 1
LOG["sharp_edges"] = nsharp
LOG["flat_faces"] = int(sum(1 for p in o.data.polygons if not p.use_smooth))
for p in o.data.polygons:
    p.use_smooth = True
LOG["zero_area_faces"] = int(sum(1 for p in o.data.polygons if p.area < 1e-10))
np.save(SD + "v17_Cardigan_rest.npy", R1); np.save(SD + "v17_sel.npy", sel); np.save(SD + "v17_w.npy", w)
bpy.context.view_layer.update()
C.reset_pose(arm); bpy.context.view_layer.update()
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUTD + "v17_work.blend", copy=True)
if EXPORT:
    C.export_fbx(arm, [o], OUTD + "MariaElder_Cardigan_v17.fbx")
    LOG["fbx_scales"] = C.fbx_node_scales(OUTD + "MariaElder_Cardigan_v17.fbx")
json.dump(LOG, open(SD + "build_log.json", "w"), indent=1, default=str)
print("G17LOG", json.dumps({k: v for k, v in LOG.items() if k != "fbx_scales"}))
print("G17 DONE")
