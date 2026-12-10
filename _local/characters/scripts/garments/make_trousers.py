"""(a) Maria: dark straight elastic-waist trousers.
Run: blender -b -P make_trousers.py -- [--body PATH]"""
import bpy, bmesh, math, os, sys, time
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

T0 = time.time()
A = G.args()
G.reset_scene()
body, L = G.load_body(A.get("body"))
WAIST = L["waist_z"] + 0.025
# round 2: full length. Hem plane slopes: rests on the top of the slipper at the front, lower at the heel.
HEM0 = L["ankle_l"].z - 0.007
AY = (L["ankle_l"].y + L["ankle_r"].y) / 2
HEM_SLOPE = 0.30


def hem_z(y):
    return HEM0 - HEM_SLOPE * (y - AY)


HEM = HEM0
CROTCH = L["crotch_z"]
CY = L["cy"]


def leg_axis(co, s_):
    pts = [L[f"hip_{s_}"], L[f"knee_{s_}"], L[f"ankle_{s_}"]]
    best = None
    for a, b in zip(pts, pts[1:]):
        d, t = G.seg(co, a, b)
        if best is None or d < best[0]:
            tc = min(1, max(0, t))
            best = (d, a + (b - a) * tc)
    return best


def r_target(z):
    """straight leg: width held from knee to hem, slight taper."""
    # round 2: narrower straight leg (hem circumference ~42 cm), still a little loose
    zk = L["knee_l"].z + 0.17
    if z > zk:
        return 0.0
    t = (zk - z) / (zk - HEM)
    return 0.074 + (0.066 - 0.074) * min(1, t)


def crotch_fill(co):
    # only between the legs (inner thighs / crotch), not on the belly or seat
    dy = abs(co.y - CY)
    if abs(co.x) < 0.10 and CROTCH - 0.09 < co.z < CROTCH + 0.04 and dy < 0.06:
        return 0.022 * (1 - abs(co.x) / 0.10) * (1 - dy / 0.06)
    return 0.0


def ease(co, part):
    if part[0] == "leg":
        s_ = part[1]
        d, _ = leg_axis(co, s_)
        e = 0.016 if co.z > CROTCH - 0.12 else 0.02
        return max(e, r_target(co.z) - d) + crotch_fill(co)
    if part[0] == "torso":
        return crotch_fill(co) + 0.013 if co.z < L["hip_z"] + 0.05 else 0.011
    return 0.01


shell = G.build_shell(body, L, ease, voxel=0.011, name="Maria_Trousers")


def keep(c, part):
    if part[0] in ("arm", "hand", "head", "neck"):
        return False
    if c.z >= WAIST or c.z <= hem_z(c.y):
        return False
    if part[0] == "leg" and c.z < L["knee_l"].z:
        d, _ = leg_axis(c, part[1])
        if d > r_target(c.z) + 0.03:          # no shell over the foot
            return False
    return True


G.cut(shell, L, keep)


def snap(co):
    if co.z > (WAIST + CROTCH) / 2:
        return Vector((co.x, co.y, WAIST))
    if co.z < 0.3:
        return Vector((co.x, co.y, hem_z(co.y)))
    return None


G.relax_boundary(shell, snap, iters=8)

# ---- cloth: waist pinned, elastic gather (shrink) just below the band, legs drape
me = shell.data
pin, shr = {}, {}
for v in me.vertices:
    z = v.co.z
    pin[v.index] = max(0.0, min(1.0, (z - (WAIST - 0.05)) / 0.03))
    shr[v.index] = max(0.0, min(1.0, (z - (WAIST - 0.08)) / 0.05))
G.cloth_sim(shell, [(body, 0.004)], frames=26, pin=pin, shrink=shr, shrink_val=0.10,
            mass=0.12, tension=15, bending=0.6, thickness=0.004, quality=6)
G.smooth_mod(shell, 0.4, 4)     # removes collision pinches, keeps the drape folds
G.relax_boundary(shell, snap, iters=3)
G.log("trouser hem min z %.3f (ankle %.3f)" % (min(v.co.z for v in shell.data.vertices), L["ankle_l"].z))

# ---- bands: elastic waistband with gathers + rolled top, turned-up hem
bm = bmesh.new()
bm.from_mesh(shell.data)
band = bm.faces.layers.float.new("band")
loops = G.boundary_loops(bm)
loops.sort(key=lambda lp: -sum(v.co.z for v in lp) / len(lp))
waist = loops[0]
per = sum((waist[i].co - waist[i - 1].co).length for i in range(len(waist)))
ngath = round(per / 0.013)
dirs = G.outward_dirs(bm, waist)
up = Vector((0, 0, 1))


def wb_rows(i, co):
    rad = Vector((co.x, co.y - CY, 0)).normalized()
    a = math.atan2(co.x, -(co.y - CY))
    g = math.sin(a * ngath) * 0.0016
    out = []
    for k in range(1, 6):
        out.append(co + up * (0.034 * k / 5) - rad * 0.004 * (k / 5) + rad * g * math.sin(math.pi * k / 5.5))
    top = co + up * 0.036 - rad * 0.004
    out.append(top + up * 0.0025 - rad * 0.003)
    out.append(top - rad * 0.006)
    out.append(top - rad * 0.006 - up * 0.012)
    return out


G.extrude_rows(bm, waist, wb_rows, closed=True, tag_layer=band, tag_val=1.0)
for hem in loops[1:3]:
    sx = 1 if sum(v.co.x for v in hem) > 0 else -1
    s_ = "l" if sx > 0 else "r"

    def hem_rows(i, co, s_=s_):
        _, ax = leg_axis(co, s_)
        inward = (ax - co)
        inward.z = 0
        inward.normalize()
        return [co - up * 0.0015 + inward * 0.0012, co + inward * 0.0028, co + inward * 0.003 + up * 0.012]

    G.extrude_rows(bm, hem, hem_rows, closed=True, tag_layer=band, tag_val=2.0)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
tot = sum((f.normal.dot(Vector((f.calc_center_median().x, f.calc_center_median().y - CY, 0)))) for f in bm.faces)
if tot < 0:
    bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(shell.data)
bm.free()
G.shade_smooth(shell)


# ---- UV
def part_fn(c, f):
    if c.z > WAIST + 0.001:
        return "band"
    return "L" if c.x > 0 else "R"


def wrap_fn(label, co):
    if label not in ("L", "R") or co.z > CROTCH - 0.01:
        return None
    s_ = "l" if label == "L" else "r"
    _, ax = leg_axis(co, s_)
    q = co - ax
    sx = 1 if s_ == "l" else -1
    return math.atan2(q.y, q.x * sx)       # wraps at +-pi = inseam


G.mark_seams_and_unwrap(shell, L, part_fn, wrap_fn)


# ---- material: dark brown-black matte twill, elastic gathers, hem stitch
def build(nb):
    u, v = nb.uv("KnitUV")
    x, y, z = nb.position()
    b = nb.attr("band")
    wb = nb.smooth(0.5, 0.6, b)                 # waistband
    hm = nb.smooth(1.5, 1.6, b)                 # hem
    tw = nb.abs(nb.sub(nb.fract(nb.div(nb.add(u, v), 0.0026)), 0.5))
    n1 = nb.noise(u, v, 45.0, 3.0)
    n2 = nb.noise(u, v, 260.0, 2.0)
    gath = nb.mul(nb.mul(nb.add(nb.sin(nb.div(u, 0.0021)), 1.0), 0.5), wb)
    hz = nb.sub(HEM0 + 0.028 + HEM_SLOPE * AY, nb.mul(y, HEM_SLOPE))
    stitch_z = nb.sub(1.0, nb.smooth(0.0, 0.0012, nb.abs(nb.sub(z, hz))))
    h = nb.add(nb.mul(tw, 0.25), nb.mul(n2, 0.35))
    h = nb.add(h, nb.mul(gath, 0.6))
    h = nb.sub(h, nb.mul(stitch_z, 0.8))
    col = nb.rgb_scale(G.srgb("#2b221e"), nb.add(0.80, nb.mul(n1, 0.40)))   # dark brown-black
    col = nb.rgb_scale(col, nb.sub(1.0, nb.mul(stitch_z, 0.25)))
    rough = nb.add(0.80, nb.mul(n1, 0.1))
    return dict(color=col, rough=rough, height=h, height_scale=0.0007, sheen=0.04)


proc = G.proc_material("M_Trousers_proc", build)
shell.data.materials.clear()
shell.data.materials.append(proc)
final = G.bake_maps(shell, proc, "Maria_Trousers", sheen=0.04)
shell.data.materials.clear()
shell.data.materials.append(final)
G.rim_thickness(shell, 0.002)
G.shade_smooth(shell)
bpy.data.objects.remove(body)
blend, fbx = G.export(shell, "Maria_Trousers")
G.write_stats("Maria_Trousers", dict(tris=G.tri_count(shell), seconds=round(time.time() - T0), tex=G.TEX_RES))
G.log("TROUSERS DONE tris %d time %.0fs" % (G.tri_count(shell), time.time() - T0))
