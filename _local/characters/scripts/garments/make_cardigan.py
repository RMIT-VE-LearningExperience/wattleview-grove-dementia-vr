"""(b) Maria: dusty-rose button cardigan, worn open. Ribbed hem, ribbed cuffs, ribbed front/neck band,
6 buttons on the wearer's left band, hip length, a little loose, sleeves to the wrist.
Run: blender -b -P make_cardigan.py -- [--body PATH]"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

T0 = time.time()
A = G.args()
G.reset_scene()
body, L = G.load_body(A.get("body"))
CY = L["cy"]
BUST = L["bust_z"]
NB = L["neck_base"]
HEM_BAND = 0.05                      # rib hem height
HEM_CUT = L["hip_z"] - 0.01 + HEM_BAND   # body of the cardigan ends here, rib below -> ends ~1 cm below hip line
CUFF_LEN = 0.06
LU, LF = L["len_up_l"], L["len_fo_l"]
SLEEVE_END = LU + LF + 0.012          # finished sleeve (cuff edge) just past the wrist bone
CUFF_S = SLEEVE_END - CUFF_LEN       # shell ends here, cuff added below
BAND_W = 0.022
ROSE = "#b07c88"                      # round 2: dusty rose (mauve, a little grey); baked mean is logged
G.TEX_RES = 4096                     # round 2: knit must read on the forearm at 0.5 m
G.TEXEL_DENSITY = 2400.0


def xo(z):
    """half width of the front opening (worn open), widens into a V towards the neck."""
    zv = BUST + 0.02
    if z < zv:
        return 0.060
    t = min(1.0, (z - zv) / (NB.z - zv))
    return 0.060 + 0.030 * t * t


def ease(co, part):
    if part[0] == "arm":
        s = part[2]
        return 0.024 + 0.008 * min(1.0, s / (LU + LF))
    if part[0] == "torso":
        # round 2: more ease below the bust so the knit hangs; less on the shoulder top (no pad look)
        top = max(0.0, min(1.0, (co.z - (BUST + 0.05)) / 0.06))
        return (0.032 - 0.012 * top) + 0.016 * max(0.0, min(1.0, (L["waist_z"] - co.z) / 0.12))
    return 0.012


shell = G.build_shell(body, L, ease, hang=dict(z_ref=BUST, z_min=HEM_CUT - 0.03, taper=0.02),
                      voxel=0.0127, name="Maria_Cardigan")


def is_front_open(c):
    return c.y < CY + 0.02 and abs(c.x) < xo(c.z)


def keep(c, part):
    if part[0] == "arm":
        return part[2] < CUFF_S
    if part[0] != "torso":
        return False
    if c.z < HEM_CUT:
        return False
    if is_front_open(c):
        return False
    # back / side neckline: a little below the neck base
    if c.z > NB.z - 0.012 and math.hypot(c.x - NB.x, c.y - NB.y) < 0.09:
        return False
    return True


G.cut(shell, L, keep)


def snap(co):
    part = G.classify(co, L)
    if part[0] in ("arm", "hand"):
        s_ = part[1]
        c, d = G.arm_point(L, s_, CUFF_S)
        if (co - c).dot(d) > -0.03:
            return co - d * (co - c).dot(d)
        return None
    if co.z < HEM_CUT + 0.012:
        return Vector((co.x, co.y, HEM_CUT))
    if co.y < CY + 0.02 and abs(co.x) < xo(co.z) + 0.02 and co.z < NB.z - 0.03:
        return Vector((math.copysign(xo(co.z), co.x), co.y, co.z))
    return None


G.relax_boundary(shell, snap, iters=10)

# ---- cloth: shoulders + cuff ends pinned, forearm cloth grows -> bunching folds above the cuff
me = shell.data
pin, grow = {}, {}
for v in me.vertices:
    part = G.classify(v.co, L)
    w = 0.0
    if part[0] == "torso":
        w = max(0.0, min(1.0, (v.co.z - (BUST + 0.09)) / 0.04))
    elif part[0] in ("arm", "hand"):
        s = part[2]
        w = max(0.0, min(1.0, (0.12 - s) / 0.05))
        w = max(w, max(0.0, min(1.0, (s - (CUFF_S - 0.02)) / 0.015)))
        g = min(1.0, max(0.0, (s - (LU + 0.02)) / 0.04)) * min(1.0, max(0.0, (CUFF_S - 0.01 - s) / 0.03))
        grow[v.index] = g
    pin[v.index] = w
G.cloth_sim(shell, [(body, 0.010)], frames=48, pin=pin, shrink=grow, shrink_val=-0.07,
            mass=0.3, tension=10, bending=0.25, thickness=0.004, quality=6)
G.smooth_mod(shell, 0.4, 3)
# round 2: sculpted drape folds that hang from the bust / shoulder blades (torso only)
G.hang_folds(shell, L, BUST + 0.03, HEM_CUT + 0.10, 0.0075, n_folds=8, seed=0.4,
             mask=lambda co: G.classify(co, L)[0] == "torso")
G.smooth_mod(shell, 0.3, 2)
G.relax_boundary(shell, snap, iters=3)

# ---- bands
bm = bmesh.new()
bm.from_mesh(shell.data)
bm.normal_update()
band = bm.faces.layers.float.new("band")       # 1 hem rib, 2 front band, 3 cuff
ribc = bm.verts.layers.float.new("ribv")       # rib coordinate (metres across the ribs), per vertex
loops = G.boundary_loops(bm)
loops.sort(key=len, reverse=True)
main = loops[0]
cuffs = loops[1:3]
G.log("boundary loops", [len(l) for l in loops])
up = Vector((0, 0, 1))
RIB_P = 0.0055                                  # 2x2-ish rib, one wale pair per 5.5 mm


def set_rib_along(chain, closed, rows=None):
    acc = [0.0]
    for i in range(1, len(chain)):
        acc.append(acc[-1] + (chain[i].co - chain[i - 1].co).length)
    tot = acc[-1] + ((chain[0].co - chain[-1].co).length if closed else 0)
    k = tot / max(1, round(tot / RIB_P)) / RIB_P if closed else 1.0      # integer rib count on loops
    for row in (rows or [chain]):
        for v, a in zip(row, acc):
            v[ribc] = a / k
            if closed:
                WRAP[v] = tot / k            # value where the loop closes (for the corner fix)


WRAP = {}


# 1) rib hem: split the main loop into the hem run and the rest
is_hem = [v.co.z < HEM_CUT + 0.006 and v.co.y > -0.5 for v in main]
n = len(main)
start = next(i for i in range(n) if is_hem[i] and not is_hem[i - 1])
main = main[start:] + main[:start]
k_end = next(i for i in range(n) if not is_hem[(start + i) % n]) - 1
hem = main[:k_end + 1]
rest = main[k_end + 1:]
G.log("hem verts", len(hem), "front/neck verts", len(rest))


def hem_rows(i, co):
    rad = Vector((co.x, co.y - CY, 0)).normalized()
    out = []
    R = 7
    for k in range(1, R + 1):
        t = k / R
        out.append(co - up * HEM_BAND * t - rad * 0.002 * (t ** 1.5) + rad * 0.004 * math.sin(math.pi * t))
    last = out[-1]
    out.append(last - up * 0.002 - rad * 0.003)        # rolled edge
    out.append(last - rad * 0.006 + up * 0.004)
    return out


hrows, _ = G.extrude_rows(bm, hem, hem_rows, closed=False, tag_layer=band, tag_val=1.0)
set_rib_along(hem, False, hrows)
# 2) front + neck band along: hem-band side (bottom->top) + rest + other hem-band side (top->bottom)
nr = len(hrows) - 1
side_a = [hrows[j][-1] for j in range(nr - 2, 0, -1)]      # skip the two roll rows
side_b = [hrows[j][0] for j in range(1, nr - 1)]
chain = side_a + [hem[-1]] + rest + [hem[0]] + side_b
bm.normal_update()
dirs = G.outward_dirs(bm, chain)
dirs = G.smooth_list(dirs, False, 4)
nrm = [v.normal.copy() for v in chain]
buttons = []


def fb_rows(i, co):
    d = dirs[i].normalized()
    nn = nrm[i]
    out = []
    R = 5
    for k in range(1, R + 1):
        t = k / R
        out.append(co + d * BAND_W * t + nn * 0.0012 * math.sin(math.pi * t))
    last = out[-1]
    out.append(last + d * 0.002 - nn * 0.003)          # rounded band edge
    out.append(last - nn * 0.006)
    return out


frows, _ = G.extrude_rows(bm, chain, fb_rows, closed=False, tag_layer=band, tag_val=2.0)
for j, row in enumerate(frows):
    for v in row:
        v[ribc] = BAND_W * min(j, 5) / 5            # ribs run along the band -> pattern across it
# button positions on the wearer's left band (+X)
zs = [HEM_CUT - 0.032 + (BUST + 0.015 - (HEM_CUT - 0.032)) * k / 5 for k in range(6)]
for zt in zs:
    cand = [(abs(frows[3][i].co.z - zt), i) for i in range(len(chain))
            if frows[3][i].co.x > 0 and frows[3][i].co.y < CY]
    _, i = min(cand)
    p = (frows[2][i].co + frows[3][i].co) / 2
    buttons.append((p, nrm[i]))
# 3) cuffs: rib tapers to the wrist, turned edge
for loop in cuffs:
    s_ = "l" if sum(v.co.x for v in loop) > 0 else "r"
    c0, d = G.arm_point(L, s_, CUFF_S)
    wr_r = 0.034

    def cuff_rows(i, co, s_=s_, d=d):
        out = []
        R = 10
        for k in range(1, R + 1):
            t = k / R
            s = CUFF_S + CUFF_LEN * t
            c, dd = G.arm_point(L, s_, s)
            q = co - c0
            q = q - d * q.dot(d)
            r0 = q.length
            r = r0 + (wr_r - r0) * (1 - (1 - min(1, t * 2.2)) ** 2)
            out.append(c + q.normalized() * r)
        c, dd = G.arm_point(L, s_, SLEEVE_END)
        q = out[-1] - c
        out.append(out[-1] + dd * 0.002 - q.normalized() * 0.003)
        out.append(out[-1] - q.normalized() * 0.003 - dd * 0.008)
        return out

    crows, _ = G.extrude_rows(bm, loop, cuff_rows, closed=True, tag_layer=band, tag_val=3.0)
    set_rib_along(loop, True, crows)
# rib coordinate per face corner: faces across the closure of a cuff loop get +period, so no seam stripe
rcl = bm.loops.layers.float.new("ribc")
for f in bm.faces:
    vals = [l.vert[ribc] for l in f.loops]
    wr = [WRAP.get(l.vert) for l in f.loops]
    T = next((w for w in wr if w), None)
    wrap = T is not None and max(vals) - min(vals) > T * 0.5
    for l, x in zip(f.loops, vals):
        l[rcl] = x + T if wrap and x < T * 0.5 else x
# round 2: armhole seam on a clean plane (was a stair line from per-face labels -> light patches)
ARMHOLE = {}
for s_ in "lr":
    S_, E_ = L[f"shoulder_{s_}"], L[f"elbow_{s_}"]
    d_ = (E_ - S_).normalized()
    p0 = S_ + d_ * 0.05
    ARMHOLE[s_] = (p0, d_)
    sx = 1 if S_.x > 0 else -1
    fs = [f for f in bm.faces if f[band] < 0.5 and f.calc_center_median().x * sx > 0.05]
    es = list({e for f in fs for e in f.edges})
    vs = list({v for f in fs for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=fs + es + vs, dist=1e-6, plane_co=p0, plane_no=d_)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
tot = 0.0
for f in bm.faces:
    c = f.calc_center_median()
    part = G.classify(c, L)
    if part[0] == "torso":
        tot += f.normal.dot(Vector((c.x, c.y - CY, 0)))
if tot < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(shell.data)
bm.free()
G.shade_smooth(shell)

# ---- UV
bandv = {i: a.value for i, a in enumerate(shell.data.attributes["band"].data)}


def part_fn(c, f):
    b = bandv.get(f.index, 0)
    if b > 0.5:
        return "band%d%s" % (round(b), "" if b < 2.5 else ("l" if c.x > 0 else "r"))
    p = G.classify(c, L)
    if p[0] in ("arm", "hand"):
        p0, d_ = ARMHOLE[p[1]]
        if (c - p0).dot(d_) > 0:
            return "arm_" + p[1]
    a = math.atan2(c.x, -(c.y - CY))
    if abs(a) > math.radians(100):
        return "back"
    return "front_l" if c.x > 0 else "front_r"


def wrap_fn(label, co):
    if label.startswith("arm_"):
        return G.arm_angle(co, L, label[-1])
    if label == "band1":
        return None
    return None


G.mark_seams_and_unwrap(shell, L, part_fn, wrap_fn)


# ---- knit material
def build(nb):
    u, v = nb.uv("KnitUV")
    b = nb.attr("band")
    rc = nb.attr("ribc")
    isb = nb.smooth(0.5, 0.6, b)
    W, H = 0.0046, 0.0038
    x = nb.sub(nb.mul(nb.fract(nb.div(u, W)), 2.0), 1.0)
    ax = nb.abs(x)
    yv = nb.fract(nb.sub(nb.div(v, H), nb.mul(ax, 0.55)))
    leg = nb.sub(1.0, nb.pow(nb.mul(nb.abs(nb.sub(ax, 0.5)), 2.0), 2.0))
    loop = nb.pow(nb.clamp01(nb.sin(nb.mul(yv, math.pi))), 0.6)
    st = nb.mul(leg, loop)
    # rib: raised knit wales and sunk purl wales
    ph = nb.div(rc, RIB_P)
    rib = nb.mul(nb.add(nb.cos(nb.mul(ph, 2 * math.pi)), 1.0), 0.5)
    rib = nb.smooth(0.15, 0.85, rib)
    ribv = nb.mul(rib, nb.add(0.7, nb.mul(loop, 0.3)))
    h = nb.add(st, nb.mul(nb.sub(ribv, st), isb))
    fib = nb.noise(u, v, 300.0, 2.0)
    mott = nb.noise(u, v, 25.0, 2.0)
    h = nb.add(nb.mul(h, 0.94), nb.mul(fib, 0.06))       # round 2: fibre noise down (was felt-like)
    shade = nb.add(0.60, nb.mul(h, 0.48))                 # stitch gaps darker -> knit reads
    col = nb.rgb_scale(G.srgb(ROSE), nb.mul(shade, nb.add(0.95, nb.mul(mott, 0.10))))
    rough = nb.add(0.80, nb.mul(nb.sub(1.0, h), 0.14))
    return dict(color=col, rough=rough, height=h, height_scale=0.0014, sheen=0.3)


proc = G.proc_material("M_Cardigan_proc", build)
shell.data.materials.clear()
shell.data.materials.append(proc)
final = G.bake_maps(shell, proc, "Maria_Cardigan", res=G.TEX_RES, sheen=0.3, ss=2)   # round 2: anti-aliased bake
shell.data.materials.clear()
shell.data.materials.append(final)
G.rim_thickness(shell, 0.004)
G.shade_smooth(shell)

# ---- buttons (own material slot)
bmat = bpy.data.materials.new("M_Cardigan_Button")
bmat.use_nodes = True
bs = bmat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = G.srgb("#5a3a3f")
bs.inputs["Roughness"].default_value = 0.32
bs.inputs["Coat Weight"].default_value = 0.3
bt = G.make_buttons([p for p, _ in buttons], [n for _, n in buttons], 0.0075, 0.0022, "Buttons", bmat)
shell.data.materials.append(bmat)
for p in bt.data.polygons:
    p.material_index = 1
ob = G.join([shell, bt], "Maria_Cardigan")
bpy.data.objects.remove(body)
blend, fbx = G.export(ob, "Maria_Cardigan")
G.write_stats("Maria_Cardigan", dict(tris=G.tri_count(ob), seconds=round(time.time() - T0), tex=G.TEX_RES))
G.log("CARDIGAN DONE tris %d time %.0fs" % (G.tri_count(ob), time.time() - T0))
