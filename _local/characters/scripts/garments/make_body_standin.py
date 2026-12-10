"""Stand-in body for Maria (82, 154 cm, narrow rounded shoulders, full low bust, soft belly,
slight stoop). Replace with the real MetaHuman body export when it exists (see NOTES.md).
Run: blender -b -P make_body_standin.py
Writes garments/Body/Body_Standin_154.blend + .obj + .landmarks.json"""
import bpy, bmesh, math, json, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcommon as G

G.reset_scene()

TORSO = [  # z, half width, front depth, back depth
    (0.66, 0.080, 0.050, 0.060), (0.70, 0.150, 0.080, 0.090), (0.76, 0.180, 0.100, 0.120), (0.82, 0.188, 0.105, 0.125),
    (0.88, 0.175, 0.115, 0.110), (0.94, 0.162, 0.125, 0.100), (1.00, 0.152, 0.120, 0.095),
    (1.06, 0.150, 0.110, 0.100), (1.12, 0.152, 0.100, 0.105), (1.17, 0.148, 0.088, 0.110),
    # round 2: narrow, sloping shoulders of an old woman (neck -> shoulder drop ~5 cm)
    (1.21, 0.122, 0.074, 0.104), (1.245, 0.088, 0.060, 0.080), (1.28, 0.058, 0.050, 0.055)]


def cy(z):
    return -0.3 * (z - 1.05) ** 2 if z > 1.05 else 0.0


def prof(z):
    for k in range(len(TORSO) - 1):
        a, b = TORSO[k], TORSO[k + 1]
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            t = t * t * (3 - 2 * t)
            return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]
    return list(TORSO[-1][1:])


def g(x, z, cx, cz, sx, sz_up, sz_dn):
    sz = sz_up if z > cz else sz_dn
    return math.exp(-((x - cx) ** 2 / (2 * sx * sx) + (z - cz) ** 2 / (2 * sz * sz)))


def torso(bm, seg=64):
    rings = []
    z = TORSO[0][0]
    zs = []
    while z < TORSO[-1][0] - 1e-6:
        zs.append(z); z += 0.01
    zs.append(TORSO[-1][0])
    for z in zs:
        w, f, b = prof(z)
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            sx, sy = math.sin(a), -math.cos(a)        # a=0 -> front (-Y)
            d = f if sy < 0 else b
            p = 2.6
            x = w * math.copysign(abs(sx) ** (2 / p), sx)
            y = d * math.copysign(abs(sy) ** (2 / p), sy)
            fr = max(0.0, -sy)
            bk = max(0.0, sy)
            # soft-tissue masses: full low bust, soft belly, buttocks, rounded upper back
            bump = fr * (0.058 * (g(x, z, 0.085, 1.095, 0.048, 0.05, 0.035) + g(x, z, -0.085, 1.095, 0.048, 0.05, 0.035))
                         + 0.032 * g(x, z, 0.0, 0.925, 0.10, 0.06, 0.05))
            bump_b = bk * (0.03 * (g(x, z, 0.08, 0.775, 0.06, 0.05, 0.04) + g(x, z, -0.08, 0.775, 0.06, 0.05, 0.04))
                           + 0.022 * g(x, z, 0.0, 1.17, 0.12, 0.05, 0.06))
            y += -bump + bump_b
            ring.append(bm.verts.new((x, cy(z) + y, z)))
        rings.append(ring)
    for r in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def ellipsoid(bm, c, r, seg=24, rings=14):
    m = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in m["verts"]:
        v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))


def tube(bm, pts, radii, seg=20):
    """pts: list of Vector, radii: list of (rx, ry) per point; rx is across the 'side' axis."""
    rings = []
    for k, (p, (rx, ry)) in enumerate(zip(pts, radii)):
        if k == 0:
            d = (pts[1] - pts[0]).normalized()
        elif k == len(pts) - 1:
            d = (pts[-1] - pts[-2]).normalized()
        else:
            d = (pts[k + 1] - pts[k - 1]).normalized()
        ref = Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))
        u = d.cross(ref).normalized()
        w = d.cross(u).normalized()
        ring = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ring.append(bm.verts.new(p + u * math.cos(a) * ry + w * math.sin(a) * rx))
        rings.append(ring)
    for r in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg
            bm.faces.new((rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for p, (rx, ry) in ((pts[0], radii[0]), (pts[-1], radii[-1])):
        ellipsoid(bm, p, (min(rx, ry),) * 3, 16, 10)


def lerp(a, b, t):
    return a + (b - a) * t


def chain(points, radii, n=8):
    P, R = [], []
    for k in range(len(points) - 1):
        for i in range(n):
            t = i / n
            P.append(points[k].lerp(points[k + 1], t))
            R.append((lerp(radii[k][0], radii[k + 1][0], t), lerp(radii[k][1], radii[k + 1][1], t)))
    P.append(points[-1]); R.append(radii[-1])
    return P, R


L = {}
bm = bmesh.new()
torso(bm)
for s in (1, -1):
    # rounded narrow shoulder cap (deltoid) + upper back rounding
    ellipsoid(bm, (s * 0.143, cy(1.18) + 0.006, 1.178), (0.040, 0.047, 0.038))
    # arm (A-pose)
    S, E, W = Vector((s * 0.150, 0.004, 1.195)), Vector((s * 0.338, 0.01, 0.99)), Vector((s * 0.493, -0.018, 0.816))
    H = W + (W - E).normalized() * 0.17
    P, R = chain([S, E, E.lerp(W, 0.25), W], [(0.044, 0.046), (0.036, 0.036), (0.040, 0.037), (0.026, 0.019)])
    tube(bm, P, R)
    # mitten hand: palm + fingers block
    P, R = chain([W, W.lerp(H, 0.45), H], [(0.026, 0.019), (0.042, 0.014), (0.03, 0.011)], 5)
    tube(bm, P, R)
    side = "l" if s > 0 else "r"
    L[f"shoulder_{side}"], L[f"elbow_{side}"], L[f"wrist_{side}"], L[f"hand_end_{side}"] = S, E, W, H
    # leg
    Hp, K, A = Vector((s * 0.095, 0.0, 0.78)), Vector((s * 0.095, -0.01, 0.43)), Vector((s * 0.09, 0.01, 0.075))
    P, R = chain([Hp, Hp.lerp(K, 0.4), K, K.lerp(A, 0.35), A],
                 [(0.095, 0.095), (0.075, 0.072), (0.052, 0.050), (0.050, 0.048), (0.032, 0.030)])
    tube(bm, P, R)
    # foot
    ellipsoid(bm, (s * 0.092, -0.05, 0.04), (0.04, 0.115, 0.04))
    L[f"hip_{side}"], L[f"knee_{side}"], L[f"ankle_{side}"] = Hp, K, A
# neck + head
P, R = chain([Vector((0, -0.015, 1.265)), Vector((0, -0.045, 1.35))], [(0.052, 0.050), (0.048, 0.046)], 4)
tube(bm, P, R)
ellipsoid(bm, (0, -0.06, 1.43), (0.072, 0.092, 0.108))
L["neck_base"] = Vector((0, -0.015, 1.265))
L["neck_top"] = Vector((0, -0.045, 1.35))
L["crotch_z"] = 0.705
L["cy"] = 0.0

ob = G.bm_to_object(bm, "Body")
bm.free()
G.voxel_remesh(ob, 0.005)
G.smooth_mod(ob, 0.5, 20)
G.shade_smooth(ob)
log_h = max(v.co.z for v in ob.data.vertices)
G.log("body height %.3f verts %d" % (log_h, len(ob.data.vertices)))
mat = bpy.data.materials.new("M_BodyStandin")
mat.use_nodes = True
mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.55, 0.42, 0.36, 1)
mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.6
ob.data.materials.append(mat)

base = os.path.join(G.BODY_DIR, "Body_Standin_154")
with open(base + ".landmarks.json", "w") as f:
    json.dump({k: (list(v) if isinstance(v, Vector) else v) for k, v in L.items()}, f, indent=1)
G.select_only(ob)
bpy.ops.wm.obj_export(filepath=base + ".obj", export_selected_objects=True, export_materials=False,
                      forward_axis='NEGATIVE_Y', up_axis='Z')
bpy.ops.wm.save_as_mainfile(filepath=base + ".blend", compress=True)
G.log("saved", base)
