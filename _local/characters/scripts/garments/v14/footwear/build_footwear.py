"""L14 footwear v14: closed felt slippers + light rib socks for MariaElder (v13 body + trousers).
Blender 4.5, background. Units metres, front -Y, her left +X, up +Z (armature 'root' identity).
Run:  blender -b --factory-startup -P build_footwear.py -- --build 1 --render all --export 1 [--tag tN]
"""
import bpy, bmesh, os, sys, math, json, time
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v8common as C

ROOT = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters"
SRC = os.path.join(ROOT, "garments", "v13", "v13_final.blend")
OUT = os.path.join(ROOT, "garments", "v14", "footwear")
POSES = os.path.join(ROOT, "garments", "v14", "ue_poses")
A = C.args()
TAG = A.get("tag", "")
SUF = ("_" + TAG) if TAG else ""
RD = os.path.join(OUT, "renders" + SUF)
BLEND = os.path.join(OUT, "footwear_v14%s.blend" % SUF)
NUMS = os.path.join(OUT, "numbers%s.json" % SUF)
os.makedirs(RD, exist_ok=True)

P = dict(hull_h=10.0, vox=0.35, clr=0.85, toe_extra=0.40, top_extra=0.15, hb=-0.45, sole_bot=-1.05, sole_out=0.25,
         c0=4.9, c1=0.05, c2=0.050, cs=5.0, thick=0.42, bind_rn=0.30, bind_rb=0.34, bind_n=72, bind_seg=8,
         upper_tris=1500, sock_off=0.30, sock_top=21.0, sock_h0=1.2, sock_smax=0.62, sock_tris=2300,
         sag=0.12, noise_amp=0.07, rib_scale=40.0, toe_r0=0.60, toe_r1=0.82, toe_lam=0.5, toe_it=14, spread_it=25, spread_k=0.93,
         clr_min=0.75, toe_room=0.35, light=0.4, tr_skin_min=0.55, tr_push=0, sole_lip=0.55, sole_wrap=0, sole_wrap_sm=4)
for k in list(P):
    if k in A:
        P[k] = float(A[k])
COLS = {"M_slipper": (94, 78, 74), "M_sole": (60, 48, 46), "M_sock": (222, 214, 198)}
NUM = {"params": P, "start": "03:50"}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def get_co(me):
    a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)


def set_co(me, co):
    me.vertices.foreach_set("co", np.ascontiguousarray(co, dtype=np.float64).ravel()); me.update()


def get_no(me):
    a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("normal", a); return a.reshape(-1, 3)


def edges_np(me):
    a = np.zeros(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get("vertices", a); return a.reshape(-1, 2)


def taubin(co, E, it=4, lam=0.5, mu=-0.53, fix=None, clampz=None):
    n = len(co)
    deg = np.zeros(n); np.add.at(deg, E[:, 0], 1); np.add.at(deg, E[:, 1], 1); deg = np.maximum(deg, 1)
    for _ in range(it):
        for f in (lam, mu):
            s = np.zeros_like(co); np.add.at(s, E[:, 0], co[E[:, 1]]); np.add.at(s, E[:, 1], co[E[:, 0]])
            d = s / deg[:, None] - co
            if fix is not None:
                d[fix] = 0
            co = co + f * d
            if clampz is not None:
                co[:, 2] = np.maximum(co[:, 2], clampz)
    return co


def mesh_from_eval(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    old = ob.data; ob.modifiers.clear(); ob.data = me
    bpy.data.meshes.remove(old)
    return me


def tris_of(ob):
    return C.tri_count(ob)


# ----------------------------------------------------------------------------- frames
def foot_frame(X, sg):
    m = (np.sign(X[:, 0]) == sg) & (X[:, 2] < X[:, 2].min() + 0.30)
    zmin = X[m, 2].min()
    hm = m & (X[:, 2] < zmin + P["hull_h"] / 100)
    xy = X[hm & (X[:, 2] < zmin + 0.06), :2]
    c = xy.mean(0)
    w, V = np.linalg.eigh(np.cov((xy - c).T))
    u = V[:, np.argmax(w)]
    if u[1] > 0:
        u = -u
    lat = np.array([-u[1], u[0]])
    if lat[0] * sg < 0:
        lat = -lat                       # lateral = away from the midline
    s = (X[hm, :2] - c) @ u
    return dict(zmin=zmin, c=c, u=u, lat=lat, s0=s.min(), L=(s.max() - s.min()) * 100, mask=hm, sg=sg)


def sh(fr, co):
    s = ((co[:, :2] - fr["c"]) @ fr["u"] - fr["s0"]) * 100
    h = (co[:, 2] - fr["zmin"]) * 100
    return s, h


def collar_g(s):
    s = np.maximum(s, 0)
    return P["c0"] + P["c1"] * s + P["c2"] * np.maximum(0, s - P["cs"]) ** 2


# ----------------------------------------------------------------------------- materials
def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes
    bs = N.get("Principled BSDF")
    col = C.srgb("#%02x%02x%02x" % COLS[name])
    bs.inputs["Base Color"].default_value = col
    m.diffuse_color = col
    tc = N.new("ShaderNodeTexCoord")
    bump = N.new("ShaderNodeBump")
    if name == "M_slipper":
        bs.inputs["Roughness"].default_value = 0.95
        bs.inputs["Specular IOR Level"].default_value = 0.15
        bs.inputs["Sheen Weight"].default_value = 0.25
        bs.inputs["Sheen Roughness"].default_value = 0.6
        bs.inputs["Sheen Tint"].default_value = (0.70, 0.62, 0.60, 1)
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 900.0; nz.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bump.inputs["Strength"].default_value = 0.12; bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        # slight felt mottling
        nz2 = N.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 60.0
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
        mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'; mix.inputs["Factor"].default_value = 0.10
        mix.inputs[6].default_value = col
        mix.inputs[7].default_value = C.srgb("#6a4e53")
        nt.links.new(nz2.outputs["Fac"], mix.inputs["Factor"])
        mul = N.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.35
        nt.links.new(nz2.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    elif name == "M_sole":
        bs.inputs["Roughness"].default_value = 0.75
        bs.inputs["Specular IOR Level"].default_value = 0.3
        nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 500.0
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0003
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
    else:
        bs.inputs["Roughness"].default_value = 0.9
        bs.inputs["Specular IOR Level"].default_value = 0.2
        bs.inputs["Sheen Weight"].default_value = 0.3
        wv = N.new("ShaderNodeTexWave"); wv.wave_type = 'BANDS'; wv.bands_direction = 'X'
        wv.inputs["Scale"].default_value = P["rib_scale"]; wv.inputs["Distortion"].default_value = 0.0
        nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
        bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.0006
        nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    return m


def give_slots(ob, idx):
    ob.data.materials.clear()
    for n in ("M_slipper", "M_sole", "M_sock"):
        ob.data.materials.append(bpy.data.materials[n])
    for p in ob.data.polygons:
        p.material_index = idx


# ----------------------------------------------------------------------------- upper
def build_upper(fr, side, Xb, bvh_skin):
    pts = Xb[fr["mask"]]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    res = bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False)
    bmesh.ops.delete(bm, geom=list(set(res["geom_interior"]) | set(res["geom_unused"])), context='VERTS')
    me = bpy.data.meshes.new("up_" + side); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("up_" + side, me); bpy.context.scene.collection.objects.link(ob)
    md = ob.modifiers.new("rm", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = P["vox"] / 100
    me = mesh_from_eval(ob)
    co = get_co(me); nrm = get_no(me); E = edges_np(me)
    s, h = sh(fr, co); L = fr["L"]
    clr = P["clr"] + P["toe_extra"] * ss(0.70, 0.98, s / L) + P["top_extra"] * ss(0.55, 0.85, s / L) * ss(1.5, 4.0, h)
    co = co + nrm * clr[:, None] / 100
    # soft irregularity (different per foot) + side sag near the collar
    seed = Vector((3.1, 7.7, 1.3)) if side == "l" else Vector((11.4, 2.2, 5.9))
    nz = np.array([noise.noise(Vector(p) * 18.0 + seed) for p in co])
    lat_amt = np.abs(nrm[:, :2] @ fr["lat"])
    sag = P["sag"] * ss(2.0, 5.0, h) * ss(0.05, 0.25, s / L) * (1 - ss(0.40, 0.60, s / L)) * lat_amt
    co = co + nrm * ((P["noise_amp"] * nz - sag)[:, None] / 100)
    zb = fr["zmin"] + P["hb"] / 100
    co[:, 2] = np.maximum(co[:, 2], zb)
    co = taubin(co, E, it=8, clampz=zb)
    # round the toe box: shrinking Laplacian only in the forefoot, then push back out to the toe room
    wt = ss(P["toe_r0"], P["toe_r1"], s / L) * P["toe_lam"]
    deg = np.zeros(len(co)); np.add.at(deg, E[:, 0], 1); np.add.at(deg, E[:, 1], 1); deg = np.maximum(deg, 1)
    for _ in range(int(P["toe_it"])):
        sm = np.zeros_like(co); np.add.at(sm, E[:, 0], co[E[:, 1]]); np.add.at(sm, E[:, 1], co[E[:, 0]])
        co = co + wt[:, None] * (sm / deg[:, None] - co)
        co[:, 2] = np.maximum(co[:, 2], zb)
    set_co(me, co)
    # min clearance back to the skin (smoothing pulls in): more room at the toes
    for rep in range(3):
        co = get_co(me); nrm = get_no(me); s, h = sh(fr, co)
        need = (P["clr_min"] + P["toe_room"] * ss(0.72, 0.95, s / L)) / 100
        disp = np.zeros(len(co))
        for i, p in enumerate(co):
            loc, n, fi, d = bvh_skin.find_nearest(Vector(p), 0.03)
            if loc is not None and d < need[i] and p[2] > zb + 0.002:
                disp[i] = need[i] - d
        # spread the push as a smooth envelope so single toes do not print through
        for _ in range(int(P["spread_it"])):
            sm = np.zeros(len(co)); np.add.at(sm, E[:, 0], disp[E[:, 1]]); np.add.at(sm, E[:, 1], disp[E[:, 0]])
            disp = np.maximum(disp, P["spread_k"] * sm / deg)
        co = co + nrm * disp[:, None]
        co[:, 2] = np.maximum(co[:, 2], zb)
        co = taubin(co, E, it=3, clampz=zb)
        set_co(me, co)
    # trouser hem vs vamp: the v13 trouser tube is fixed. Every wall vertex that is above the hem
    # (at its own angle round the leg) is pulled radially to 0.2 cm inside the tube.
    tr = bpy.data.objects.get("Trousers")
    if tr is not None and P.get("tr_push", 1):
        Tc = get_co(tr.data); Ts = Tc[np.sign(Tc[:, 0]) == fr["sg"]]
        hem = Ts[Ts[:, 2] < Ts[:, 2].min() + 0.03]
        c = hem[:, :2].mean(0)
        nb = 36
        ang_t = np.arctan2(Ts[:, 1] - c[1], Ts[:, 0] - c[0])
        bt = ((ang_t + np.pi) / (2 * np.pi) * nb).astype(int) % nb
        hem_z = np.full(nb, 9.0)
        for k in range(nb):
            m = bt == k
            if m.any():
                hem_z[k] = Ts[m, 2].min()
        bvh_tr = BVHTree.FromPolygons([Vector(v) for v in Tc], [tuple(p.vertices) for p in tr.data.polygons])
        co = get_co(me)
        ang = np.arctan2(co[:, 1] - c[1], co[:, 0] - c[0])
        bk = ((ang + np.pi) / (2 * np.pi) * nb).astype(int) % nb
        disp = np.zeros((len(co), 2))
        for i, p in enumerate(co):
            if p[2] < hem_z[bk[i]] - 0.002:
                continue
            loc, nt, fi, dd = bvh_tr.find_nearest(Vector(p), 0.02)
            if loc is None:
                continue
            R = np.hypot(loc.x - c[0], loc.y - c[1]); rv = p[:2] - c; r = np.linalg.norm(rv)
            if r > R - 0.002 and r > 1e-6:
                disp[i] = rv / r * (R - 0.002 - r)
        mag = np.linalg.norm(disp, axis=1)
        for _ in range(6):
            sm = np.zeros(len(co)); np.add.at(sm, E[:, 0], mag[E[:, 1]]); np.add.at(sm, E[:, 1], mag[E[:, 0]])
            new_mag = np.maximum(mag, 0.75 * sm / deg)
            rv = co[:, :2] - c; rn = np.linalg.norm(rv, axis=1)[:, None] + 1e-9
            disp = -rv / rn * new_mag[:, None]; mag = new_mag
        co[:, :2] += disp
        hit = mag > 0
        for i in np.nonzero(hit)[0]:
            loc, n, fi, d = bvh_skin.find_nearest(Vector(co[i]), 0.03)
            if loc is not None and d < P["tr_skin_min"] / 100:
                co[i] = co[i] + (Vector(co[i]) - loc).normalized() * (P["tr_skin_min"] / 100 - d)
        NUM.setdefault("trouser_push", {})[side] = {"verts": int(hit.sum()), "max_cm": round(float(mag.max() * 100), 3),
                                                    "hem_z_cm_min_max": [round((hem_z.min() - fr["zmin"]) * 100, 2), round((hem_z[hem_z < 9].max() - fr["zmin"]) * 100, 2)]}
        set_co(me, co)
    # decimate
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    md = ob.modifiers.new("dc", 'DECIMATE'); md.ratio = min(1.0, P["upper_tris"] * 1.25 / t)
    me = mesh_from_eval(ob)
    # collar cut on the sheared mesh: z' = z - g(s)
    co = get_co(me); s, h = sh(fr, co)
    zg = fr["zmin"] + collar_g(s) / 100
    co2 = co.copy(); co2[:, 2] -= zg; set_co(me, co2)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1),
                           clear_outer=True, dist=1e-6)
    # small slivers next to the cut
    bmesh.ops.dissolve_degenerate(bm, dist=0.0004, edges=bm.edges[:])
    bm.to_mesh(me); bm.free(); me.update()
    co = get_co(me); s, h = sh(fr, co); co[:, 2] += fr["zmin"] + collar_g(s) / 100; set_co(me, co)
    # boundary loop (before solidify)
    loop = boundary_loop(me)
    NUM.setdefault("throat_s_cm", {})[side] = float(sh(fr, get_co(me)[loop])[0].max())
    NUM.setdefault("foot_L_cm", {})[side] = float(L)
    # solidify inward
    md = ob.modifiers.new("so", 'SOLIDIFY'); md.thickness = P["thick"] / 100; md.offset = -1.0
    md.use_even_offset = True; md.use_rim = True; md.use_quality_normals = True
    bco = get_co(me)[loop]; bno = get_no(me)[loop]
    c0 = get_co(me); n0 = get_no(me); nv = len(c0)
    me = mesh_from_eval(ob)
    # guard against solidify spikes: inner copy must sit thick along -normal, and nothing below the sole top
    c1 = get_co(me)
    if len(c1) >= 2 * nv:
        off = np.linalg.norm(c1[nv:2 * nv] - c0, axis=1)
        bad = off > 1.6 * P["thick"] / 100
        c1[nv:2 * nv][bad] = c0[bad] - n0[bad] * P["thick"] / 100
        NUM.setdefault("solidify_spikes_fixed", {})[side] = int(bad.sum())
    c1[:, 2] = np.maximum(c1[:, 2], zb)
    set_co(me, c1)
    bind = build_binding(bco, bno, side)
    return ob, bind


def boundary_loop(me):
    bm = bmesh.new(); bm.from_mesh(me)
    bd = [e for e in bm.edges if e.is_boundary]
    adj = {}
    for e in bd:
        a, b = e.verts[0].index, e.verts[1].index
        adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    seen, loops = set(), []
    for st in adj:
        if st in seen:
            continue
        lp = [st]; seen.add(st); prev, cur = None, st
        while True:
            nx = [v for v in adj[cur] if v != prev and v not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]; lp.append(cur); seen.add(cur)
        loops.append(lp)
    bm.free()
    return max(loops, key=len)


def build_binding(bco, bno, side):
    n = len(bco)
    # smooth the loop a little and resample evenly
    pts = bco.copy()
    for _ in range(3):
        pts = 0.5 * pts + 0.25 * (np.roll(pts, 1, 0) + np.roll(pts, -1, 0))
    seg = np.linalg.norm(np.roll(pts, -1, 0) - pts, axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    N = int(P["bind_n"]); tt = np.linspace(0, cum[-1], N, endpoint=False)
    ext = np.vstack([pts, pts[:1]]); extn = np.vstack([bno, bno[:1]])
    R = np.array([np.interp(tt, cum, ext[:, k]) for k in range(3)]).T
    Nn = np.array([np.interp(tt, cum, extn[:, k]) for k in range(3)]).T
    Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    T = np.roll(R, -1, 0) - np.roll(R, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    B = np.cross(T, Nn); B /= np.linalg.norm(B, axis=1)[:, None]
    Nn = np.cross(B, T)
    ctr = R - Nn * (P["thick"] / 200)
    S = int(P["bind_seg"]); verts, faces = [], []
    for i in range(N):
        for j in range(S):
            a = 2 * math.pi * j / S
            verts.append(ctr[i] + Nn[i] * math.cos(a) * P["bind_rn"] / 100 + B[i] * math.sin(a) * P["bind_rb"] / 100)
    for i in range(N):
        for j in range(S):
            i2, j2 = (i + 1) % N, (j + 1) % S
            faces.append((i * S + j, i2 * S + j, i2 * S + j2, i * S + j2))
    ob = C.new_obj("bind_" + side, verts, faces)
    # outward normals check: first vert of ring 0 should point along +Nn
    me = ob.data; me.update()
    if np.dot(get_no(me)[0], Nn[0]) < 0:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    return ob


# ----------------------------------------------------------------------------- sole
def hull2d(p):
    p = sorted(map(tuple, p))
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for q in p:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], q) <= 0: lo.pop()
        lo.append(q)
    for q in reversed(p):
        while len(up) >= 2 and cross(up[-2], up[-1], q) <= 0: up.pop()
        up.append(q)
    return np.array(lo[:-1] + up[:-1])


def build_sole(fr, side, up_ob):
    co = get_co(up_ob.data); s, h = sh(fr, co)
    pts = co[(h < 2.5), :2]
    H = hull2d(pts)
    # resample 72 even points, offset outward
    seg = np.linalg.norm(np.roll(H, -1, 0) - H, axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    ext = np.vstack([H, H[:1]]); M = 72
    tt = np.linspace(0, cum[-1], M, endpoint=False)
    O = np.array([np.interp(tt, cum, ext[:, k]) for k in range(2)]).T
    for _ in range(2):
        O = 0.5 * O + 0.25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
    if P.get("sole_wrap", 0):
        # pull each hull point onto the nearest real upper point, so the sole follows the arch concavity
        d2 = ((O[:, None, :] - pts[None, :, :]) ** 2).sum(-1)
        O = pts[d2.argmin(1)].astype(float)
        for _ in range(int(P.get("sole_wrap_sm", 4))):
            O = 0.5 * O + 0.25 * (np.roll(O, 1, 0) + np.roll(O, -1, 0))
    T = np.roll(O, -1, 0) - np.roll(O, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    Nm = np.stack([T[:, 1], -T[:, 0]], 1)
    cen = O.mean(0)
    if np.mean(np.sum((O - cen) * Nm, 1)) < 0:
        Nm = -Nm
    O = O + Nm * P["sole_out"] / 100
    zt = fr["zmin"] + (P["hb"] + 0.15) / 100; zb = fr["zmin"] + P["sole_bot"] / 100
    lip = P.get("sole_lip", 0.0) / 100   # raised outer rim (cup-sole edge) hides the upper's rounded undercut
    prof = [(-0.45, zt), (-0.30, zt + lip), (-0.06, zt + lip), (0.0, zt + lip - 0.0010), (0.0, zb + 0.0024),
            (-0.08, zb + 0.0007), (-0.22, zb)]
    verts = []
    for d, z in prof:
        for i in range(M):
            q = O[i] + Nm[i] * d / 100
            verts.append((q[0], q[1], z))
    faces = []
    R = len(prof)
    for r in range(R - 1):
        for i in range(M):
            i2 = (i + 1) % M
            faces.append((r * M + i, r * M + i2, (r + 1) * M + i2, (r + 1) * M + i))
    ct = len(verts); verts.append((cen[0], cen[1], zt)); cb = len(verts); verts.append((cen[0], cen[1], zb))
    for i in range(M):
        i2 = (i + 1) % M
        faces.append((ct, i2, i)); faces.append((cb, (R - 1) * M + i, (R - 1) * M + i2))
    ob = C.new_obj("sole_" + side, verts, faces)
    me = ob.data
    # outward check (side ring normal vs Nm)
    no = get_no(me)
    if np.dot(no[3 * M][:2], Nm[0]) < 0:
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    NUM.setdefault("sole_bottom_z_blender_cm", {})[side] = round(zb * 100, 3)
    return ob


# ----------------------------------------------------------------------------- sock
def build_sock(fr, side, body, Xb, Nb, bvh_skin):
    me = body.data.copy(); me.name = "sock_" + side
    ob = bpy.data.objects.new("sock_" + side, me); bpy.context.scene.collection.objects.link(ob)
    for g in body.vertex_groups:
        ob.vertex_groups.new(name=g.name)
    if me.shape_keys:
        ob.shape_key_clear()
    while len(me.uv_layers) > 1:
        me.uv_layers.remove(me.uv_layers[-1])
    for ca in list(me.color_attributes):
        me.color_attributes.remove(ca)
    co = Xb + Nb * P["sock_off"] / 100
    s, h = sh(fr, Xb)
    keep = (np.sign(Xb[:, 0]) == fr["sg"]) & (h >= P["sock_h0"]) & (h <= P["sock_top"]) & (s <= P["sock_smax"] * fr["L"])
    # soft top: the last 1.2 cm leans in a little (hidden under the trousers)
    co = co - Nb * (0.10 / 100) * ss(P["sock_top"] - 1.2, P["sock_top"], h)[:, None]
    set_co(me, co)
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(~keep)[0]], context='VERTS')
    # drop tiny islands (toe bits)
    bm.to_mesh(me); bm.free(); me.update()
    for m in list(me.materials):
        pass
    me.materials.clear()
    t = sum(len(p.vertices) - 2 for p in me.polygons)
    if t > P["sock_tris"]:
        md = ob.modifiers.new("dc", 'DECIMATE'); md.ratio = P["sock_tris"] / t
        me = mesh_from_eval(ob)
    # keep >= 0.27 cm off the skin
    co = get_co(me); nrm = get_no(me); pushed = 0
    for i, p in enumerate(co):
        loc, n, fi, d = bvh_skin.find_nearest(Vector(p), 0.02)
        if loc is not None and d < 0.0028:
            co[i] = np.array(loc) + np.array(n) * 0.003; pushed += 1
    set_co(me, co)
    NUM.setdefault("sock_pushed", {})[side] = pushed
    # groups: toes -> ball, drop empty
    ball = ob.vertex_groups.get("ball_" + side)
    W = {}
    for v in me.vertices:
        for g in v.groups:
            nm = ob.vertex_groups[g.group].name
            if g.weight <= 0:
                continue
            if "toe" in nm:
                nm = "ball_" + side
            W.setdefault(v.index, {}); W[v.index][nm] = W[v.index].get(nm, 0) + g.weight
    for g in list(ob.vertex_groups):
        ob.vertex_groups.remove(g)
    names = sorted({n for d in W.values() for n in d})
    for nm in names:
        ob.vertex_groups.new(name=nm)
    for vi, d in W.items():
        tot = sum(d.values())
        for nm, w in d.items():
            ob.vertex_groups[nm].add([vi], w / tot, 'REPLACE')
    NUM.setdefault("sock_groups", {})[side] = names
    # cylindrical UV: U = angle * 4.2 cm around a vertical axis through the ankle, V = height
    return ob


def sock_uv(ob, fr, axis_xy):
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    uv = me.uv_layers[0]; uv.name = "UVMap"
    co = get_co(me)
    ang = np.arctan2(co[:, 1] - axis_xy[1], co[:, 0] - axis_xy[0])     # seam at -X/+X? rotate so seam is at the back (+Y)
    ang = np.arctan2(-(co[:, 0] - axis_xy[0]), (co[:, 1] - axis_xy[1]))  # 0 at back (+Y), +-pi at the front
    ang = np.where(ang < 0, ang + 2 * math.pi, ang)                       # 0..2pi, seam at the back
    hh = (co[:, 2] - fr["zmin"]) * 100
    U = ang * 4.2 / 32.0; V = hh / 32.0
    for p in me.polygons:
        idx = [me.loops[li].vertex_index for li in p.loop_indices]
        us = U[idx].copy()
        if us.max() - us.min() > math.pi * 4.2 / 32.0:
            us = np.where(us < math.pi * 4.2 / 32.0, us + 2 * math.pi * 4.2 / 32.0, us)
        for k, li in enumerate(p.loop_indices):
            uv.data[li].uv = (us[k], V[idx[k]])


def smart_uv(objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
        o.data.uv_layers[0].name = "UVMap"
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')


def uv_scale(ob, mi):
    me = ob.data; uv = me.uv_layers["UVMap"]
    a3 = a2 = 0.0
    for p in me.polygons:
        if p.material_index != mi:
            continue
        a3 += p.area
        L = list(p.loop_indices)
        for k in range(1, len(L) - 1):
            u0, u1, u2 = (uv.data[L[0]].uv, uv.data[L[k]].uv, uv.data[L[k + 1]].uv)
            a2 += abs((u1[0] - u0[0]) * (u2[1] - u0[1]) - (u2[0] - u0[0]) * (u1[1] - u0[1])) / 2
    return round(math.sqrt(a3 / a2) * 100, 2) if a2 > 0 else None


def weight_rigid(ob, fr, side, arm):
    co = get_co(ob.data); s, h = sh(fr, co)
    bh = np.array(arm.data.bones["ball_" + side].head_local)[None]
    sb = sh(fr, bh)[0][0]
    wb = ss(sb - 1.5, sb + 1.5, s)
    gf = ob.vertex_groups.new(name="foot_" + side); gb = ob.vertex_groups.new(name="ball_" + side)
    for i in range(len(co)):
        if 1 - wb[i] > 1e-4:
            gf.add([i], float(1 - wb[i]), 'REPLACE')
        if wb[i] > 1e-4:
            gb.add([i], float(wb[i]), 'REPLACE')
    return sb


# ----------------------------------------------------------------------------- build
def build():
    bpy.ops.wm.open_mainfile(filepath=SRC)
    arm = bpy.data.objects["root"]; C.reset_pose(arm)
    body = bpy.data.objects["Body"]
    Xb = get_co(body.data); Nb = get_no(body.data)
    me = body.data; me.calc_loop_triangles()
    tri = np.zeros(len(me.loop_triangles) * 3, dtype=np.int64); me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    low = np.nonzero((Xb[:, 2] < Xb[:, 2].min() + 0.35))[0]
    tm = np.all(np.isin(tri, low), axis=1)
    bvh_skin = BVHTree.FromPolygons([Vector(c) for c in Xb], [tuple(t) for t in tri[tm]])
    for n in COLS:
        mat(n)
    parts = []
    for side, sg in (("l", 1), ("r", -1)):
        fr = foot_frame(Xb, sg)
        up, bind = build_upper(fr, side, Xb, bvh_skin)
        sole = build_sole(fr, side, up)
        sock = build_sock(fr, side, body, Xb, Nb, bvh_skin)
        fh = np.array(arm.data.bones["foot_" + side].head_local)
        sock_uv(sock, fr, fh[:2])
        for o in (up, bind, sole):
            NUM.setdefault("ball_s_cm", {})[side] = weight_rigid(o, fr, side, arm)
        give_slots(up, 0); give_slots(bind, 0); give_slots(sole, 1); give_slots(sock, 2)
        parts.append((side, fr, up, bind, sole, sock))
        NUM.setdefault("tris", {}).update({"upper_" + side: tris_of(up), "binding_" + side: tris_of(bind),
                                           "sole_" + side: tris_of(sole), "sock_" + side: tris_of(sock)})
    smart_uv([p[2] for p in parts] + [p[3] for p in parts])
    smart_uv([p[4] for p in parts])
    # join
    objs = [o for p in parts for o in p[2:]]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
        for p in o.data.polygons:
            p.use_smooth = True
    act = parts[0][2]; bpy.context.view_layer.objects.active = act
    bpy.ops.object.join()
    fw = act; fw.name = "Footwear"; fw.data.name = "Footwear"
    # sole: sharp bevel rims via smooth-by-angle
    C.select_only(fw)
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))
    fw.parent = arm; fw.matrix_parent_inverse = Matrix.Identity(4)
    md = fw.modifiers.new("Armature", 'ARMATURE'); md.object = arm
    # drop groups for bones that do not exist (safety)
    for g in list(fw.vertex_groups):
        if g.name not in arm.data.bones:
            fw.vertex_groups.remove(g)
    NUM["tris"]["total"] = tris_of(fw)
    NUM["slots"] = [m.name for m in fw.data.materials]
    NUM["uv_layers"] = [u.name for u in fw.data.uv_layers]
    NUM["vgroups"] = sorted(g.name for g in fw.vertex_groups)
    NUM["uv_cm_per_unit"] = {n: uv_scale(fw, i) for i, n in enumerate(("M_slipper", "M_sole", "M_sock"))}
    NUM["frames"] = {p[0]: {"zmin_cm": round(p[1]["zmin"] * 100, 3), "L_cm": round(p[1]["L"], 2)} for p in parts}
    measure_rest(fw, body, bvh_skin, parts)
    for o in bpy.data.objects:
        if o.name in ("FaceRef", "FitBody"):
            o.hide_render = True
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    C.log("saved", BLEND)


def measure_rest(fw, body, bvh_skin, parts):
    co = get_co(fw.data)
    mi = np.zeros(len(fw.data.polygons), dtype=np.int64); fw.data.polygons.foreach_get("material_index", mi)
    vmat = np.zeros(len(co), dtype=np.int64)
    for p in fw.data.polygons:
        for v in p.vertices:
            vmat[v] = p.material_index
    d = np.full(len(co), np.nan)
    for i, p in enumerate(co):
        loc, n, fi, dd = bvh_skin.find_nearest(Vector(p), 0.05)
        if loc is not None:
            sgn = 1 if (Vector(p) - loc).dot(n) >= 0 else -1
            d[i] = sgn * dd * 100
    sk = d[vmat == 2]; up = d[vmat == 0]
    NUM["sock_skin_cm"] = {"min": round(float(np.nanmin(sk)), 3), "p5": round(float(np.nanpercentile(sk, 5)), 3),
                           "max": round(float(np.nanmax(sk)), 3)}
    NUM["upper_skin_cm"] = {"min": round(float(np.nanmin(up)), 3), "p5": round(float(np.nanpercentile(up, 5)), 3)}
    NUM["lowest_point_rest_blender_cm"] = [round(float(c), 3) for c in co[np.argmin(co[:, 2])] * 100]
    # trousers vs footwear: trouser verts inside the slipper outer (below the collar) and trouser verts nearer the
    # skin than the sock
    tr = bpy.data.objects["Trousers"]; T = get_co(tr.data)
    fme = fw.data; fme.calc_loop_triangles()
    ft = np.zeros(len(fme.loop_triangles) * 3, dtype=np.int64); fme.loop_triangles.foreach_get("vertices", ft)
    ft = ft.reshape(-1, 3)
    fmat = np.zeros(len(fme.loop_triangles), dtype=np.int64); fme.loop_triangles.foreach_get("material_index", fmat)
    res = {}
    for side, fr, *_ in parts:
        sel = (np.sign(T[:, 0]) == fr["sg"]) & (T[:, 2] < fr["zmin"] + 0.26)
        idx = np.nonzero(sel)[0]
        ts, th = sh(fr, T[idx])
        bad_skin = []
        for k, i in enumerate(idx):
            loc, n, fi, dd = bvh_skin.find_nearest(Vector(T[i]), 0.05)
            if loc is not None:
                sgn = 1 if (Vector(T[i]) - loc).dot(n) >= 0 else -1
                if sgn * dd * 100 < P["sock_off"] + 0.05 and th[k] < P["sock_top"] + 0.5:
                    bad_skin.append(round(float(th[k]), 1))
        # inside the slipper: ray down from the trouser vert hits the slipper upper top (inside the hull) and the
        # vert is below the collar line
        g = collar_g(ts)
        below = idx[(th < g + 0.35)]
        res[side] = {"trouser_verts_low": int(len(idx)), "trouser_min_h_cm": round(float(th.min()), 2),
                     "trouser_closer_than_sock_n": len(bad_skin),
                     "trouser_closer_than_sock_h": sorted(bad_skin)[:12],
                     "trouser_below_collar_n": int(len(below)),
                     "trouser_below_collar_h": sorted(round(float(x), 2) for x in th[th < g + 0.35])[:12]}
    # trouser verts inside the slipper wall: nearest slipper face (M_slipper) within 1.5 cm faces away
    sl = ft[fmat == 0]
    bvh_up = BVHTree.FromPolygons([Vector(c) for c in co], [tuple(t) for t in sl])
    for side, fr, *_ in parts:
        sel = (np.sign(T[:, 0]) == fr["sg"]) & (T[:, 2] < fr["zmin"] + 0.14)
        bad = []
        for i in np.nonzero(sel)[0]:
            loc, n, fi, dd = bvh_up.find_nearest(Vector(T[i]), 0.015)
            if loc is not None and (Vector(T[i]) - loc).dot(n) < 0:
                ss_, hh_ = sh(fr, T[i:i + 1]); bad.append((round(float(ss_[0]), 1), round(float(hh_[0]), 1), round(dd * 100, 2)))
        res[side]["trouser_inside_slipper_n"] = len(bad)
        res[side]["trouser_inside_slipper_s_h_d"] = sorted(bad)[:40]
    NUM["trousers_vs_footwear"] = res


# ----------------------------------------------------------------------------- pose
FM = Matrix.Diagonal((1, -1, 1))


def ue_mats(bones):
    M = {}
    for b in bones:
        x, y, z = b["loc"]; qx, qy, qz, qw = b["quat"]
        R = FM @ Quaternion((qw, qx, qy, qz)).to_matrix() @ FM
        m = R.to_4x4(); m.translation = Vector((x, -y, z)) * 0.01
        M[b["name"]] = m
    return M


def apply_ue_pose(arm, frame):
    ref = ue_mats(json.load(open(os.path.join(POSES, "pose_ref.json")))["bones"])
    pj = json.load(open(os.path.join(POSES, "pose_f%04d.json" % frame)))
    comp = pj["components"][2]
    pose = ue_mats(comp["bones"])
    T = {}

    def walk(b):
        n = b.name
        if n in pose and n in ref:
            T[n] = pose[n] @ ref[n].inverted() @ b.matrix_local
        elif b.parent:
            T[n] = T[b.parent.name] @ b.parent.matrix_local.inverted() @ b.matrix_local
        else:
            T[n] = b.matrix_local.copy()
        for c in b.children:
            walk(c)
    for b in arm.data.bones:
        if b.parent is None:
            walk(b)
    for b in arm.data.bones:
        pb = arm.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'
        if b.parent:
            pb.matrix_basis = (b.parent.matrix_local.inverted() @ b.matrix_local).inverted() @ (T[b.parent.name].inverted() @ T[b.name])
        else:
            pb.matrix_basis = b.matrix_local.inverted() @ T[b.name]
    bpy.context.view_layer.update()
    fl = next(bb for bb in comp["bones"] if bb["name"] == "foot_l")
    got = arm.pose.bones["foot_l"].head
    want = Vector((fl["loc"][0], -fl["loc"][1], fl["loc"][2])) * 0.01
    pel = next(bb for bb in comp["bones"] if bb["name"] == "pelvis")
    return round((got - want).length * 100, 4), Vector((pel["loc"][0], -pel["loc"][1], pel["loc"][2])) * 0.01


# ----------------------------------------------------------------------------- render
def floor_obj():
    fl = bpy.data.objects.get("Floor")
    if not fl:
        bpy.ops.mesh.primitive_plane_add(size=8.0)
        fl = bpy.context.active_object; fl.name = "Floor"
        m = C.flat_mat("M_floor", "#8a8784", 0.85, 0.2); fl.data.materials.append(m)
    return fl


def setup_scene():
    sc = C.setup_render("EEVEE", 1080, 16 / 9)
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    try:
        sc.eevee.taa_render_samples = 48
        sc.eevee.shadow_ray_count = 3; sc.eevee.shadow_step_count = 12
        sc.eevee.use_shadows = True
        sc.eevee.fast_gi_method = 'GLOBAL_ILLUMINATION'
    except Exception:
        pass
    for nm in ("Key", "Fill", "Back", "Top", "FillL"):
        L = bpy.data.objects[nm].data; L.energy *= 0.30 * P["light"]
    if not bpy.data.objects.get("KeyC"):
        ld = bpy.data.lights.new("KeyC", 'AREA'); ld.energy = 260 * P["light"]; ld.size = 0.8
        lo = bpy.data.objects.new("KeyC", ld); sc.collection.objects.link(lo); lo.location = (-0.9, -1.4, 2.4)
        lo.rotation_euler = (Vector((0, -0.05, 0)) - lo.location).to_track_quat('-Z', 'Y').to_euler()
    cam = sc.camera; cam.data.type = 'PERSP'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_start = 0.02
    cam.data.clip_end = 40
    return sc


def shot(path, az, el, target, dist, hfov):
    sc = bpy.context.scene; cam = sc.camera
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = Vector(target) + d * dist
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.angle = math.radians(hfov)
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def marker_mode(on, store={}):
    sc = bpy.context.scene
    if on:
        store["eng"] = sc.render.engine
        sc.render.engine = 'BLENDER_WORKBENCH'
        sh_ = sc.display.shading; sh_.light = 'FLAT'; sh_.color_type = 'OBJECT'
        sc.display.render_aa = 'OFF'
        for o in bpy.data.objects:
            if o.type == 'MESH':
                o.color = (0, 1, 0, 1) if o.name == "Body" else ((0.25, 0.25, 0.25, 1) if o.name == "Floor" else (0.05, 0.02, 0.08, 1))
        store["wc"] = tuple(sc.world.color); sc.world.color = (0, 0, 0)
    else:
        sc.render.engine = store["eng"]; sc.world.color = store["wc"]


def green_px(path):
    img = bpy.data.images.load(path)
    a = np.zeros(img.size[0] * img.size[1] * 4, dtype=np.float32); img.pixels.foreach_get(a)
    a = a.reshape(-1, 4); bpy.data.images.remove(img)
    return int(np.sum((a[:, 1] > 0.6) & (a[:, 0] < 0.35) & (a[:, 2] < 0.35)))


def foot_views(floor_z, cx, cy):
    """name -> (az, el, target, dist, hfov)"""
    t = (cx, cy - 0.05, floor_z + 0.10)
    return {
        "front": (0, 8, t, 1.6, 26), "q34_left": (40, 10, t, 1.6, 26), "q34_right": (-40, 10, t, 1.6, 26),
        "side_left": (90, 6, t, 1.6, 30), "side_right": (-90, 6, t, 1.6, 30), "back": (180, 10, t, 1.6, 26),
        "top": (0, 82, (cx, cy - 0.05, floor_z), 1.3, 32),
        "floor_side": (90, 0.0, (cx, cy - 0.05, floor_z + 0.018), 1.4, 30),
    }


def render_set(prefix, floor_z, views, marker=True, pose_tag="rest"):
    out = {}
    for nm, (az, el, t, dist, hfov) in views.items():
        p = os.path.join(RD, "%s_%s.png" % (prefix, nm))
        shot(p, az, el, t, dist, hfov)
        if marker:
            marker_mode(True)
            pm = os.path.join(RD, "marker", "%s_%s.png" % (prefix, nm))
            shot(pm, az, el, t, dist, hfov)
            marker_mode(False)
            out[nm] = green_px(pm)
    return out


def lowest(fw):
    co, _ = C.world_mesh(fw)
    i = np.argmin(co[:, 2]); return co[i]


def render_all(which):
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects["root"]; fw = bpy.data.objects["Footwear"]
    os.makedirs(os.path.join(RD, "marker"), exist_ok=True)
    num = json.load(open(NUMS)) if os.path.exists(NUMS) else {}
    sc = setup_scene(); fl = floor_obj()
    G = num.setdefault("green_px", {})
    if "rest" in which:
        C.reset_pose(arm)
        lo = lowest(fw); fl.location = (0, 0, lo[2])
        num["lowest_point_rest_blender_cm"] = [round(c * 100, 3) for c in lo]
        num["lowest_point_rest_ue_component_cm"] = [round(lo[0] * 100, 3), round(-lo[1] * 100, 3), round(lo[2] * 100, 3)]
        V = foot_views(lo[2], 0.0, -0.04)
        fwc = {}
        for side, sg in (("l", 1), ("r", -1)):
            fwc["close_" + side] = (sg * 45, 14, (sg * 0.135, -0.07, lo[2] + 0.05), 0.75, 26)
        V.update(fwc)
        G["rest"] = render_set("rest", lo[2], V)
    for fno in (0, 240):
        if ("f%d" % fno) not in which:
            continue
        C.reset_pose(arm)
        err, pel = apply_ue_pose(arm, fno)
        num.setdefault("pose_check_foot_l_err_cm", {})[str(fno)] = err
        lo = lowest(fw); fl.location = (0, 0, lo[2])
        num.setdefault("lowest_point_pose", {})[str(fno)] = {
            "blender_cm": [round(c * 100, 3) for c in lo],
            "ue_component_cm": [round(lo[0] * 100, 3), round(-lo[1] * 100, 3), round(lo[2] * 100, 3)],
            "ue_world_z_cm": round(lo[2] * 100 + 6.0, 3)}
        # feet centre in this pose
        fl_ = arm.pose.bones["foot_l"].head; fr_ = arm.pose.bones["foot_r"].head
        cx, cy = (fl_.x + fr_.x) / 2, (fl_.y + fr_.y) / 2 - 0.02
        V = foot_views(lo[2], cx, cy)
        V = {k: V[k] for k in ("front", "q34_left", "q34_right", "floor_side")}
        G["f%d" % fno] = render_set("f%04d" % fno, lo[2], V)
        if fno == 0 and "full" in which:
            fh = bpy.data.objects.get("FaceHead")
            # parent the unskinned head to the head bone in rest, then pose again
            C.reset_pose(arm)
            if fh and fh.parent is None:
                mw = fh.matrix_world.copy(); fh.parent = arm; fh.parent_type = 'BONE'; fh.parent_bone = "head"
                bpy.context.view_layer.update(); fh.matrix_world = mw
            apply_ue_pose(arm, fno)
            aim = Vector((pel.x, pel.y, 0.75))
            a = math.radians(25.0)
            cam_loc = aim + Vector((math.sin(a), -math.cos(a), 0)) * 5.97 + Vector((0, 0, 0.19))
            d = (cam_loc - aim); dist = d.length; el = math.degrees(math.asin(d.z / dist))
            shot(os.path.join(RD, "full_f0000_az+25_hfov30.png"), 25.0, el, aim, dist, 30)
    json.dump(num, open(NUMS, "w"), indent=1)


def contact_sheet():
    from PIL import Image, ImageDraw
    fs = sorted(f for f in os.listdir(RD) if f.endswith(".png"))
    W, H, cols = 480, 270, 5
    rows = (len(fs) + cols - 1) // cols
    sheet = Image.new("RGB", (W * cols, (H + 18) * rows), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    for k, f in enumerate(fs):
        im = Image.open(os.path.join(RD, f)).convert("RGB").resize((W, H))
        x, y = (k % cols) * W, (k // cols) * (H + 18)
        sheet.paste(im, (x, y + 18)); d.text((x + 4, y + 3), f[:-4], fill=(230, 230, 230))
    sheet.save(os.path.join(OUT, "contact_sheet%s.png" % SUF))


def export():
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    arm = bpy.data.objects["root"]; fw = bpy.data.objects["Footwear"]
    C.reset_pose(arm)
    path = os.path.join(OUT, "export", "MariaElder_Footwear_v14.fbx")
    C.export_fbx(arm, [fw], path)
    num = json.load(open(NUMS)); num["fbx_scales"] = C.fbx_node_scales(path)
    json.dump(num, open(NUMS, "w"), indent=1, default=str)


if __name__ == "__main__":
    if A.get("build"):
        build()
        json.dump(NUM, open(NUMS, "w"), indent=1)
        C.log(json.dumps({k: NUM[k] for k in NUM if k not in ("params",)}, default=str))
    if A.get("render"):
        w = A["render"]; w = ["rest", "f0", "f240", "full"] if w == "all" else w.split(",")
        render_all(w)
    if A.get("export"):
        export()
    C.log("end")
