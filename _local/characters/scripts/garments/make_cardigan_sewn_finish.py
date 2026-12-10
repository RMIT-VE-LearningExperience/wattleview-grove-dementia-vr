"""Round 3 cardigan, stage 2: take the sewn + simulated body of the cardigan (_work/Cardigan_sim.blend) and add
rib hem, neck/front band, button band over the closed front, rib cuffs, buttons, seam grooves, UVs, knit material.
Run: blender -b -P make_cardigan_sewn_finish.py -- [--body PATH] [--bake] [--name Maria_CardiganSewn]"""
import bpy, bmesh, math, os, sys, time, json
from collections import deque
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G
import sewn as S

A = G.args()
T0 = time.time()
NAME = A.get("name", "Maria_CardiganSewn")
WORK = os.path.join(G.OUT_DIR, "_work")
G.reset_scene()
body, L = G.load_body(A.get("body"))
CY = L["cy"]
LU, LF = L["len_up_l"], L["len_fo_l"]
SLEEVE_END = LU + LF - 0.012
CUFF_LEN = 0.055
S_CUFF = SLEEVE_END - CUFF_LEN
HEM_BAND = 0.05
BAND_W = 0.022
RIB_P = 0.0055
ROSE = "#b07c88"

with bpy.data.libraries.load(os.path.join(WORK, "Cardigan_sim.blend"), link=False) as (src, dst):
    dst.objects = ["CardiganSim"]
ob = dst.objects[0]
bpy.context.scene.collection.objects.link(ob)
ob.name = NAME
G.log("sim mesh", len(ob.data.vertices), "verts", G.tri_count(ob), "tris")

me = ob.data
bm = bmesh.new()
bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bm.faces.ensure_lookup_table()
up = Vector((0, 0, 1))
band = bm.faces.layers.float.new("band")
ribv = bm.verts.layers.float.new("ribv")
seamv = bm.verts.layers.int.get("seamv")
uvk = bm.loops.layers.uv["KnitUV"]
# face normals outward (torso: away from the body axis)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
tot = sum(f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y - CY, 0))) for f in bm.faces
          if abs(f.calc_center_median().x) < 0.15)
if tot < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.normal_update()

loops = G.boundary_loops(bm)
G.log("boundary loops", [len(l) for l in loops])
info = []
for lp in loops:
    c = sum((v.co for v in lp), Vector()) / len(lp)
    info.append((lp, c))
cuffs = [lp for lp, c in info if abs(c.x) > 0.22]
rest = [(lp, c) for lp, c in info if abs(c.x) <= 0.22]
rest.sort(key=lambda t: t[1].z)
hem = rest[0][0]
neck = rest[-1][0]
others = rest[1:-1]
G.log("cuffs", [len(l) for l in cuffs], "hem", len(hem), "neck", len(neck), "other holes", [len(l) for l, _ in others])
WRAP = {}


def set_rib_along(chain, closed, rows):
    acc = [0.0]
    for i in range(1, len(chain)):
        acc.append(acc[-1] + (chain[i].co - chain[i - 1].co).length)
    tot = acc[-1] + ((chain[0].co - chain[-1].co).length if closed else 0)
    k = tot / max(1, round(tot / RIB_P)) / RIB_P if closed else 1.0
    for row in rows:
        for v, a in zip(row, acc):
            v[ribv] = a / k
            if closed:
                WRAP[v] = tot / k


# ---- 1) rib hem, all round (the fronts are sewn closed below the V)
hem = G.order_chain_by(hem, lambda co: (abs(co.x) + 10 * (co.y > CY)))      # start at the centre front
hd = G.smooth_list([d for d in G.outward_dirs(bm, hem)], True, 4)


def hem_rows(i, co):
    d = (hd[i] * 0.35 - up * 0.65).normalized()
    rad = Vector((co.x, co.y - CY, 0)).normalized()
    out = []
    R = 7
    for k in range(1, R + 1):
        t = k / R
        out.append(co + d * HEM_BAND * t - rad * 0.004 * t + rad * 0.003 * math.sin(math.pi * t))
    last = out[-1]
    out.append(last - up * 0.002 - rad * 0.003)
    out.append(last - rad * 0.006 + up * 0.004)
    return out


hrows, _ = G.extrude_rows(bm, hem, hem_rows, closed=True, tag_layer=band, tag_val=1.0)
set_rib_along(hem, True, hrows)

# ---- 2) neck + V band (closed loop: back neck, both V edges, meeting at the V bottom)
neck = G.order_chain_by(neck, lambda co: co.z + 5 * (co.y > CY))           # start at the V bottom
bm.normal_update()
nd = G.smooth_list(G.outward_dirs(bm, neck), True, 5)
nn = [v.normal.copy() for v in neck]


def nb_rows(i, co):
    d = nd[i].normalized()
    n = nn[i]
    out = []
    R = 5
    for k in range(1, R + 1):
        t = k / R
        out.append(co + d * BAND_W * t + n * 0.0012 * math.sin(math.pi * t))
    last = out[-1]
    out.append(last + d * 0.002 - n * 0.003)
    out.append(last - n * 0.006)
    return out


frows, _ = G.extrude_rows(bm, neck, nb_rows, closed=True, tag_layer=band, tag_val=2.0)
for j, row in enumerate(frows):
    for v in row:
        v[ribv] = BAND_W * min(j, 5) / 5

# ---- 3) button band over the sewn centre front (V bottom -> top of the rib hem)
cf = [v for v in bm.verts if seamv is not None and v[seamv] and abs(v.co.x) < 0.012 and v.co.y < CY
      and v.co.z < max(w.co.z for w in neck[:3]) + 0.004]
cf.sort(key=lambda v: -v.co.z)
G.log("centre front seam verts", len(cf))
bm.normal_update()
strip_pts = [v.co.copy() for v in cf] + [r[0].co.copy() for r in hrows[1:-2]
                                         if False]           # hem rows are handled by their own rib
# extend down over the rib hem: follow the hem row under the first CF vertex
k0 = min(range(len(hem)), key=lambda i: (hem[i].co - cf[-1].co).length) if cf else 0
for r in hrows[1:-2]:
    strip_pts.append(r[k0].co.copy())
strip_pts = S.resample(strip_pts, max(4, round(S.plen(strip_pts) / 0.01)))
bverts = []
buttons = []
nrm_cf = []
for i, p in enumerate(strip_pts):
    j = min(range(len(cf)), key=lambda q: (cf[q].co - p).length) if cf else 0
    n = cf[j].normal.copy() if cf else Vector((0, -1, 0))
    n.y = min(n.y, -0.2)
    n.normalize()
    tng = (strip_pts[min(i + 1, len(strip_pts) - 1)] - strip_pts[max(i - 1, 0)]).normalized()
    side = tng.cross(n).normalized()
    row = []
    for t in (-1.0, -0.6, 0.0, 0.6, 1.0):
        off = 0.0025 + 0.0012 * (1 - t * t)
        row.append(bm.verts.new(p + side * (BAND_W * 0.55 * t) + n * off))
    bverts.append(row)
    nrm_cf.append(n)
for i in range(len(bverts) - 1):
    for k in range(4):
        f = bm.faces.new((bverts[i][k], bverts[i][k + 1], bverts[i + 1][k + 1], bverts[i + 1][k]))
        f[band] = 2.0
for i, row in enumerate(bverts):
    for k, v in enumerate(row):
        v[ribv] = BAND_W * k / 4
# buttons: 4 done up on the closed part, 1 undone above on the wearer's left V band
z_hi = strip_pts[0].z - 0.012
z_lo = Z_HEM = strip_pts[-1].z + 0.025
for k in range(4):
    zt = z_lo + (z_hi - z_lo) * k / 3
    i = min(range(len(strip_pts)), key=lambda q: abs(strip_pts[q].z - zt))
    buttons.append((bverts[i][2].co + nrm_cf[i] * 0.0008, nrm_cf[i]))
cand = [(abs(frows[3][i].co.z - (z_hi + 0.075)), i) for i in range(len(neck)) if frows[3][i].co.x > 0.01
        and frows[3][i].co.y < CY]
if cand:
    _, i = min(cand)
    buttons.append(((frows[2][i].co + frows[3][i].co) / 2 + nn[i] * 0.0008, nn[i]))

# ---- 4) rib cuffs, tapering to the wrist; the cuff edge leaves the back of the wrist half visible
for loop in cuffs:
    s_ = "l" if sum(v.co.x for v in loop) > 0 else "r"
    c0, d0 = S.arm_frame(L, s_, S_CUFF)[:2]
    wr_r = 0.035

    def cuff_rows(i, co, s_=s_, c0=c0, d0=d0):
        out = []
        R = 10
        q0 = co - c0
        q0 = q0 - d0 * q0.dot(d0)
        r0 = q0.length
        for k in range(1, R + 1):
            t = k / R
            s = S_CUFF + CUFF_LEN * t
            c, d = S.arm_frame(L, s_, s)[:2]
            q = q0 - d * q0.dot(d)
            r = r0 + (wr_r - r0) * (1 - (1 - min(1, t * 2.2)) ** 2)
            out.append(c + q.normalized() * r)
        c, d = S.arm_frame(L, s_, SLEEVE_END)[:2]
        q = out[-1] - c
        out.append(out[-1] + d * 0.002 - q.normalized() * 0.003)
        out.append(out[-1] - q.normalized() * 0.003 - d * 0.008)
        return out

    crows, _ = G.extrude_rows(bm, loop, cuff_rows, closed=True, tag_layer=band, tag_val=3.0)
    set_rib_along(loop, True, crows)

# ---- rib coordinate per corner (closed loops wrap without a stripe)
rcl = bm.loops.layers.float.new("ribc")
for f in bm.faces:
    vals = [l.vert[ribv] for l in f.loops]
    wr = [WRAP.get(l.vert) for l in f.loops]
    T = next((w for w in wr if w), None)
    wrap = T is not None and max(vals) - min(vals) > T * 0.5
    for l, x in zip(f.loops, vals):
        l[rcl] = x + T if wrap and x < T * 0.5 else x
# band faces: KnitUV = (rib coordinate, row height) so the UV layout has real islands for them
for f in bm.faces:
    if f[band] > 0.5:
        for l in f.loops:
            l[uvk] = (l[rcl] + 3.0 + f[band], l.vert.co.z)

# ---- seam distance (metres) for the sewn-seam groove: BFS over the knit body from the welded seam lines
sd = bm.verts.layers.float.new("seamd")
dist = {}
dq = deque()
for v in bm.verts:
    if seamv is not None and v[seamv]:
        dist[v] = 0.0
        dq.append(v)
while dq:
    v = dq.popleft()
    for e in v.link_edges:
        w = e.other_vert(v)
        nd_ = dist[v] + e.calc_length()
        if nd_ < dist.get(w, 9.0) and nd_ < 0.05:
            dist[w] = nd_
            dq.append(w)
for v in bm.verts:
    v[sd] = dist.get(v, 0.05)
# the centre front seam is hidden under the button band: no groove there
for v in cf:
    v[sd] = 0.05
bm.normal_update()
bm.to_mesh(me)
bm.free()
G.shade_smooth(ob)

# ---- UVMap: copy of KnitUV, islands packed (for the bake / Unreal)
uv0 = me.uv_layers.new(name="UVMap")
kn = me.uv_layers["KnitUV"]
for i in range(len(me.loops)):
    uv0.data[i].uv = kn.data[i].uv
me.uv_layers.active = uv0
G.select_only(ob)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
try:
    bpy.ops.uv.pack_islands(rotate=False, margin=0.004)
except Exception as ex:
    G.log("pack failed", ex)
bpy.ops.object.mode_set(mode='OBJECT')


# ---- knit material (round 2 knit, + seam groove)
def build(nb):
    u, v = nb.uv("KnitUV")
    b = nb.attr("band")
    rc = nb.attr("ribc")
    sdist = nb.attr("seamd")
    isb = nb.smooth(0.5, 0.6, b)
    W, H = 0.0046, 0.0038
    x = nb.sub(nb.mul(nb.fract(nb.div(u, W)), 2.0), 1.0)
    ax = nb.abs(x)
    yv = nb.fract(nb.sub(nb.div(v, H), nb.mul(ax, 0.55)))
    leg = nb.sub(1.0, nb.pow(nb.mul(nb.abs(nb.sub(ax, 0.5)), 2.0), 2.0))
    loop = nb.pow(nb.clamp01(nb.sin(nb.mul(yv, math.pi))), 0.6)
    st = nb.mul(leg, loop)
    ph = nb.div(rc, RIB_P)
    rib = nb.mul(nb.add(nb.cos(nb.mul(ph, 2 * math.pi)), 1.0), 0.5)
    rib = nb.smooth(0.15, 0.85, rib)
    ribv_ = nb.mul(rib, nb.add(0.7, nb.mul(loop, 0.3)))
    h = nb.add(st, nb.mul(nb.sub(ribv_, st), isb))
    fib = nb.noise(u, v, 300.0, 2.0)
    mott = nb.noise(u, v, 25.0, 2.0)
    h = nb.add(nb.mul(h, 0.94), nb.mul(fib, 0.06))
    groove = nb.sub(1.0, nb.smooth(0.0008, 0.0035, sdist))     # sewn seam: a sunk line ~4 mm wide
    groove = nb.mul(groove, nb.sub(1.0, isb))
    h = nb.mul(h, nb.sub(1.0, nb.mul(groove, 0.75)))
    shade = nb.add(0.60, nb.mul(h, 0.48))
    shade = nb.mul(shade, nb.sub(1.0, nb.mul(groove, 0.12)))
    col = nb.rgb_scale(G.srgb(ROSE), nb.mul(shade, nb.add(0.95, nb.mul(mott, 0.10))))
    rough = nb.add(0.80, nb.mul(nb.sub(1.0, h), 0.14))
    return dict(color=col, rough=rough, height=h, height_scale=0.0014, sheen=0.3)


proc = G.proc_material("M_CardiganSewn_proc", build)
me.materials.clear()
me.materials.append(proc)
if A.get("bake"):
    final = G.bake_maps(ob, proc, NAME, res=G.TEX_RES, sheen=0.3, ss=1)
    me.materials.clear()
    me.materials.append(final)
G.rim_thickness(ob, 0.004)
G.shade_smooth(ob)

bmat = bpy.data.materials.new("M_Cardigan_Button")
bmat.use_nodes = True
bs = bmat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = G.srgb("#5a3a3f")
bs.inputs["Roughness"].default_value = 0.32
bs.inputs["Coat Weight"].default_value = 0.3
bt = G.make_buttons([p for p, _ in buttons], [n for _, n in buttons], 0.0075, 0.0022, "Buttons", bmat)
ob.data.materials.append(bmat)
for p in bt.data.polygons:
    p.material_index = 1
ob = G.join([ob, bt], NAME)
bpy.data.objects.remove(body)
G.export(ob, NAME)
sim = json.load(open(os.path.join(WORK, "Cardigan_sim.json")))
G.write_stats(NAME, dict(tris=G.tri_count(ob), seconds=round(time.time() - T0), sim=sim, baked=bool(A.get("bake"))))
G.log("CARDIGAN SEWN DONE tris %d time %.0fs" % (G.tri_count(ob), time.time() - T0))
