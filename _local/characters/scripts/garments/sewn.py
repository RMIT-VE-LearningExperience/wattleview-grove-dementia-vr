"""Round 3: flat pattern pieces -> 3D placement around the body -> Blender cloth with sewing springs.
Shared by make_cardigan_sewn.py and make_blouse_sewn.py.

A piece = closed 2D outline (metres, X across, Y up = grain) made of named segments. Each segment is
sampled with a fixed count, so the two sides of a seam always have the same number of points.
Inside: a square grid + constrained Delaunay (mathutils.geometry.delaunay_2d_cdt), joined to quads.
The flat 2D layout is kept as shape key "flat": the cloth uses it as the rest shape (spring rest
lengths = the pattern), and it becomes the UV (KnitUV in metres). The 3D start shape (Basis) is only
the placement around the body. Seams = loose edges (sewing springs, rest length 0), welded after the sim."""
import bpy, bmesh, math
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
import gcommon as G

H = 0.0125          # target edge length (m)


# ----------------------------------------------------------------------------- 2D curves
def bez(p0, p1, p2, p3, n=64):
    p0, p1, p2, p3 = (Vector(p) for p in (p0, p1, p2, p3))
    out = []
    for i in range(n + 1):
        t = i / n
        a = 1 - t
        out.append(p0 * a ** 3 + p1 * 3 * a * a * t + p2 * 3 * a * t * t + p3 * t ** 3)
    return out


def line(p0, p1):
    return [Vector(p0), Vector(p1)]


def plen(poly):
    return sum((poly[i + 1] - poly[i]).length for i in range(len(poly) - 1))


def resample(poly, n):
    """n segments -> n+1 points, equal arc length."""
    acc = [0.0]
    for i in range(len(poly) - 1):
        acc.append(acc[-1] + (poly[i + 1] - poly[i]).length)
    tot = acc[-1]
    out = []
    j = 0
    for k in range(n + 1):
        s = tot * k / n
        while j < len(poly) - 2 and acc[j + 1] < s:
            j += 1
        seg = acc[j + 1] - acc[j]
        t = 0.0 if seg < 1e-12 else (s - acc[j]) / seg
        out.append(poly[j].lerp(poly[j + 1], min(1.0, max(0.0, t))))
    return out


def count(poly, h=H):
    return max(2, round(plen(poly) / h))


class Piece:
    def __init__(self, name, segs, counts=None, h=H, mirror=False):
        """segs: list of (seg_name, polyline) in CCW order, end of one = start of the next.
        counts: {seg_name: n} to force a sample count (seam partners)."""
        self.name = name
        self.h = h
        self.mirror = mirror
        counts = counts or {}
        self.segs = []
        for sn, poly in segs:
            n = counts.get(sn) or count(poly, h)
            self.segs.append((sn, resample(poly, n)))
        self.n = {sn: len(p) - 1 for sn, p in self.segs}

    def outline(self):
        pts, idx = [], {}
        for sn, p in self.segs:
            start = len(pts)
            pts.extend(p[:-1])
            idx[sn] = list(range(start, start + len(p) - 1)) + [None]      # last = next seg's first
        N = len(pts)
        for sn in idx:
            k = idx[sn]
            k[-1] = (k[-2] + 1) % N
        return pts, idx

    def mesh2d(self):
        """-> verts (2D Vectors), faces (index tuples), seg -> [vertex indices] (with both ends)."""
        pts, idx = self.outline()
        N = len(pts)
        xs = [p.x for p in pts]; ys = [p.y for p in pts]
        h = self.h
        inner = []
        poly2 = [(p.x, p.y) for p in pts]
        y = min(ys) + h * 0.5
        while y < max(ys):
            x = min(xs) + h * 0.5 + (h * 0.5 if int((y - min(ys)) / h) % 2 else 0.0)
            while x < max(xs):
                if inside((x, y), poly2) and min((Vector((x, y)) - p).length for p in pts) > h * 0.6:
                    inner.append(Vector((x, y)))
                x += h
            y += h * 0.866
        verts = pts + inner
        edges = [(i, (i + 1) % N) for i in range(N)]
        out = delaunay_2d_cdt([(v.x, v.y) for v in verts], edges, [list(range(N))], 1, 1e-7, True)
        ov, oe, of, orig_v = out[0], out[1], out[2], out[3]
        # map back: output vert k <- original index
        remap = {}
        for k, olist in enumerate(orig_v):
            for o in olist:
                remap[o] = k
        verts2 = [Vector((v[0], v[1])) for v in ov]
        segv = {sn: [remap[i] for i in k] for sn, k in idx.items()}
        return verts2, [tuple(f) for f in of], segv


def inside(p, poly):
    x, y = p
    c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xi = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xi:
                c = not c
    return c


# ----------------------------------------------------------------------------- body contour (torso placement)
class Contour:
    """Outer envelope of the torso section at height z, in polar form around (0, cy), x >= 0 half
    (mirror for x < 0). theta = 0 front centre (-y), pi/2 side (+x), pi back centre."""
    NT = 61

    def __init__(self, body, L, z0=0.66, z1=1.245, dz=0.01, gap=0.018):
        self.cy = L["cy"]
        self.z0, self.z1, self.dz = z0, z1, dz
        vs = [v.co.copy() for v in body.data.vertices]
        self.tab = []
        z = z0
        last = None
        while z <= z1 + 1e-6:
            sec = [v for v in vs if abs(v.z - z) < 0.006]
            ax = sorted(abs(v.x) for v in sec)
            xlim = None
            if z < L["shoulder_l"].z - 0.07:
                for i in range(len(ax) - 1):
                    if ax[i] > 0.10 and ax[i + 1] - ax[i] > 0.008:
                        xlim = ax[i] + 0.002
                        break
            if xlim is not None and (last is None or z < 1.0 or xlim < last[1] + 0.03):
                last = (z, xlim)
            elif last is not None:      # above the armpit: torso edge widens to the shoulder (no arm)
                t = min(1.0, (z - last[0]) / max(0.01, 1.245 - last[0]))
                xlim = last[1] + (0.185 - last[1]) * t
            else:
                xlim = 0.30
            r = [0.0] * self.NT
            for v in sec:
                if abs(v.x) > xlim:
                    continue
                th = math.atan2(abs(v.x), -(v.y - self.cy))
                k = min(self.NT - 1, max(0, round(th / math.pi * (self.NT - 1))))
                d = math.hypot(v.x, v.y - self.cy)
                r[k] = max(r[k], d)
            # fill gaps, then a running max + mean (envelope, smooth)
            for k in range(self.NT):
                if r[k] == 0:
                    lo = next((r[j] for j in range(k, -1, -1) if r[j] > 0), None)
                    hi = next((r[j] for j in range(k, self.NT) if r[j] > 0), None)
                    r[k] = max(x for x in (lo, hi, 0.05) if x is not None)
            r = [max(r[max(0, k - 1):k + 2]) for k in range(self.NT)]
            r = [sum(r[max(0, k - 2):k + 3]) / len(r[max(0, k - 2):k + 3]) for k in range(self.NT)]
            r = [x + gap for x in r]
            # arc length table
            pts = [self._pt(r[k], k * math.pi / (self.NT - 1), z) for k in range(self.NT)]
            acc = [0.0]
            for k in range(1, self.NT):
                acc.append(acc[-1] + (pts[k] - pts[k - 1]).length)
            self.tab.append((z, r, pts, acc))
            z += dz

    def _pt(self, r, th, z):
        return Vector((r * math.sin(th), self.cy - r * math.cos(th), z))

    def rows2(self, z):
        k = (min(self.z1, max(self.z0, z)) - self.z0) / self.dz
        k0 = min(len(self.tab) - 1, max(0, int(math.floor(k))))
        k1 = min(len(self.tab) - 1, k0 + 1)
        return self.tab[k0], self.tab[k1], min(1.0, max(0.0, k - k0))

    def half_perimeter(self, z):
        a, b, t = self.rows2(z)
        return a[3][-1] * (1 - t) + b[3][-1] * t

    def front_arc(self, z):
        k = (self.NT - 1) // 2
        a, b, t = self.rows2(z)
        return a[3][k] * (1 - t) + b[3][k] * t

    def at_arc(self, z, a):
        """point at arc length a from the front centre (a may run past the side to the back).
        a is given as a fraction of the half perimeter when frac=True."""
        r0, r1, t = self.rows2(z)
        H = self.half_perimeter(z)
        f = a / max(1e-9, H)
        p = self._at(r0, f * r0[3][-1]).lerp(self._at(r1, f * r1[3][-1]), t)
        return Vector((p.x, p.y, z))

    def _at(self, row, a):
        _, r, pts, acc = row
        a = min(acc[-1], max(0.0, a))
        for k in range(1, self.NT):
            if acc[k] >= a:
                t = (a - acc[k - 1]) / max(1e-9, acc[k] - acc[k - 1])
                return pts[k - 1].lerp(pts[k], t)
        return pts[-1].copy()


# ----------------------------------------------------------------------------- arm (sleeve placement)
def arm_smooth(L, s_, s, w=0.05):
    """arm axis with the elbow / wrist kinks rounded (average over +-w)."""
    n = 7
    return sum((G.arm_point(L, s_, s + w * (2 * k / (n - 1) - 1))[0] for k in range(n)), Vector()) / n


def arm_frame(L, s_, s):
    c = arm_smooth(L, s_, s)
    d = (arm_smooth(L, s_, s + 0.02) - arm_smooth(L, s_, s - 0.02)).normalized()
    sign = 1 if s_ == "l" else -1
    ref = Vector((-sign, 0, -1))
    ref = (ref - d * ref.dot(d)).normalized()     # angle 0 = underarm (down + in)
    b = d.cross(ref)
    if b.y > 0:                                    # make +angle go to the FRONT on both arms
        b = -b
    return c, d, ref, b


def arm_radius_table(body, L, s_, s0=-0.04, s1=0.50, ds=0.01):
    S = L[f"shoulder_{s_}"]
    tab = {}
    vs = [v.co for v in body.data.vertices if (v.co.x > 0) == (S.x > 0) and G.classify(v.co, L)[0] in ("arm", "hand")]
    k = 0
    s = s0
    while s <= s1:
        c, d = G.arm_point(L, s_, s)
        best = 0.0
        for v in vs:
            q = v - c
            a = q.dot(d)
            if abs(a) < 0.008:
                rr = (q - d * a).length
                if rr < 0.085:
                    best = max(best, rr)
        tab[k] = best
        k += 1
        s += ds
    return lambda s: tab[min(k - 1, max(0, round((s - s0) / ds)))]


# ----------------------------------------------------------------------------- build + sew + sim
class Garment:
    def __init__(self, name):
        self.name = name
        self.verts3, self.flat, self.faces, self.piece_of = [], [], [], []
        self.segv = {}          # (piece, seg) -> global vertex list
        self.seams = []         # (list a, list b)
        self.offset = 0.0

    def add(self, piece, place):
        """place(Vector2 pattern pt) -> Vector3 start position."""
        v2, f2, segv = piece.mesh2d()
        base = len(self.verts3)
        mn, mx = min(v.x for v in v2), max(v.x for v in v2)
        for v in v2:
            self.verts3.append(place(v))
            fx = (mx - v.x) if piece.mirror else (v.x - mn)
            self.flat.append(Vector((self.offset + fx, 0.0, v.y)))
            self.piece_of.append(piece.name)
        self.offset += (mx - mn) + 0.05
        for f in f2:
            ff = tuple(base + i for i in f)
            self.faces.append(tuple(reversed(ff)) if piece.mirror else ff)
        for sn, lst in segv.items():
            self.segv[(piece.name, sn)] = [base + i for i in lst]
        self.flat_uv_mirror = getattr(self, "flat_uv_mirror", {})
        return segv

    def sew(self, a, b, reverse_b=False):
        la, lb = self.segv[a], self.segv[b]
        if reverse_b:
            lb = list(reversed(lb))
        assert len(la) == len(lb), (a, b, len(la), len(lb))
        self.seams.append((la, lb))

    def sew_lists(self, la, lb):
        assert len(la) == len(lb), (len(la), len(lb))
        self.seams.append((la, lb))

    def build(self):
        bm = bmesh.new()
        vv = [bm.verts.new(p) for p in self.flat]          # quads are judged in the flat pattern
        bm.verts.ensure_lookup_table()
        for f in self.faces:
            try:
                bm.faces.new([vv[i] for i in f])
            except ValueError:
                pass
        # quads where possible (clean topology for Unreal), cloth works on both
        bmesh.ops.join_triangles(bm, faces=list(bm.faces), angle_face_threshold=math.radians(180),
                                 angle_shape_threshold=math.radians(50))
        for v, p in zip(vv, self.verts3):
            v.co = p
        sewn = set()
        for la, lb in self.seams:
            for i, j in zip(la, lb):
                if i != j and (i, j) not in sewn:
                    try:
                        bm.edges.new((vv[i], vv[j]))
                    except ValueError:
                        pass
                    sewn.add((i, j))
        ob = G.bm_to_object(bm, self.name)
        bm.free()
        ob.shape_key_add(name="Basis")
        k = ob.shape_key_add(name="flat")
        for i, p in enumerate(self.flat):
            k.data[i].co = p
        k.value = 0.0
        # piece id per vertex (for UV / labels later)
        names = sorted(set(self.piece_of))
        at = ob.data.attributes.new("piece", 'INT', 'POINT')
        for i, n in enumerate(self.piece_of):
            at.data[i].value = names.index(n)
        self.piece_names = names
        self.ob = ob
        return ob

    def push_out(self, body, clear=0.014):
        """Move start positions that are inside / too close to the body outwards."""
        bvh = G.bvh_of(body)
        me = self.ob.data
        n = 0
        for v in me.vertices:
            loc, nrm, idx, d = bvh.find_nearest(v.co)
            if loc is None:
                continue
            q = v.co - loc
            s = q.dot(nrm)
            if s < clear:
                v.co = loc + nrm * clear
                n += 1
        kb = me.shape_keys.key_blocks["Basis"]
        for i, v in enumerate(me.vertices):
            kb.data[i].co = v.co
        G.log(self.name, "start shape: pushed out %d verts" % n)

    def simulate(self, colliders, frames=90, pin=None, mass=0.15, tension=15.0, compression=None, shear=5.0, bending=0.3,
                 quality=10, self_col=True, sew_force=6.0, grav_on=(25, 45), thickness=0.005):
        ob = self.ob
        if pin:
            g = ob.vertex_groups.new(name="pin")
            for i, w in pin.items():
                if w > 0:
                    g.add([i], min(1.0, w), 'REPLACE')
        for c, th in colliders:
            c.modifiers.new("Collision", 'COLLISION')
            c.collision.thickness_outer = th
            c.collision.cloth_friction = 5.0
            c.collision.damping = 0.6
        m = ob.modifiers.new("Cloth", 'CLOTH')
        s = m.settings
        s.quality = quality
        s.mass = mass
        s.tension_stiffness = tension
        s.compression_stiffness = tension if compression is None else compression
        s.shear_stiffness = shear
        s.bending_stiffness = bending
        s.air_damping = 1.0
        s.rest_shape_key = ob.data.shape_keys.key_blocks["flat"]
        s.use_sewing_springs = True
        s.sewing_force_max = sew_force
        if pin:
            s.vertex_group_mass = "pin"
            s.pin_stiffness = 3.0
        cs = m.collision_settings
        cs.use_collision = True
        cs.distance_min = thickness
        cs.collision_quality = 4
        cs.use_self_collision = self_col
        cs.self_distance_min = 0.003
        cs.self_friction = 5.0
        # sewing first (no gravity), then let it hang
        sc = bpy.context.scene
        sc.use_gravity = True
        for f, gz in ((1, 0.0), (grav_on[0], 0.0), (grav_on[1], -9.81)):
            sc.gravity = (0.0, 0.0, gz)
            sc.keyframe_insert("gravity", frame=f)
        sc.frame_start = 1
        sc.frame_end = frames
        m.point_cache.frame_start = 1
        m.point_cache.frame_end = frames
        import time
        t0 = time.time()
        for f in range(1, frames + 1):
            sc.frame_set(f)
            if f % 10 == 0:
                G.log(ob.name, "frame %d  %.0fs" % (f, time.time() - t0))
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
        flat = [kd.co.copy() for kd in ob.data.shape_keys.key_blocks["flat"].data]
        ob.modifiers.clear()
        ob.shape_key_clear()
        old = ob.data
        ob.data = me
        bpy.data.meshes.remove(old)
        for g in list(ob.vertex_groups):
            ob.vertex_groups.remove(g)
        for c, _ in colliders:
            for mm in list(c.modifiers):
                if mm.type == 'COLLISION':
                    c.modifiers.remove(mm)
        sc.frame_set(1)
        self.flat_after = flat
        G.log(ob.name, "cloth %d frames %.0fs" % (frames, time.time() - t0))

    def seam_gap(self):
        me = self.ob.data
        gaps = [(me.vertices[i].co - me.vertices[j].co).length for la, lb in self.seams for i, j in zip(la, lb)]
        return max(gaps), sum(gaps) / len(gaps)

    def weld(self):
        """Close every seam: both sides to the midpoint, merge, drop the sewing edges.
        Writes UV 'KnitUV' from the flat pattern first (per face corner, so seams stay seams)."""
        ob = self.ob
        me = ob.data
        flat = self.flat_after
        uv = me.uv_layers.new(name="KnitUV")
        for p in me.polygons:
            for li in p.loop_indices:
                f = flat[me.loops[li].vertex_index]
                uv.data[li].uv = (f.x, f.z)
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        sl = bm.verts.layers.int.new("seamv")
        for la, lb in self.seams:
            for i in la + lb:
                bm.verts[i][sl] = 1
        # flat-mirrored pieces have their KnitUV x flipped: fine for knit / weave
        for e in [e for e in bm.edges if not e.link_faces]:
            bm.edges.remove(e)
        tm = {}
        for la, lb in self.seams:
            for i, j in zip(la, lb):
                if i == j:
                    continue
                a, b = bm.verts[i], bm.verts[j]
                ra = tm.get(a, a)
                mid = (a.co + b.co) / 2
                ra.co = mid
                if b not in tm and b is not ra:
                    tm[b] = ra
        # resolve chains
        def root(v):
            while v in tm:
                v = tm[v]
            return v
        tm = {k: root(k) for k in tm if root(k) is not k}
        bmesh.ops.weld_verts(bm, targetmap=tm)
        bm.to_mesh(me)
        bm.free()
        G.log(ob.name, "welded %d seam verts" % len(tm))
