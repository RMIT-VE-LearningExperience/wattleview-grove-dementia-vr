"""ROUND 3g COPY of make_blouse.py: full front panel (no hidden-face cut in the front), 12-ring margin at the
back / sleeves, inner collar faces, all outputs named Maria_Blouse3h*. The round 2 files stay as they are."""
"""(c) Maria: cream soft cotton blouse, pointed collar, buttoned front placket, top button open,
very faint small pale-pink floral print. Short sleeves to above the elbow (hidden under the cardigan).
Sits under the cardigan (pushed >= 6 mm inside it) and over the trouser waistband.
Run AFTER make_trousers.py and make_cardigan.py:  blender -b -P make_blouse.py -- [--body PATH]"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

T0 = time.time()
A = G.args()
G.reset_scene()
body, L = G.load_body(A.get("body"))
CY = L["cy"]
BUST = L["bust_z"]
NB = L["neck_base"]
LU = L["len_up_l"]
HEM_Z = L["hip_z"] + 0.012            # under the cardigan rib hem
SLEEVE_S = LU * 0.72                  # short sleeve, fully under the cardigan sleeve
ZV = NB.z - 0.090                     # bottom of the open V (top button undone)
XV = 0.034                            # half width of the V at the neck base
CREAM = "#ecdfca"
PINK = "#e6c9c3"                      # low contrast pale pink


def xv(z):
    if z < ZV:
        return 0.0
    t = min(1.0, (z - ZV) / (NB.z - ZV))
    return XV * (t ** 0.85)


def ease(co, part):
    if part[0] == "arm":
        return 0.011
    if part[0] == "torso":
        return 0.016 + 0.010 * max(0.0, min(1.0, (L["waist_z"] + 0.10 - co.z) / 0.25))   # 3h: soft ramp, more ease
    return 0.008


shell = G.build_shell(body, L, ease, hang=dict(z_ref=BUST, z_min=HEM_Z - 0.03, taper=0.04),
                      voxel=0.011, name="Maria_Blouse")


def keep(c, part):
    if part[0] == "arm":
        return part[2] < SLEEVE_S
    if part[0] != "torso":
        return False
    if c.z < HEM_Z:
        return False
    if c.y < CY and abs(c.x) < xv(c.z):
        return False
    if c.z > NB.z - 0.004 and math.hypot(c.x - NB.x, c.y - NB.y) < 0.075:
        return False
    return True


G.cut(shell, L, keep)


def snap(co):
    part = G.classify(co, L)
    if part[0] in ("arm", "hand"):
        c, d = G.arm_point(L, part[1], SLEEVE_S)
        if (co - c).dot(d) > -0.03:
            return co - d * (co - c).dot(d)
        return None
    if co.z < HEM_Z + 0.012:
        return Vector((co.x, co.y, HEM_Z))
    if co.y < CY and ZV - 0.01 < co.z < NB.z - 0.02 and abs(co.x) < XV + 0.02:
        return Vector((math.copysign(max(xv(co.z), 0.0015), co.x), co.y, co.z))
    return None


G.relax_boundary(shell, snap, iters=30)
G.hang_folds(shell, L, BUST - 0.02, HEM_Z + 0.06, 0.0035, n_folds=10, seed=1.3,
             mask=lambda co: G.classify(co, L)[0] == "torso")
G.smooth_mod(shell, 0.5, 8)   # 3h: smoother shell (belly crumple)

# ---- placket: raised strip below the V
bm = bmesh.new()
bm.from_mesh(shell.data)
bm.normal_update()
for v in bm.verts:
    if v.co.y < CY and v.co.z < ZV + 0.004 and abs(v.co.x) < 0.016:
        w = 1.0 - max(0.0, (abs(v.co.x) - 0.011) / 0.005)
        v.co += v.normal * 0.0016 * w

# ---- collar on the neck loop (stand + fall), revers along the open V
band = bm.faces.layers.float.new("band")       # 1 collar, 2 hem, 3 sleeve hem
crow = bm.verts.layers.float.new("crow")       # 0 neckline -> 1 collar outer edge
loops = G.boundary_loops(bm)
loops.sort(key=lambda lp: -sum(v.co.z for v in lp) / len(lp))
neck = loops[0]
others = loops[1:]
# round 2: the collar sits on the neckline only (open chain over the back); the V edges get a
# narrow facing. The two collar ends grow into clear points that lie down onto the chest.
iv = min(range(len(neck)), key=lambda k: neck[k].co.z)
neck = neck[iv:] + neck[:iv]                                  # starts at the bottom of the V
THR = NB.z - 0.028
hi = [k for k, v in enumerate(neck) if v.co.z > THR]
i0, i1 = hi[0], hi[-1]
chain = neck[i0:i1 + 1]
vedge = neck[i1:] + neck[:i0 + 1]
bm.normal_update()
dirs = G.smooth_list(G.outward_dirs(bm, chain), False, 4)
nrm = G.smooth_list([v.normal.copy() for v in chain], False, 3)
NC = len(chain)
# arc length parameter along the chain
acc = [0.0]
for k in range(1, NC):
    acc.append(acc[-1] + (chain[k].co - chain[k - 1].co).length)
TOT = acc[-1]


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def collar_rows(i, co):
    d = dirs[i].normalized()
    n = nrm[i].normalized()
    e = min(acc[i], TOT - acc[i])                    # distance to the nearer collar end
    tip = smoothstep(1.0 - e / 0.075)                # 1 at the collar end
    hs = 0.022 * (1.0 - 0.55 * tip)                  # stand is lower at the front
    wf = 0.040 + 0.040 * tip ** 1.6                  # fall: 4 cm at the back, 8 cm at the points
    # round 2b: at the collar ends the neckline turns down into the V, so the outward direction tips
    # sideways and the stand crumpled. Blend it towards "up along the neck" near the ends.
    up = Vector((0, 0, 1)) - n * n.z
    if up.length > 1e-6:
        d = (d * (1.0 - 0.8 * tip) + up.normalized() * 0.8 * tip).normalized()
    side = Vector((math.copysign(1.0, co.x), 0, 0)) if abs(co.x) > 1e-4 else Vector()
    out = []
    for k in (1, 2, 3):
        out.append(co + d * hs * k / 3 + n * 0.0008 * k)
    top = co + d * hs
    out.append(top + d * 0.0022 + n * 0.0024)        # fold line
    out.append(top + n * 0.0048)
    for k in range(1, 6):
        t = k / 5
        down = (-d * (1.0 - 0.35 * tip) + side * 0.55 * tip).normalized()
        out.append(top + down * wf * t + n * (0.0052 + 0.0030 * t * (1 - tip)))
    return out


crows, cf = G.extrude_rows(bm, chain, collar_rows, closed=False, tag_layer=band, tag_val=1.0)
for j, row in enumerate(crows):
    for v in row:
        v[crow] = min(1.0, j / (len(crows) - 1))
# V edges: narrow turned facing (tag 4)
bm.normal_update()
nv = [v.normal.copy() for v in vedge]
G.extrude_rows(bm, vedge, lambda i, co: [co + nv[i] * 0.0010, co - nv[i] * 0.0016], closed=False,
               tag_layer=band, tag_val=4.0)
others = [lp for lp in others]
# body hem + sleeve hems: small turned edge
for lp in others:
    zavg = sum(v.co.z for v in lp) / len(lp)
    is_hem = abs(zavg - HEM_Z) < 0.02 and len(lp) > 60
    tv = 2.0 if is_hem else 3.0
    bm.normal_update()
    nn = [v.normal.copy() for v in lp]

    def hrows(i, co, nn=nn):
        return [co + nn[i] * 0.0012 - Vector((0, 0, 0.0012)) * (1 if is_hem else 0), co - nn[i] * 0.0018]
    G.extrude_rows(bm, lp, hrows, closed=True, tag_layer=band, tag_val=tv)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
tot = 0.0
for f in bm.faces:
    c = f.calc_center_median()
    if G.classify(c, L)[0] == "torso" and f[band] < 0.5:
        tot += f.normal.dot(Vector((c.x, c.y - CY, 0)))
if tot < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(shell.data)
bm.free()
G.shade_smooth(shell)


# ---- fit against the cardigan (6 mm inside) and the trousers (over the waistband)
def load_mesh(base):
    p = os.path.join(G.OUT_DIR, base + ".blend")
    if not os.path.exists(p):
        return None
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = [base] if base in src.objects else []
    if not dst.objects or dst.objects[0] is None:
        return None
    o = dst.objects[0]
    bpy.context.scene.collection.objects.link(o)
    return o


def fit_layers():
    card = load_mesh("Maria_Cardigan")
    trou = load_mesh("Maria_Trousers")
    me = shell.data
    bandv = [a.value for a in me.attributes["band"].data]
    vband = [0.0] * len(me.vertices)
    for p in me.polygons:
        for vi in p.vertices:
            vband[vi] = max(vband[vi], bandv[p.index])
    moved_c = moved_t = 0
    if card:
        tc = G.bvh_of(card)
        for v in me.vertices:
            if vband[v.index] == 1.0 and v.co.z > NB.z - 0.03:
                continue                              # collar above the cardigan neckline stays out
            n = v.normal
            hit_in = tc.ray_cast(v.co + n * 0.0001, -n, 0.04)
            hit_out = tc.ray_cast(v.co, n, 0.006)
            if hit_in[0] is not None and hit_in[3] < 0.04 and vband[v.index] != 1.0:
                v.co = hit_in[0] - n * 0.006; moved_c += 1
            elif hit_out[0] is not None:
                v.co = hit_out[0] - n * 0.006; moved_c += 1
    if trou:
        tt = G.bvh_of(trou)
        for v in me.vertices:
            if v.co.z > L["waist_z"] + 0.09:
                continue
            n = v.normal
            hit = tt.ray_cast(v.co - n * 0.0001, n, 0.03)
            if hit[0] is not None:
                v.co = hit[0] + n * 0.003; moved_t += 1
    me.update()
    G.log("fit: moved %d verts inside the cardigan, %d verts over the trousers" % (moved_c, moved_t))
    for o in (card, trou):
        if o:
            bpy.data.objects.remove(o)
    return moved_c, moved_t


FIT = fit_layers()
G.smooth_mod(shell, 0.2, 1)


def cut_hidden(rings=12):
    """round 2: delete blouse faces that the cardigan covers (outward ray hits it), keep a margin of
    a few face rings around the visible part, always keep the collar. No poke-through is possible there."""
    card = load_mesh("Maria_Cardigan")
    if not card:
        return 0
    tc = G.bvh_of(card)
    bm = bmesh.new()
    bm.from_mesh(shell.data)
    bm.normal_update()
    lay = bm.faces.layers.float.get("band")
    vis = set()
    poke = set()
    for f in bm.faces:
        if lay is not None and f[lay] in (1.0, 4.0):
            vis.add(f); continue
        c = f.calc_center_median()
        # round 2c: the blouse is only ever seen in the cardigan front opening. Everything outside a
        # front panel (back, sides, sleeves) goes, so no stray piece can poke through at the back,
        # the sleeves or the hem corners.
        # round 3g: the whole front (side seam to side seam, collar to hem) is kept, never cut
        if c.y < CY:
            vis.add(f); continue
        poke_back = True
        # round 2b: a face that has the cardigan right behind it pokes through -> never visible
        # (round 3c tried 1.2 cm + a front-view ray here; it made MORE holes, reverted to round 2.
        #  The try is kept in garments/Maria/_3c_blouse_try/.)
        continue   # 3g: back / sleeve faces go unless they fall in the ring margin
    keep = set(vis)
    front = set(vis)
    for _ in range(rings):
        nxt = set()
        for f in front:
            for e in f.edges:
                for g in e.link_faces:
                    if g not in keep and g not in poke:
                        nxt.add(g)
        keep |= nxt
        front = nxt
    dead = [f for f in bm.faces if f not in keep]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(shell.data)
    bm.free()
    shell.data.update()
    bpy.data.objects.remove(card)
    G.log("hidden cut: removed %d faces (%d poked through), kept %d" % (len(dead), len(poke), len(keep)))
    return len(dead)


HID = cut_hidden()


def inner_collar():
    """3g: duplicate the collar faces (band 1), flip them and set them 0.6 mm inside, so the inside of the
    collar stand shows blouse cloth without a two-sided material."""
    bm = bmesh.new(); bm.from_mesh(shell.data); bm.normal_update()
    lay = bm.faces.layers.float.get("band")
    src = [f for f in bm.faces if f[lay] == 1.0]
    nrm = {}
    for f in src:
        for v in f.verts:
            nrm.setdefault(v.index, v.normal.copy())
    res = bmesh.ops.duplicate(bm, geom=src)
    vmap = res["vert_map"]
    newf = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)]
    for ov, nv in vmap.items():
        if isinstance(ov, bmesh.types.BMVert) and ov.index in nrm:
            nv.co = ov.co - nrm[ov.index] * 0.0006
    bmesh.ops.reverse_faces(bm, faces=newf)
    bm.to_mesh(shell.data); bm.free(); shell.data.update()
    G.log("inner collar faces added:", len(newf))
    return len(newf)


INNER = inner_collar()

# ---- UV
bandv = {i: a.value for i, a in enumerate(shell.data.attributes["band"].data)}


def part_fn(c, f):
    b = bandv.get(f.index, 0)
    if b > 0.5:
        return "band%d%s" % (round(b), "l" if c.x > 0 else "r")
    p = G.classify(c, L)
    if p[0] in ("arm", "hand"):
        return "arm_" + p[1]
    a = math.atan2(c.x, -(c.y - CY))
    if abs(a) > math.radians(100):
        return "back"
    return "front_l" if c.x > 0 else "front_r"


def wrap_fn(label, co):
    if label.startswith("arm_"):
        return G.arm_angle(co, L, label[-1])
    return None


G.mark_seams_and_unwrap(shell, L, part_fn, wrap_fn)


# ---- material: soft cotton plain weave, faint small floral
def build(nb):
    u, v = nb.uv("KnitUV")
    x, y, z = nb.position()
    b = nb.attr("band")
    cr = nb.attr("crow")
    isc = nb.sub(1.0, nb.smooth(0.5, 0.6, nb.abs(nb.sub(b, 1.0))))      # collar
    # plain weave (0.5 mm threads) + slub
    wu = nb.abs(nb.sin(nb.div(u, 0.00028)))
    wv = nb.abs(nb.sin(nb.div(v, 0.00028)))
    weave = nb.mul(nb.add(wu, wv), 0.5)
    slub = nb.noise(u, v, 180.0, 2.0)
    # floral: one small 5-petal flower per Voronoi cell (~22 mm spacing)
    sc = 46.0
    cmb = nb.n.new("ShaderNodeCombineXYZ")
    nb._in(cmb.inputs[0], nb.mul(u, sc)); nb._in(cmb.inputs[1], nb.mul(v, sc))
    vor = nb.n.new("ShaderNodeTexVoronoi")
    vor.voronoi_dimensions = '2D'
    nb.l.new(cmb.outputs[0], vor.inputs["Vector"])
    vor.inputs["Scale"].default_value = 1.0
    vor.inputs["Randomness"].default_value = 0.85
    sp = nb.n.new("ShaderNodeSeparateXYZ")
    nb.l.new(vor.outputs["Position"], sp.inputs[0])
    sco = nb.n.new("ShaderNodeSeparateColor")
    nb.l.new(vor.outputs["Color"], sco.inputs[0])
    ox = nb.div(nb.sub(nb.mul(u, sc), sp.outputs[0]), sc)
    oy = nb.div(nb.sub(nb.mul(v, sc), sp.outputs[1]), sc)
    r = nb.sqrt(nb.add(nb.mul(ox, ox), nb.mul(oy, oy)))
    th = nb.add(nb.atan2(oy, ox), nb.mul(sco.outputs[0], 6.283))
    size = nb.add(0.0028, nb.mul(sco.outputs[1], 0.0016))
    petal = nb.mul(size, nb.add(0.45, nb.mul(nb.abs(nb.cos(nb.mul(th, 2.5))), 0.55)))
    flower = nb.sub(1.0, nb.smooth(0.0, 0.00045, nb.sub(r, petal)))
    centre = nb.sub(1.0, nb.smooth(0.0006, 0.0009, r))
    keepf = nb.smooth(0.18, 0.22, sco.outputs[2])                         # ~80 % of cells have a flower
    flower = nb.mul(flower, keepf)
    # tiny leaf pair, even fainter
    lx = nb.sub(ox, nb.mul(size, 1.6))
    leaf = nb.sub(1.0, nb.smooth(0.0, 0.0004, nb.sub(nb.sqrt(nb.add(nb.mul(nb.mul(lx, lx), 3.0), nb.mul(oy, oy))), 0.0016)))
    leaf = nb.mul(leaf, keepf)
    col = nb.rgb_mix(nb.mul(flower, 0.9), G.srgb(CREAM), G.srgb(PINK))
    col = nb.rgb_mix(nb.mul(centre, nb.mul(keepf, 0.5)), col, G.srgb("#d8b5ab"))
    col = nb.rgb_mix(nb.mul(leaf, 0.35), col, G.srgb("#d9d6bd"))
    # topstitch: collar edge (crow ~ 0.93), placket edges (|x| = 0.0105 below the V)
    st_c = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.02, nb.abs(nb.sub(cr, 0.93)))), isc)
    inpl = nb.mul(nb.sub(1.0, nb.smooth(ZV - 0.002, ZV + 0.002, z)), nb.sub(1.0, nb.smooth(CY - 0.01, CY + 0.01, y)))
    st_p = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.0007, nb.abs(nb.sub(nb.abs(x), 0.0105)))), inpl)
    edge_p = nb.mul(nb.sub(1.0, nb.smooth(0.0, 0.0006, nb.abs(nb.sub(x, 0.0135)))), inpl)   # overlap edge
    stitch = nb.mx(st_c, st_p)
    dash = nb.smooth(0.3, 0.5, nb.abs(nb.sin(nb.div(nb.add(u, v), 0.0007))))
    stitch = nb.mul(stitch, dash)
    col = nb.rgb_scale(col, nb.mul(nb.sub(1.0, nb.mul(stitch, 0.10)), nb.sub(1.0, nb.mul(edge_p, 0.18))))
    col = nb.rgb_scale(col, nb.add(0.97, nb.mul(slub, 0.06)))
    h = nb.add(nb.mul(weave, 0.0), nb.mul(slub, 0.3))   # weave is below the texel size: keep it out of the normal
    h = nb.sub(h, nb.mul(stitch, 0.6))
    h = nb.sub(h, nb.mul(edge_p, 1.0))
    rough = nb.add(0.72, nb.mul(slub, 0.1))
    return dict(color=col, rough=rough, height=h, height_scale=0.0004, sheen=0.15)


proc = G.proc_material("M_Blouse_proc", build)
shell.data.materials.clear()
shell.data.materials.append(proc)
final = G.bake_maps(shell, proc, "Maria_Blouse3h", sheen=0.15)
shell.data.materials.clear()
shell.data.materials.append(final)
G.rim_thickness(shell, 0.0012)
G.shade_smooth(shell)

# ---- buttons: 4 on the placket + the open top one on the wearer's right V edge
me = shell.data
bvh = G.bvh_of(shell)
pts, nrms = [], []
for k in range(4):
    zt = ZV - 0.018 - k * 0.072
    if zt < HEM_Z + 0.03:
        break
    hit = bvh.ray_cast(Vector((0.0, CY - 0.5, zt)), Vector((0, 1, 0)), 1.0)
    if hit[0] is not None:
        pts.append(hit[0]); nrms.append(-hit[1] if hit[1].y > 0 else hit[1])
zt = ZV + 0.022
hit = bvh.ray_cast(Vector((-(xv(zt) + 0.009), CY - 0.5, zt)), Vector((0, 1, 0)), 1.0)
if hit[0] is not None:
    pts.append(hit[0]); nrms.append(-hit[1] if hit[1].y > 0 else hit[1])
bmat = bpy.data.materials.new("M_Blouse_Button")
bmat.use_nodes = True
bs = bmat.node_tree.nodes["Principled BSDF"]
bs.inputs["Base Color"].default_value = G.srgb("#efe8dc")
bs.inputs["Roughness"].default_value = 0.25
bs.inputs["Coat Weight"].default_value = 0.4
bt = G.make_buttons(pts, nrms, 0.0052, 0.0016, "Buttons", bmat)
shell.data.materials.append(bmat)
for p in bt.data.polygons:
    p.material_index = 1
ob = G.join([shell, bt], "Maria_Blouse")
for m in ob.data.materials:
    if m and m.name.startswith("M_Maria_Blouse3h"):
        m.name = "M_Maria_Blouse"
G.log("material slots:", [m.name for m in ob.data.materials if m])
bpy.data.objects.remove(body)
blend, fbx = G.export(ob, "Maria_Blouse3h")
G.write_stats("Maria_Blouse3h", dict(tris=G.tri_count(ob), seconds=round(time.time() - T0), tex=G.TEX_RES,
                                   fit_moved_cardigan=FIT[0], fit_moved_trousers=FIT[1], hidden_faces_removed=HID))
G.log("BLOUSE DONE tris %d time %.0fs" % (G.tri_count(ob), time.time() - T0))
