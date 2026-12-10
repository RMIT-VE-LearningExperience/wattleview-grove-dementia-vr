"""v9 garments: collision body + foundation proxy, ease envelopes (slice hulls + hang), voxel union,
quadriflow quads, clean cuts, Blender cloth drape. Units: metres. Front = -Y, her left = +X, up = +Z."""
import bpy, bmesh, math, os, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import v8common as C
import v8shape as S
from v8shape import TRUNK, ARM, LEG
from v8common import log

NAZ = 160
DISK = np.stack([np.sin(np.linspace(0, 2 * np.pi, 24, endpoint=False)),
                 -np.cos(np.linspace(0, 2 * np.pi, 24, endpoint=False))], 1)


def hull_of(pts):
    if len(pts) < 3:
        return None
    return S.hull2d(pts)


def minkowski(H, d):
    """Exact outward offset of a convex polygon by d (hull of the polygon plus a disk)."""
    if d <= 0:
        return H
    return S.hull2d((H[:, None, :] + d * DISK[None, :, :]).reshape(-1, 2))


def contract(H, c, s):
    return c + (H - c) * np.maximum(0.0, 1.0 - s / np.maximum(np.linalg.norm(H - c, axis=1), 1e-6))[:, None]


def rings_from_hulls(hulls, zs, naz=NAZ, smooth_c=6, smooth_r=2):
    """Sample each hull along naz azimuths around its own (z-smoothed) centroid -> (nz, naz, 3) points."""
    cen = np.array([h.mean(0) for h in hulls])
    for _ in range(smooth_c):
        cen[1:-1] = 0.25 * cen[:-2] + 0.5 * cen[1:-1] + 0.25 * cen[2:]
    az = np.linspace(-np.pi, np.pi, naz, endpoint=False)
    R = np.array([S.hull_radius(h, c, az) for h, c in zip(hulls, cen)])
    for _ in range(smooth_r):
        R[1:-1] = np.maximum(R[1:-1], 0.25 * R[:-2] + 0.5 * R[1:-1] + 0.25 * R[2:])
    X = cen[:, None, 0] + R * np.sin(az)[None]
    Y = cen[:, None, 1] - R * np.cos(az)[None]
    Z = np.repeat(np.asarray(zs)[:, None], naz, 1)
    return np.stack([X, Y, Z], 2)


def tube_mesh(rings, cap_lo=True, cap_hi=True):
    """Rings (n, m, 3) -> verts, quad faces (closed tube with fan caps)."""
    n, m, _ = rings.shape
    V = rings.reshape(-1, 3).tolist()
    Fc = []
    for i in range(n - 1):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            Fc.append((a, b, b + m, a + m))
    if cap_lo:
        V.append(rings[0].mean(0).tolist()); c = len(V) - 1
        for j in range(m):
            Fc.append((c, (j + 1) % m, j))
    if cap_hi:
        V.append(rings[-1].mean(0).tolist()); c = len(V) - 1
        base = (n - 1) * m
        for j in range(m):
            Fc.append((c, base + j, base + (j + 1) % m))
    return V, Fc


def orient_tube(V, Fc):
    bm = bmesh.new()
    for v in V:
        bm.verts.new(v)
    bm.verts.ensure_lookup_table()
    for f in Fc:
        try:
            bm.faces.new([bm.verts[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


# ----------------------------------------------------------------------------- collision body
def trunk_mask(F, xmax=0.24):
    """Trunk + legs, without the arms and without stray hand verts that carry no arm label."""
    return (F.lab != ARM) & (np.abs(F.P[:, 0]) < xmax)


def foundation_proxy(F, L):
    """Foundation garment proxy: one supported bust form (slice hulls of the trunk, bridged between the breasts,
    under-bust crease filled with a 50 deg slope), plus a seat/crotch bridge (slice hulls of trunk + legs from
    2 cm under the crotch to the hip). Separate collision-only object."""
    P, lab = F.P, F.lab
    nonarm = trunk_mask(F)
    out = []
    # bust form
    z_hi = L["bust_z"] + 0.085
    z_lo = L["bust_z"] - 0.15
    zs = np.arange(z_hi, z_lo, -0.004)
    hulls, prev = [], None
    for z in zs:
        m = nonarm & (np.abs(P[:, 2] - z) < 0.004) & (F.orig >= 0)
        pts = P[m][:, :2]
        H = hull_of(pts)
        if prev is not None:
            c = prev.mean(0)
            Hc = contract(prev, c, 1.2 * 0.004)          # under-bust: falls at most 1.2 per unit drop (~50 deg)
            # only the front half takes the slope fill (the back follows the body)
            Hc = Hc[Hc[:, 1] < c[1]]
            H = S.hull2d(np.concatenate([H, Hc])) if H is not None else Hc
        H = minkowski(H, 0.0015)
        hulls.append(H); prev = H
    rings = rings_from_hulls(hulls, zs)
    out.append(rings)
    # seat / crotch bridge
    zs2 = np.arange(L["hip_z"] + 0.03, L["crotch_z"] - 0.025, -0.004)
    hulls = []
    for z in zs2:
        m = nonarm & (np.abs(P[:, 2] - z) < 0.004)
        H = hull_of(P[m][:, :2])
        hulls.append(minkowski(H, 0.0015))
    out.append(rings_from_hulls(hulls, zs2))
    obs = []
    for k, R in enumerate(out):
        V, Fc = tube_mesh(R, cap_lo=True, cap_hi=True)
        bm = orient_tube(V, Fc)
        me = bpy.data.meshes.new("Proxy%d" % k); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("FoundationProxy%d" % k, me); bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    log("foundation proxy: bust form z %.1f..%.1f, seat bridge z %.1f..%.1f" % (z_lo * 100, z_hi * 100, zs2[-1] * 100, zs2[0] * 100))
    return obs


def collision_points(F, proxies):
    P = [F.P]
    for o in proxies:
        P.append(np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]))
    return np.concatenate(P)


def col_tree(F, proxies, extra=()):
    """BVH of body + proxies (+ extra objects): the rest-pose collision surface for the checks."""
    V, T, off = list(map(tuple, F.P)), [tuple(t) for t in F.tris], len(F.P)
    for o in list(proxies) + list(extra):
        me = o.data; me.calc_loop_triangles()
        V += [tuple((o.matrix_world @ v.co)) for v in me.vertices]
        T += [tuple(off + i for i in t.vertices) for t in me.loop_triangles]
        off += len(me.vertices)
    return BVHTree.FromPolygons(V, T)


# ----------------------------------------------------------------------------- envelopes
def torso_hulls(F, L, proxies, z_top, z_bot, dfun, hang=0.25, hang_from=None, dz=0.005):
    """Slice hulls of trunk (body + proxy) from z_top down to z_bot; below `hang_from` each slice also holds the
    slice above contracted by hang*dz (the cloth falls nearly straight from the bust and the shoulder blades)."""
    P = collision_points(F, proxies)
    m0 = np.concatenate([trunk_mask(F), np.ones(len(P) - len(F.P), bool)])
    zs = np.arange(z_top, z_bot - 1e-6, -dz)
    hulls, prev = [], None
    for z in zs:
        H = hull_of(P[m0 & (np.abs(P[:, 2] - z) < dz * 0.8)][:, :2])
        if H is None:
            H = prev
        if prev is not None and hang_from is not None and z < hang_from:
            Hc = contract(prev, prev.mean(0), hang * dz)
            H = S.hull2d(np.concatenate([H, Hc])) if H is not None else Hc
        prev = H
        hulls.append(H)
    nn = [i for i, h in enumerate(hulls) if h is not None]
    log("torso hulls: %d slices, %d empty" % (len(hulls), len(hulls) - len(nn)))
    for i in range(len(hulls)):
        if hulls[i] is None:
            hulls[i] = hulls[min(nn, key=lambda j: abs(j - i))]
    return zs, hulls


def offset_hulls(hulls, zs, dfun):
    return [minkowski(h, float(dfun(z))) for h, z in zip(hulls, zs)]


def arm_chain(L, s):
    sh, el, wr, mid = (Vector(L[k + "_" + s]) for k in ("sh", "el", "wr", "mid"))
    return sh, el, wr, mid


def sleeve_rings(F, L, s, d_of_t, t_end, t_start=-0.03, step=0.008, naz=48):
    """Rings round the arm axis (shoulder -> elbow -> wrist) at arc length t (m from the shoulder joint).
    Radius = hull of the arm verts in the ring plane + d_of_t(t, t_elbow, t_wrist)."""
    sg = 1 if s == "l" else -1
    sh, el, wr, mid = arm_chain(L, s)
    l1, l2 = (el - sh).length, (wr - el).length
    P = F.P
    armv = (F.lab == ARM) & (np.sign(P[:, 0]) == sg)
    # hand verts are excluded beyond the wrist (the cuff ring must not take the hand)
    A = P[armv]
    rings, ts = [], []
    t = t_start
    prev_u = None
    while t <= t_end + 1e-6:
        if t <= l1:
            o = sh + (el - sh) * (t / l1)
        else:
            o = el + (wr - el).normalized() * (t - l1)
        # direction blends round the elbow over +-5 cm
        d1, d2 = (el - sh).normalized(), (wr - el).normalized()
        w = np.clip((t - (l1 - 0.05)) / 0.10, 0, 1)
        ax = (d1 * (1 - w) + d2 * w).normalized()
        u = (Vector((0, -1, 0)) - ax * ax.dot(Vector((0, -1, 0)))).normalized()   # 'front' of the arm
        v = ax.cross(u)
        rel = A - np.array(o[:])
        h = rel @ np.array(ax[:])
        sel = np.abs(h) < 0.005
        rr = rel[sel]
        q = np.stack([rr @ np.array(v[:]), -(rr @ np.array(u[:]))], 1)     # 2D: x = v, y = -u (front = -y)
        q = q[np.linalg.norm(q, axis=1) < 0.09]
        if len(q) >= 6:
            H = S.hull2d(q)
            H = minkowski(H, float(d_of_t(t, l1, l1 + l2)))
            az = np.linspace(-np.pi, np.pi, naz, endpoint=False)
            c = H.mean(0)
            R = S.hull_radius(H, c, az)
            pts = [o + v * float(c[0] + r * math.sin(a)) + u * float(-(c[1] - r * math.cos(a))) for r, a in zip(R, az)]
            # 2D y = -u component: point = o + v*x - u*y  (y = c1 - r cos)
            pts = [o + v * float(c[0] + r * math.sin(a)) - u * float(c[1] - r * math.cos(a)) for r, a in zip(R, az)]
            rings.append(np.array([p[:] for p in pts])); ts.append(t)
        t += step
    R = np.array(rings)
    # smooth radii along the arm (each ring around its own centre)
    cen = R.mean(1, keepdims=True)
    rel = R - cen
    for _ in range(3):
        rel[1:-1] = 0.25 * rel[:-2] + 0.5 * rel[1:-1] + 0.25 * rel[2:]
    return cen + rel, np.array(ts), l1, l1 + l2


def solid_object(name, parts):
    """Closed tubes -> one object (overlapping), then voxel remesh = union."""
    bm = bmesh.new()
    for V, Fc in parts:
        b2 = orient_tube(V, Fc)
        me = bpy.data.meshes.new("tmp"); b2.to_mesh(me); b2.free()
        bm.from_mesh(me); bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def voxel_union(ob, voxel=0.004, smooth_it=6):
    C.select_only(ob)
    md = ob.modifiers.new("Remesh", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = voxel; md.adaptivity = 0.0
    bpy.ops.object.modifier_apply(modifier=md.name)
    if smooth_it:
        md = ob.modifiers.new("Smooth", 'SMOOTH'); md.factor = 0.5; md.iterations = smooth_it
        bpy.ops.object.modifier_apply(modifier=md.name)
    log("voxel union %s: %d faces" % (ob.name, len(ob.data.polygons)))


def quadify(ob, edge):
    t = time.time()
    area = sum(p.area for p in ob.data.polygons)
    C.select_only(ob)
    bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=True,
                                     preserve_attributes=False, smooth_normals=False, mode='FACES',
                                     target_faces=int(area / edge ** 2), seed=3)
    log("quadriflow %s %.1fs faces %d" % (ob.name, time.time() - t, len(ob.data.polygons)))


def plane_cut(bm, co, no):
    """Delete everything on the +no side of the plane (clean loop: bisect then delete)."""
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')


def boundary_loops(bm):
    bnd = [e for e in bm.edges if e.is_boundary]
    seen, loops = set(), []
    for e in bnd:
        if e in seen:
            continue
        comp, st = [], [e]
        while st:
            x = st.pop()
            if x in seen:
                continue
            seen.add(x); comp.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in seen:
                        st.append(y)
        loops.append(comp)
    return loops


def ordered_loop(edges):
    vs = {}
    for e in edges:
        a, b = e.verts
        vs.setdefault(a, []).append(b); vs.setdefault(b, []).append(a)
    start = next(iter(vs)); order = [start]; prev = None
    while True:
        cur = order[-1]
        nx = [n for n in vs[cur] if n is not prev]
        if not nx or nx[0] is start:
            break
        prev = cur; order.append(nx[0])
        if len(order) > len(vs) + 2:
            break
    return order


def smooth_boundary(bm, it=8, f=0.5):
    """1D smoothing along open loops (the clean cut lines stay smooth after triangle splits)."""
    for _ in range(it):
        nb = {}
        for e in bm.edges:
            if e.is_boundary:
                a, b = e.verts
                nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
        mv = {}
        for v, ns in nb.items():
            if len(ns) != 2:
                continue
            d1 = ns[0].co - v.co; d2 = ns[1].co - v.co
            if d1.length < 1e-7 or d2.length < 1e-7 or d1.normalized().dot(d2.normalized()) > -0.6:
                continue
            mv[v] = (ns[0].co + ns[1].co) * 0.5 - v.co
        for v, d in mv.items():
            v.co += d * f


def dissolve_slivers(bm, min_len=0.004):
    """Collapse very short edges created by the cuts (cleaner quads at the borders)."""
    short = [e for e in bm.edges if e.calc_length() < min_len]
    if short:
        bmesh.ops.collapse(bm, edges=short, uvs=False)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')


# ----------------------------------------------------------------------------- cloth
def add_collider(ob, outer=0.002, friction=5.0):
    if not any(m.type == 'COLLISION' for m in ob.modifiers):
        ob.modifiers.new("Collision", 'COLLISION')
    c = ob.collision
    c.thickness_outer = outer
    c.thickness_inner = 0.01
    c.cloth_friction = friction
    c.damping = 0.6
    c.use_culling = False


def remove_collider(ob):
    for m in [m for m in ob.modifiers if m.type == 'COLLISION']:
        ob.modifiers.remove(m)


def set_group(ob, name, w):
    vg = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
    for i in np.nonzero(w > 0)[0]:
        vg.add([int(i)], float(w[i]), 'REPLACE')
    return vg


KIND = {
    # knit: heavier, soft bending, some stretch
    "knit": dict(mass=0.35, tension=8.0, compression=8.0, shear=3.0, bending=0.15, air=2.0, tdamp=4.0),
    # woven blouse: light, stiffer
    "blouse": dict(mass=0.15, tension=30.0, compression=30.0, shear=15.0, bending=0.3, air=2.0, tdamp=5.0),
    # woven trousers: medium, stiffer bend
    "trousers": dict(mass=0.3, tension=35.0, compression=35.0, shear=15.0, bending=1.0, air=2.0, tdamp=5.0),
    # v10 woven trousers: no stretch under its own weight (the v9/v10r1 legs slid 5 cm and pooled)
    "trousers2": dict(mass=0.22, tension=90.0, compression=90.0, shear=40.0, bending=2.0, air=3.0, tdamp=10.0),
}


def simulate(ob, colliders, pin, kind, frames=90, shrink=None, shrink_max=0.0, dist=0.0035, self_dist=0.003,
             quality=10, settle_cm=0.03, log_every=10, pin_stiff=2.0):
    """Cloth drape in the rest pose. pin (0..1) per vertex; shrink (0..1) group scales the rib shrink.
    Returns the settled coordinates (object space) and a log."""
    t0 = time.time()
    sc = bpy.context.scene
    sc.gravity = (0, 0, -9.81)
    sc.unit_settings.scale_length = 1.0
    me = ob.data
    co0 = np.array([v.co[:] for v in me.vertices])
    set_group(ob, "pin", pin)
    for c in colliders:
        add_collider(c)
    md = ob.modifiers.new("Cloth", 'CLOTH')
    cs, cc = md.settings, md.collision_settings
    k = KIND[kind]
    cs.quality = quality
    cs.mass = k["mass"]
    cs.tension_stiffness, cs.compression_stiffness = k["tension"], k["compression"]
    cs.shear_stiffness, cs.bending_stiffness = k["shear"], k["bending"]
    cs.tension_damping = cs.compression_damping = k["tdamp"]
    cs.air_damping = k["air"]
    cs.bending_model = 'ANGULAR'
    cs.vertex_group_mass = "pin"
    cs.pin_stiffness = pin_stiff
    if shrink is not None:
        set_group(ob, "shrink", shrink)
        cs.vertex_group_shrink = "shrink"
        cs.shrink_min = 0.0
        cs.shrink_max = shrink_max
    cc.use_collision = True
    cc.distance_min = dist
    cc.collision_quality = 4
    cc.impulse_clamp = 0.0
    cc.use_self_collision = True
    cc.self_distance_min = self_dist
    cc.self_friction = 5.0
    cc.self_impulse_clamp = 0.0
    md.point_cache.frame_start = 1
    md.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    prev = co0.copy(); moves = []
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f % log_every == 0 or f == frames:
            dg = bpy.context.evaluated_depsgraph_get()
            e = ob.evaluated_get(dg)
            cur = np.array([v.co[:] for v in e.data.vertices])
            mv = float(np.linalg.norm(cur - prev, axis=1).max() * 100)
            moves.append(round(mv, 3)); prev = cur
            log("  sim %s frame %d: max move over last %d frames %.2f cm (%.0fs)" % (ob.name, f, log_every, mv, time.time() - t0))
    dg = bpy.context.evaluated_depsgraph_get()
    co = np.array([v.co[:] for v in ob.evaluated_get(dg).data.vertices])
    ob.modifiers.remove(md)
    sc.frame_set(1)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    for c in colliders:
        remove_collider(c)
    d = np.linalg.norm(co - co0, axis=1)
    info = {"kind": kind, "frames": frames, "verts": len(co), "max_move_per_%d_frames_cm" % log_every: moves,
            "moved_p50_cm": round(float(np.median(d) * 100), 2), "moved_max_cm": round(float(d.max() * 100), 2),
            "seconds": round(time.time() - t0, 1), "settled": moves[-1] < settle_cm * log_every}
    log("sim done %s" % info)
    return info
