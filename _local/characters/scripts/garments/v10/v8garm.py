"""v8 garments: cardigan, trousers, blouse (under-cardigan part) from the fit body.
Method: copy of the covered body region -> offset -> convex hull envelope per height slice + straight hang ->
outward-only smoothing (bridges hollows) -> clearance clamp -> implicit cuts -> quads -> turned-in rims ->
body weights (nearest point) + corrections -> UV panels at seams."""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import v8shape as S
from v8shape import TRUNK, ARM, LEG
from v8common import log, new_obj, select_only, flat_mat, COL


# ----------------------------------------------------------------------------- shell from a region
def region(F, vmask):
    fm = vmask[F.tris].all(1)
    T = F.tris[fm]
    used = np.unique(T)
    remap = -np.ones(len(F.P), int); remap[used] = np.arange(len(used))
    return used, remap[T]


def boundary_verts(n, tris):
    e = np.sort(np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]]), 1)
    u, c = np.unique(e, axis=0, return_counts=True)
    b = np.zeros(n, bool); b[u[c == 1].ravel()] = True
    edges = u
    return b, edges


def slope_of(az, sf, ss, sb):
    a = np.abs(np.degrees(az))
    return np.interp(a, [0, 40, 90, 140, 180], [sf, sf, ss, sb, sb])


def envelope(Qsrc, src, Qdst, dst, zlo, zhi, z_hang, slopes, dz=0.01, naz=144, center=None, up=None, az_smooth=0):
    """Hull of the src points per z slice, straight hang below z_hang, then push dst points out to it.
    slopes = (front, side, back) allowed inward slope (cm per cm) going down. Returns the centre table."""
    zs = np.arange(zlo, zhi + dz * 0.5, dz)
    I = np.nonzero(src)[0]; Z = Qsrc[I, 2]
    Hs, C = [None] * len(zs), np.full((len(zs), 2), np.nan)
    for k, z in enumerate(zs):
        m = np.abs(Z - z) < dz * 0.8
        if m.sum() < 6:
            continue
        H = S.hull2d(Qsrc[I[m], :2])
        if len(H) < 3:
            continue
        Hs[k] = H; C[k] = H.mean(0)
    ok = ~np.isnan(C[:, 0])
    for j in (0, 1):
        C[:, j] = np.interp(zs, zs[ok], C[ok, j])
        C[:, j] = np.convolve(np.pad(C[:, j], 3, mode='edge'), np.ones(7) / 7, mode='valid')
    if center is not None:
        C[:] = center
    else:
        # the hang must be straight in world space: below z_hang keep the centre of the hang slice
        kh = int(np.clip(round((z_hang - zlo) / dz), 0, len(zs) - 1))
        Ch = C[kh].copy()
        t = np.clip((zs - z_hang) / 0.08, 0, 1)[:, None]      # blend back to the slice centres over 8 cm
        C[:] = Ch * (1 - t) + C * t
    azs = np.linspace(-math.pi, math.pi, naz, endpoint=False)
    R = np.zeros((len(zs), naz))
    for k in range(len(zs)):
        if Hs[k] is not None:
            R[k] = S.hull_radius(Hs[k], C[k], azs)
    sl = slopes(azs) if callable(slopes) else slope_of(azs, *slopes)
    for k in range(len(zs) - 2, -1, -1):
        if zs[k] < z_hang:
            R[k] = np.maximum(R[k], R[k + 1] - sl * dz)
    if up is not None:
        # above the fullest point the cloth also runs up in a straight line (no dip over the upper bust)
        z_up, upsl, z_top = up
        su = upsl(azs) if callable(upsl) else slope_of(azs, *upsl)
        for k in range(1, len(zs)):
            if z_up < zs[k] < z_top:
                R[k] = np.maximum(R[k], R[k - 1] - su * dz)
    # round the corners of the profile (start of the hang, bust apex) outward
    Rs = R.copy()
    for k in range(2, len(zs) - 2):
        Rs[k] = R[k - 2:k + 3].mean(0)
    R = np.maximum(R, Rs)
    if az_smooth:
        # round the slice outlines across the azimuth: no bust point or nipple printed through as a ridge
        w = np.ones(2 * az_smooth + 1) / (2 * az_smooth + 1)
        for k in range(len(zs)):
            if zs[k] < z_hang + 0.06:
                R[k] = np.convolve(np.concatenate([R[k, -az_smooth:], R[k], R[k, :az_smooth]]), w, mode='valid')
    table =(zs, C, R, naz, zlo, dz, np.asarray(dst).copy())
    if _TABLES is not None:
        _TABLES.append(table)
    n = apply_env(table, Qdst)
    log("envelope z %.1f..%.1f moved %d of %d" % (zlo * 100, zhi * 100, n, int(np.sum(dst))))
    return zs, C


_TABLES = None


def apply_env(table, Qdst):
    zs, C, R, naz, zlo, dz, dst = table
    J = np.nonzero(dst)[0]
    q = Qdst[J]
    fk = np.clip((q[:, 2] - zlo) / dz, 0, len(zs) - 1.001)
    k0 = np.floor(fk).astype(int); t = fk - k0
    c = C[k0] * (1 - t)[:, None] + C[k0 + 1] * t[:, None]
    v = q[:, :2] - c
    r = np.linalg.norm(v, axis=1)
    az = np.arctan2(v[:, 0], -v[:, 1])
    fa = (az + math.pi) / (2 * math.pi) * naz
    a0 = np.floor(fa).astype(int) % naz; a1 = (a0 + 1) % naz; ta = fa - np.floor(fa)
    Rt = ((R[k0, a0] * (1 - ta) + R[k0, a1] * ta) * (1 - t) + (R[k0 + 1, a0] * (1 - ta) + R[k0 + 1, a1] * ta) * t)
    mv = Rt > r
    nr = np.where(mv, Rt, r)
    q[:, :2] = c + v / np.maximum(r, 1e-9)[:, None] * nr[:, None]
    Qdst[J] = q
    return int(mv.sum())


def inflate(Q, tris, adj, pin, iters=40, step=0.5):
    for _ in range(iters):
        N = S.vertex_normals(Q, tris)
        M = S.nbr_mean(Q, adj)
        d = np.maximum(((M - Q) * N).sum(1), 0)
        d[pin] = 0
        Q += step * d[:, None] * N


def smooth(Q, adj, pin, iters=3, f=0.4):
    for _ in range(iters):
        M = S.nbr_mean(Q, adj)
        D = M - Q; D[pin] = 0
        Q += f * D


def shape_shell(F, used, T, clear, env_calls, inflate_it=40, smooth_it=4, pin_extra=None, relax_it=40):
    """Offset the region by `clear` (per fit vertex) and apply the envelopes. Returns Q (shell coords)."""
    P0, N0 = F.P[used], F.N[used]  # F.N = vertex_normals of the fit (set in build)
    c = clear[used]
    Q = P0 + N0 * c[:, None]
    global _TABLES
    _TABLES = []
    for call in env_calls:
        call(Q)
    tables, _TABLES = _TABLES, None
    bnd, edges = boundary_verts(len(Q), T)
    adj = S.adjacency(len(Q), edges)
    pin = bnd.copy()
    if pin_extra is not None:
        pin |= pin_extra
    # relax: the radial push piles verts up under the bust and folds the surface; spread them along the
    # surface again while the envelope keeps the hang (push-out only)
    for _ in range(relax_it):
        N = S.vertex_normals(Q, T)
        Dl = S.nbr_mean(Q, adj) - Q
        Dl -= (Dl * N).sum(1)[:, None] * N * 0.85     # mostly tangential: spread, do not shrink
        Dl[pin] = 0
        Q += 0.5 * Dl
        for tb in tables:
            apply_env(tb, Q)
    if relax_it:
        S.clamp_clearance(Q, F.tree, c)
    inflate(Q, T, adj, pin, inflate_it, 0.5)
    S.clamp_clearance(Q, F.tree, c)
    smooth(Q, adj, pin, smooth_it, 0.4)
    inflate(Q, T, adj, pin, inflate_it // 2, 0.5)
    n = S.clamp_clearance(Q, F.tree, c)
    log("shell verts %d tris %d clamped %d" % (len(Q), len(T), n))
    return Q


def to_bmesh(Q, T):
    bm = bmesh.new()
    vs = [bm.verts.new(q) for q in Q]
    for t in T:
        try:
            bm.faces.new((vs[t[0]], vs[t[1]], vs[t[2]]))
        except ValueError:
            pass
    bm.verts.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def quads(bm):
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(40),
                             angle_shape_threshold=math.radians(40), cmp_seam=False, cmp_sharp=False,
                             cmp_uvs=False, cmp_vcols=False, cmp_materials=False)


def orient_out(bm, tree):
    s = 0.0
    for f in bm.faces:
        c = f.calc_center_median()
        loc, n, i, d = tree.find_nearest(c, 0.3)
        if loc is not None:
            s += f.normal.dot(c - loc)
    if s < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.normal_update()


def add_rim(bm, width=0.004, depth=0.0012):
    """Turned-in rim on every open edge: fold of `depth` into the cloth, then a strip of `width` on the inside."""
    # first straighten the cut edges: 1D smoothing along each open loop, corners (sharp turns) kept
    for _ in range(6):
        nb = {}
        for e in bm.edges:
            if e.is_boundary:
                a, b = e.verts
                nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
        mv = {}
        for v, ns in nb.items():
            if len(ns) != 2:
                continue
            d1 = (ns[0].co - v.co); d2 = (ns[1].co - v.co)
            if d1.length < 1e-6 or d2.length < 1e-6 or d1.normalized().dot(d2.normalized()) > -0.5:
                continue   # a corner (V point, slit end): keep it
            mv[v] = (ns[0].co + ns[1].co) * 0.5 - v.co
        for v, d in mv.items():
            v.co += d * 0.5
    bm.normal_update()
    bnd = [e for e in bm.edges if e.is_boundary]
    tan, nor = {}, {}
    for e in bnd:
        f = e.link_faces[0]
        mid = (e.verts[0].co + e.verts[1].co) / 2
        t = f.calc_center_median() - mid
        ed = (e.verts[1].co - e.verts[0].co).normalized()
        t = (t - ed * t.dot(ed)).normalized()
        for v in e.verts:
            tan[v] = tan.get(v, Vector()) + t
            nor[v] = nor.get(v, Vector()) + f.normal
    v1, v2 = {}, {}
    for v in tan:
        n = nor[v].normalized(); t = tan[v].normalized()
        a = bm.verts.new(v.co - n * depth); b = bm.verts.new(v.co - n * depth + t * width)
        v1[v], v2[v] = a, b
    rim = []
    lay = bm.faces.layers.int.get("rim") or bm.faces.layers.int.new("rim")
    for e in bnd:
        a, b = e.verts
        for quad in ((a, b, v1[b], v1[a]), (v1[a], v1[b], v2[b], v2[a])):
            try:
                f = bm.faces.new(quad); f[lay] = 1; rim.append(f)
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    log("rim: %d boundary edges, %d faces" % (len(bnd), len(rim)))
    return set(v1.values()) | set(v2.values())


# ----------------------------------------------------------------------------- weights
class Weights:
    def __init__(self, F, body):
        self.names = [vg.name for vg in body.vertex_groups]
        for w in F.W:
            for g in w:
                if g not in self.names:
                    self.names.append(g)
        self.gi = {n: i for i, n in enumerate(self.names)}
        self.WF = np.zeros((len(F.W), len(self.names)), np.float32)
        for i, w in enumerate(F.W):
            for g, x in w.items():
                self.WF[i, self.gi[g]] = x
        self.fam = np.array([S.fam(n) for n in self.names])

    def transfer(self, Q, T, used, pts):
        tree = S.tri_tree(Q, T)
        out = np.zeros((len(pts), len(self.names)), np.float32)
        for k, p in enumerate(pts):
            loc, n, fi, d = tree.find_nearest(Vector(p), 1.0)
            a, b, c = (Vector(Q[i]) for i in T[fi])
            w = barycentric(loc, a, b, c)
            out[k] = sum(w[j] * self.WF[used[T[fi][j]]] for j in range(3))
        return out

    def cols(self, pred):
        return np.array([pred(n) for n in self.names])

    def finish(self, W, adj, smooth_it=4, pin=None):
        for _ in range(smooth_it):
            W = 0.5 * W + 0.5 * S.nbr_mean(W, adj)
        W[W < 0.01] = 0
        if W.shape[1] > 8:
            idx = np.argpartition(-W, 8, axis=1)[:, 8:]
            np.put_along_axis(W, idx, 0, axis=1)
        s = W.sum(1, keepdims=True)
        W = W / np.maximum(s, 1e-9)
        return W

    def apply(self, ob, W):
        for j in np.nonzero(W.max(0) > 0)[0]:
            vg = ob.vertex_groups.new(name=self.names[j])
            for i in np.nonzero(W[:, j] > 0)[0]:
                vg.add([int(i)], float(W[i, j]), 'REPLACE')


def barycentric(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0.dot(v0), v0.dot(v1), v1.dot(v1), v2.dot(v0), v2.dot(v1)
    den = d00 * d11 - d01 * d01
    if abs(den) < 1e-18:
        return (1.0, 0.0, 0.0)
    v = (d11 * d20 - d01 * d21) / den; w = (d00 * d21 - d01 * d20) / den
    u = 1 - v - w
    x = np.clip([u, v, w], 0, 1); x = x / x.sum()
    return tuple(x)


def move_weight(W, src_cols, dst_col, rows, keep=0.0):
    """Move (1-keep) of the weight in src_cols to dst_col on the given rows."""
    m = W[np.ix_(rows, src_cols)].sum(1) * (1 - keep)
    W[np.ix_(rows, src_cols)] *= keep
    W[rows, dst_col] += m


# ----------------------------------------------------------------------------- mesh object from bmesh
def bm_arrays(bm):
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    P = np.array([v.co[:] for v in bm.verts])
    E = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
    return P, E


def make_object(name, bm, arm, mats):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    ob.parent = arm
    am = ob.modifiers.new("Armature", 'ARMATURE'); am.object = arm
    for p in me.polygons:
        p.use_smooth = True
    return ob


# ----------------------------------------------------------------------------- UV
def uv_panels(ob, panel_of_face, extra_seam, up_of_face_vert):
    """Seams between panels (+ extra_seam(edge) predicate), unwrap, grain (up) -> +V, even texel density, pack."""
    me = ob.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    rl = bm.faces.layers.int.get("rim")
    # turned-in rims: their own islands (a fold flattened inside a panel tears the unwrap)
    pid = [(100 + panel_of_face(f, bm)) if (rl is not None and f[rl] == 1) else panel_of_face(f, bm) for f in bm.faces]
    for f, p in zip(bm.faces, pid):
        f.index = f.index
    ns = 0
    for e in bm.edges:
        lf = e.link_faces
        s = len(lf) == 2 and (pid[lf[0].index] != pid[lf[1].index] or extra_seam(e, pid[lf[0].index]))
        e.seam = bool(s); ns += s
    bm.to_mesh(me); bm.free()
    select_only(ob)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')
    # grain: rotate every island so the "up" scalar increases along +V
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    isl, seen = [], set()
    for f in bm.faces:
        if f in seen:
            continue
        st, comp = [f], []
        while st:
            x = st.pop()
            if x in seen:
                continue
            seen.add(x); comp.append(x)
            for e in x.edges:
                if not e.seam:
                    for g in e.link_faces:
                        if g not in seen:
                            st.append(g)
        isl.append(comp)
    for comp in isl:
        A, b = [], []
        for f in comp:
            for l in f.loops:
                u, v = l[uvl].uv
                A.append((u, v, 1.0)); b.append(up_of_face_vert(f, l.vert))
        A, b = np.array(A), np.array(b)
        g = np.linalg.lstsq(A, b, rcond=None)[0][:2]
        ang = math.atan2(g[0], g[1])                 # rotate g onto +V
        ca, sa = math.cos(ang), math.sin(ang)
        for f in comp:
            for l in f.loops:
                u, v = l[uvl].uv
                l[uvl].uv = (ca * u - sa * v, sa * u + ca * v)
    bm.to_mesh(me); bm.free()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    try:
        bpy.ops.uv.pack_islands(rotate=False, margin=0.01)
    except TypeError:
        bpy.ops.uv.pack_islands(margin=0.01)
    bpy.ops.object.mode_set(mode='OBJECT')
    st = uv_stretch(ob)
    log("uv %s: panels %d seams %d islands %d stretch %s" % (ob.name, len(set(pid)), ns, len(isl), st))
    return st


def uv_stretch(ob, mat_index=0):
    me = ob.data
    uv = me.uv_layers.active.data
    ratios, aniso, areas = [], [], []
    ra = me.attributes.get("rim")
    rim = [d.value for d in ra.data] if (ra is not None and ra.domain == 'FACE') else None
    for p in me.polygons:
        if p.material_index != mat_index or p.loop_total < 3:
            continue
        if rim is not None and rim[p.index]:
            continue
        li = list(p.loop_indices)
        P = [me.vertices[me.loops[i].vertex_index].co for i in li[:3]]
        U = [uv[i].uv for i in li[:3]]
        e1, e2 = P[1] - P[0], P[2] - P[0]
        a3 = e1.cross(e2).length / 2
        if a3 < 1e-10:
            continue
        x = e1.normalized(); y = e1.cross(e2).cross(e1).normalized()
        M3 = np.array([[e1.dot(x), e2.dot(x)], [e1.dot(y), e2.dot(y)]])
        M2 = np.array([[U[1].x - U[0].x, U[2].x - U[0].x], [U[1].y - U[0].y, U[2].y - U[0].y]])
        try:
            J = M2 @ np.linalg.inv(M3)
        except np.linalg.LinAlgError:
            continue
        s = np.linalg.svd(J, compute_uv=False)
        if s[1] <= 1e-3 * s[0]:      # degenerate (rim slivers): skip
            continue
        ratios.append(math.sqrt(s[0] * s[1])); aniso.append(s[0] / s[1] - 1); areas.append(a3)
    r = np.array(ratios); a = np.array(aniso); w = np.array(areas)
    r = r / np.average(r, weights=w)
    return {"area_dev_p95_pct": round(float(np.percentile(np.abs(r - 1), 95)) * 100, 1),
            "aniso_mean_pct": round(float(np.average(a, weights=w)) * 100, 1),
            "aniso_p95_pct": round(float(np.percentile(a, 95)) * 100, 1)}


# ----------------------------------------------------------------------------- buttons
def add_buttons(bm, tree, centres, radius, height, mat_index=1, segs=12, rings=4):
    for c in centres:
        loc, n, fi, d = tree.find_nearest(Vector(c), 0.1)
        n = n.normalized()
        base = loc + n * 0.0004
        q = n.to_track_quat('Z', 'Y')
        R = q.to_matrix()
        verts = []
        top = bm.verts.new(base + R @ Vector((0, 0, height)))
        ringv = []
        for r in range(1, rings + 1):
            th = (r / rings) * (math.pi / 2)
            row = []
            for s in range(segs):
                ph = 2 * math.pi * s / segs
                p = Vector((radius * math.sin(th) * math.cos(ph), radius * math.sin(th) * math.sin(ph),
                            height * math.cos(th)))
                row.append(bm.verts.new(base + R @ p))
            ringv.append(row)
        bot = bm.verts.new(base)
        fs = []
        for s in range(segs):
            fs.append(bm.faces.new((top, ringv[0][s], ringv[0][(s + 1) % segs])))
        for a, b in zip(ringv[:-1], ringv[1:]):
            for s in range(segs):
                fs.append(bm.faces.new((a[s], b[s], b[(s + 1) % segs], a[(s + 1) % segs])))
        for s in range(segs):
            fs.append(bm.faces.new((ringv[-1][(s + 1) % segs], ringv[-1][s], bot)))
        for f in fs:
            f.material_index = mat_index
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == mat_index])


# ----------------------------------------------------------------------------- the garments
def neck_open_z(F, x, y):
    nk = F.neck
    az = np.degrees(np.arctan2(x, -(y - nk["ring_c"].y)))
    o = np.argsort(F.neck_open_az)
    a = F.neck_open_az[o]; z = F.neck_open[o, 2]
    return np.interp(az, np.concatenate([a - 360, a, a + 360]), np.concatenate([z, z, z]))


NECK_AIR_CARDIGAN = 0.010   # cardigan neck edge: 1.0 cm air to the neck skin (star chat 0.8..1.0)
NECK_AIR_BLOUSE = 0.008     # blouse neck edge: 0.8 cm air
NECK_V_AZ = 50.0            # where the V meets the round neck (deg from the front)


def neck_field(D, F, air, dip=0.012, rise=1.5):
    """> 0 inside the neck opening: ellipse (rx+air, ry+air) round the ring centre, a cone that opens upward,
    the front dips `dip` lower (round neck)."""
    nk = F.neck
    cx, cy = 0.0, nk["ring_c"].y
    rxo, ryo = nk["rx"] + air, nk["ry"] + air
    z0 = D["neck_z"]

    def f(c):
        dx, dy = c.x - cx, c.y - cy
        r = math.hypot(dx, dy)
        if r < 1e-6:
            return 1.0
        ca, sa = -dy / r, dx / r                  # cos/sin of the azimuth from the front
        ro = 1.0 / math.sqrt((sa / rxo) ** 2 + (ca / ryo) ** 2)
        zb = z0 - dip * max(0.0, ca) ** 2
        return (ro - r) + rise * (c.z - zb)
    return f


def design(F, L):
    """All the numbers that set the garments (metres)."""
    D = {}
    D["hem_z"] = L["hip_z"]                               # hip level (star chat: z 74..77 cm)
    nk = F.neck
    cy = nk["ring_c"].y
    D["pit_z"] = float(neck_open_z(F, 0.0, cy - 1.0))    # pit of the throat (front of the neck base)
    D["zB"] = D["pit_z"] - 0.11                           # top button 11 cm below the pit of the throat
    D["xA"] = 0.012                                       # front edge of the top (right) front
    # neck openings (parameters): air between the neck skin ellipse (rx, ry at ring_c) and the garment edge
    D["neck_air_cardigan"] = NECK_AIR_CARDIGAN
    D["neck_air_blouse"] = NECK_AIR_BLOUSE
    D["neck_z"] = float(nk["ring_c"].z)
    # V corner: on the cardigan neck opening, NECK_V_AZ deg from the front
    D["neckpt"] = {}
    rxo, ryo = nk["rx"] + NECK_AIR_CARDIGAN, nk["ry"] + NECK_AIR_CARDIGAN
    for s, sg in (("l", 1), ("r", -1)):
        a = math.radians(NECK_V_AZ) * sg
        D["neckpt"][s] = Vector((rxo * math.sin(a), cy - ryo * math.cos(a), D["neck_z"]))
    D["pit_z"] = D["neck_z"] - 0.012                       # front of the round neck sits 1.2 cm lower
    D["zB"] = L["bust_z"] + 0.005                          # V point / top button at bust-top height (star 21:11)
    log("design: pit_z %.1f zB %.1f hem %.1f neckpt l %s" % (D["pit_z"] * 100, D["zB"] * 100, D["hem_z"] * 100,
                                                            [round(c * 100, 1) for c in D["neckpt"]["l"]]))
    D["waist_z"] = L["waist_z"]
    D["floor"] = L["floor"]
    return D


def v_width(D, z, s):
    n = D["neckpt"][s]
    t = np.clip((z - D["zB"]) / (n.z - D["zB"]), 0, None)
    return t * (abs(n.x) + (D["xA"] if s == "r" else -D["xA"]))


def push_over(Q, T, used, mask, under, z_top, gap, bnd_pin=True, it=4):
    """Push the shell verts (mask, z < z_top) out of the under-garment shell to `gap` over it, then relax."""
    from v8common import bvh_np
    uQ, uT = under[0], under[1]
    tree = bvh_np(uQ, uT)
    bnd, edges = boundary_verts(len(Q), T)
    adj = S.adjacency(len(Q), edges)
    moved = np.zeros(len(Q), bool)
    for k in range(it):
        cnt = 0
        for i in np.nonzero(mask & (Q[:, 2] < z_top))[0]:
            loc, n, fi, d = tree.find_nearest(Vector(Q[i]), 0.06)
            if loc is None:
                continue
            s = (Vector(Q[i]) - loc).dot(n)
            if s < gap:
                Q[i] = np.array(Q[i]) + np.array(n) * (gap - s)
                moved[i] = True
                cnt += 1
        log("push_over pass %d moved %d" % (k, cnt))
        if k < it - 1:
            pin = bnd.copy() if bnd_pin else np.zeros(len(Q), bool)
            pin |= ~mask | (Q[:, 2] > z_top + 0.06)
            smooth(Q, adj, pin, 3, 0.4)
    return moved


DRAPE = False   # 2 tries: the sim pulled the knit onto the bust (second skin) and frayed the hem -> convex-fill shell
DRAPE_FRAMES = 60
DRAPE_LOG = {}


def button_mask(ob):
    m = np.zeros(len(ob.data.vertices), bool)
    for p in ob.data.polygons:
        if p.material_index == 1:
            m[list(p.vertices)] = True
    return m


def drape(ob, colliders, pin, kind, frames=60):
    """Short cloth simulation in the rest pose against the body (and the under-garment); the result becomes the
    new rest shape. pin = 0..1 per vertex (pin group). Buttons ride with the nearest cloth vertex."""
    import time
    t0 = time.time()
    sc = bpy.context.scene
    me = ob.data
    co0 = np.array([v.co[:] for v in me.vertices])
    btn = button_mask(ob)
    vg = ob.vertex_groups.new(name="drape_pin")
    for i in np.nonzero(pin > 0)[0]:
        vg.add([int(i)], float(pin[i]), 'REPLACE')
    added = []
    for c in colliders:
        if not any(m.type == 'COLLISION' for m in c.modifiers):
            c.modifiers.new("Collision", 'COLLISION'); added.append(c)
        c.collision.thickness_outer = 0.002
        c.collision.cloth_friction = 8.0
        c.collision.damping = 0.5
    md = ob.modifiers.new("Cloth", 'CLOTH')
    cs, cc = md.settings, md.collision_settings
    cs.quality = 8
    if kind == "knit":      # soft fine knit: low bending, moderate stretch
        cs.mass, cs.tension_stiffness, cs.compression_stiffness = 0.25, 12.0, 12.0
        cs.shear_stiffness, cs.bending_stiffness = 4.0, 0.25
    else:                   # woven trousers
        cs.mass, cs.tension_stiffness, cs.compression_stiffness = 0.3, 40.0, 40.0
        cs.shear_stiffness, cs.bending_stiffness = 20.0, 2.0
    cs.air_damping = 3.0
    cs.vertex_group_mass = "drape_pin"
    cs.pin_stiffness = 1.0
    cc.use_collision = True
    cc.distance_min = 0.004
    cc.collision_quality = 4
    cc.use_self_collision = False
    md.point_cache.frame_start = 1
    md.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    moves = []
    prev = co0.copy()
    for f in range(1, frames + 1):
        sc.frame_set(f)
        if f % 10 == 0 or f == frames:
            dg = bpy.context.evaluated_depsgraph_get()
            cur = np.array([v.co[:] for v in ob.evaluated_get(dg).data.vertices])
            moves.append(round(float(np.linalg.norm(cur - prev, axis=1).max() * 100), 2))
            prev = cur
    dg = bpy.context.evaluated_depsgraph_get()
    co = np.array([v.co[:] for v in ob.evaluated_get(dg).data.vertices])
    ob.modifiers.remove(md)
    ob.vertex_groups.remove(vg)
    for c in added:
        for m in [m for m in c.modifiers if m.type == 'COLLISION']:
            c.modifiers.remove(m)
    sc.frame_set(1)
    # buttons: rigid ride with the nearest cloth vertex
    if btn.any():
        kd = KDTree(int((~btn).sum()))
        idx = np.nonzero(~btn)[0]
        for j, i in enumerate(idx):
            kd.insert(Vector(co0[i]), j)
        kd.balance()
        for i in np.nonzero(btn)[0]:
            _, j, _ = kd.find(Vector(co0[i]))
            co[i] = co0[i] + (co[idx[j]] - co0[idx[j]])
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    d = np.linalg.norm(co - co0, axis=1)
    info = {"frames": frames, "max_move_per_10_frames_cm": moves, "moved_p50_cm": round(float(np.median(d) * 100), 2),
            "moved_max_cm": round(float(d.max() * 100), 2), "seconds": round(time.time() - t0, 1)}
    DRAPE_LOG[ob.name] = info
    log("drape %s %s" % (ob.name, info))
    return info


PIN_BASE, PIN_ARM = 0.30, 0.75


def split_boundary(ob, D, wr, u):
    """Open boundary verts of the cloth (buttons excluded) split into front/neck, hem, cuff."""
    me = ob.data
    co = np.array([v.co[:] for v in me.vertices])
    ecount = {}
    for p in me.polygons:
        if p.material_index == 1:
            continue
        for k in p.edge_keys:
            ecount[k] = ecount.get(k, 0) + 1
    bv = np.array(sorted({i for k, c in ecount.items() if c == 1 for i in k}), int)
    arm_side = np.zeros(len(co), bool)
    for s, sg in (("l", 1), ("r", -1)):
        tw = (co - np.array(wr[s])) @ np.array(u[s])
        arm_side |= (co[:, 0] * sg > 0.2) & (tw > -0.25)
    hem_b = bv[(co[bv, 2] < D["hem_z"] + 0.02) & ~arm_side[bv]]
    cuff_b = bv[arm_side[bv]]
    front_b = np.setdiff1d(bv, np.concatenate([hem_b, cuff_b]))
    return front_b, hem_b, cuff_b


def edge_bands(ob, F, D, L, wr, u):
    """Knit bands: 2.75 cm front and neck band stands 0.15 cm proud; 4 cm hem rib and 5 cm cuff rib draw in."""
    me = ob.data
    me.update()
    co = np.array([v.co[:] for v in me.vertices])
    nrm = np.array([v.normal[:] for v in me.vertices])
    btn = button_mask(ob)
    front_b, hem_b, cuff_b = split_boundary(ob, D, wr, u)
    tws = {s: (co - np.array(wr[s])) @ np.array(u[s]) for s in "lr"}
    arm_side = np.zeros(len(co), bool)
    for s, sg in (("l", 1), ("r", -1)):
        arm_side |= (co[:, 0] * sg > 0.2) & (tws[s] > -0.25)
    off = np.zeros(len(co))
    if len(front_b):
        kd = KDTree(len(front_b))
        for j, i in enumerate(front_b):
            kd.insert(Vector(co[i]), j)
        kd.balance()
        dist = np.array([kd.find(Vector(c))[2] for c in co])
        off += 0.0015 * np.clip((0.0255 - dist) / 0.002, 0, 1)
    hem = ~arm_side & (co[:, 2] < D["hem_z"] + 0.04)
    off -= np.where(hem, 0.002 * np.clip((D["hem_z"] + 0.043 - co[:, 2]) / 0.003, 0, 1), 0)
    for s, sg in (("l", 1), ("r", -1)):
        m = (co[:, 0] * sg > 0.2)
        off -= np.where(m, 0.0012 * np.clip((tws[s] + 0.05) / 0.003, 0, 1), 0)
    off[btn] = 0
    co += nrm * off[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    log("edge bands: boundary verts front/neck %d hem %d cuff %d" % (len(front_b), len(hem_b), len(cuff_b)))


def push_object_over(ob, under, z_top, gap):
    """Rest pose: move cloth verts below z_top out of the trousers object to `gap` over it."""
    from v8common import world_mesh, bvh_np
    t = bpy.data.objects.get("Maria_Trousers_v8")
    if t is None:
        return 0
    tco, ttri = world_mesh(t)
    tree = bvh_np(tco, ttri)
    me = ob.data
    me.update()
    co = np.array([v.co[:] for v in me.vertices])
    nrm = np.array([v.normal[:] for v in me.vertices])
    btn = button_mask(ob)
    # push direction: the horizontal outward normal (a vertical component on the hem fold made 5 cm spikes
    # down; a rim strip normal can point inward): flattened, sign fixed by the radial direction, move capped
    band = (co[:, 2] < z_top) & (np.abs(co[:, 0]) < 0.3)
    yc = co[band, 1].mean() if band.any() else 0.0
    nh = nrm.copy(); nh[:, 2] = 0
    rad = np.c_[co[:, 0], co[:, 1] - yc, np.zeros(len(co))]
    nh = np.where((np.linalg.norm(nh, axis=1) < 0.3)[:, None], rad, nh)
    nh *= np.sign(np.einsum("ij,ij->i", nh, rad) + 1e-9)[:, None]
    nrm = nh / np.maximum(np.linalg.norm(nh, axis=1), 1e-9)[:, None]
    n, mv = 0, np.zeros(len(co))
    back, fwd = 0.05, 0.045
    cap = 0.02
    for _ in range(2):
        for i in np.nonzero((co[:, 2] < z_top) & (np.abs(co[:, 0]) < 0.3) & ~btn)[0]:
            nv = Vector(nrm[i]); o = Vector(co[i]) - nv * back
            tmax, t0 = None, 0.0
            # outermost trousers surface on the line through the vertex along its normal
            for _k in range(6):
                hit = tree.ray_cast(o + nv * (t0 + 1e-4), nv, back + fwd - t0)
                if hit[0] is None:
                    break
                t0 = (hit[0] - o).dot(nv)
                tmax = t0
            if tmax is None:
                continue
            need = min((tmax - back) + gap, cap - mv[i])     # how far the vertex must move out
            if need > 0:
                co[i] = co[i] + nrm[i] * need; mv[i] += need; n += 1
        # relax the moved area a little so the push leaves no dents
        me.vertices.foreach_set("co", co.ravel()); me.update()
    if btn.any() and n:
        idx = np.nonzero(~btn)[0]
        kd = KDTree(len(idx))
        for j, i in enumerate(idx):
            kd.insert(Vector(co[i] - nrm[i] * mv[i]), j)
        kd.balance()
        for i in np.nonzero(btn)[0]:
            _, j, _ = kd.find(Vector(co[i]))
            co[i] = co[i] + nrm[idx[j]] * mv[idx[j]]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    log("push over trousers: %d moves, max %.2f cm" % (n, mv.max() * 100))
    return n


def sleeve_envelope(Q, is_arm, side, acro, wr, h0=0.08, cuff=0.075, slope=0.05):
    """Sleeve hull along the shoulder-wrist line: per slice the convex hull round the line, the radius may only
    shrink by `slope` per unit going to the wrist (no elbow or forearm printed through). Push-out only."""
    global _TABLES
    a = (wr - acro); ln = a.length; a.normalize()
    e1 = a.cross(Vector((0, 1, 0)))
    if e1.length < 1e-6:
        e1 = a.cross(Vector((1, 0, 0)))
    e1.normalize(); e2 = a.cross(e1).normalized()
    R = np.array([e1[:], e2[:], (-a)[:]]).T           # local z = -h (the wrist is low)
    o = np.array(acro[:])
    h = (Q - o) @ np.array(a[:])
    m = is_arm & side & (h > h0) & (h < ln - cuff)
    if m.sum() < 20:
        return 0
    loc = (Q - o) @ R
    keep, _TABLES = _TABLES, None
    try:
        envelope(loc, m, loc, m, -(ln - cuff), -h0, -h0, (slope, slope, slope), dz=0.01, naz=96,
                 center=np.zeros(2))
    finally:
        _TABLES = keep
    Q[m] = loc[m] @ R.T + o
    return int(m.sum())


def relax(Q, T, m, iters=10, lam=0.5):
    """Umbrella smoothing of the masked verts (unmasked verts hold the border)."""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    E = np.concatenate([E, E[:, ::-1]])
    deg = np.bincount(E[:, 0], minlength=len(Q)).astype(float)
    for _ in range(iters):
        acc = np.zeros_like(Q)
        np.add.at(acc, E[:, 0], Q[E[:, 1]])
        avg = acc / np.maximum(deg, 1)[:, None]
        Q[m] += lam * (avg[m] - Q[m])
    log("relax: %d verts x %d" % (int(m.sum()), iters))


def radial_bridge(Q, T, m, zlo, zhi, yc, ba=2.0, bz=0.003, round_w=0.015, az_max=105.0):
    """Like front_bridge, but per azimuth column around the trunk axis (x=0, y=yc) on the radius: the
    sides of the bust fall straight too. Outward only; weight by the horizontal normal along the radius."""
    N = S.vertex_normals(Q, T)
    rx, ry = Q[:, 0], Q[:, 1] - yc
    r = np.hypot(rx, ry)
    az = np.degrees(np.arctan2(rx, -ry))
    ur = np.c_[rx, ry] / np.maximum(r, 1e-6)[:, None]
    Nh = N[:, :2] / np.maximum(np.linalg.norm(N[:, :2], axis=1), 1e-6)[:, None]
    wgt = np.clip(np.einsum("ij,ij->i", Nh, ur) / 0.6, 0, 1) * np.clip((az_max - np.abs(az)) / 25.0, 0, 1)
    sel = m & (wgt > 0) & (Q[:, 2] > zlo) & (Q[:, 2] < zhi)
    I = np.nonzero(sel)[0]
    if len(I) < 50:
        return 0
    a0 = -az_max - ba
    na = int((2 * az_max + 2 * ba) / ba) + 2
    zs = np.arange(zlo, zhi + bz, bz)
    Fr = np.full((na, len(zs)), np.nan)
    ia = np.clip(np.round((az[I] - a0) / ba).astype(int), 0, na - 1)
    iz = np.clip(np.round((Q[I, 2] - zlo) / bz).astype(int), 0, len(zs) - 1)
    for i, a, b in zip(I, ia, iz):
        if np.isnan(Fr[a, b]) or r[i] > Fr[a, b]:
            Fr[a, b] = r[i]
    hulls = {}
    for a in range(na):
        ok = ~np.isnan(Fr[a])
        if ok.sum() < 3:
            continue
        pz, pv = zs[ok], Fr[a, ok]
        hull = []
        for p in zip(pz, pv):
            while len(hull) >= 2:
                (z1, v1), (z2, v2) = hull[-2], hull[-1]
                if (z2 - z1) * (p[1] - v1) - (v2 - v1) * (p[0] - z1) >= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)
        hz, hv = np.array(hull).T
        fz = np.arange(pz[0], pz[-1] + 1e-4, 0.001)
        fv = np.interp(fz, hz, hv)
        k = int(round_w / 0.001)
        pad = np.concatenate([np.full(k, fv[0]), fv, np.full(k, fv[-1])])
        mx = np.array([pad[j:j + 2 * k + 1].max() for j in range(len(fv))])
        pad = np.concatenate([np.full(k, mx[0]), mx, np.full(k, mx[-1])])
        hulls[a] = (fz, np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode="valid"), pz[0], pz[-1])
    n = 0
    for i in I:
        fa = (az[i] - a0) / ba
        j0 = int(np.floor(fa)); w1 = fa - j0
        acc, ws = 0.0, 0.0
        for a, w in ((j0, 1 - w1), (j0 + 1, w1)):
            h = hulls.get(a)
            if h is None or w <= 0 or not (h[2] - bz <= Q[i, 2] <= h[3] + bz):
                continue
            acc += w * np.interp(Q[i, 2], h[0], h[1]); ws += w
        if ws <= 0:
            continue
        t = acc / ws
        if t > r[i]:
            d = (t - r[i]) * np.sqrt(wgt[i])
            Q[i, 0] += ur[i, 0] * d; Q[i, 1] += ur[i, 1] * d; n += 1
    log("radial bridge: %d verts moved out" % n)
    return n


def front_bridge(Q, T, m, zlo, zhi, bw=0.01, bz=0.005, round_w=0.0):
    """Per 1 cm column across x the front profile (z, y) becomes its convex hull toward the front: the cloth
    falls in a straight line from the bust apex to the belly / hem (no fold under the bust). Forward only."""
    N = S.vertex_normals(Q, T)
    # weight from the horizontal normal: the faces of a fold under the bust face down, they must count too
    Nh = N[:, :2] / np.maximum(np.linalg.norm(N[:, :2], axis=1), 1e-6)[:, None]
    wgt = np.clip(-Nh[:, 1] / 0.7, 0, 1) * np.clip((0.20 - np.abs(Q[:, 0])) / 0.08, 0, 1)
    sel = m & (wgt > 0) & (Q[:, 2] > zlo) & (Q[:, 2] < zhi)
    I = np.nonzero(sel)[0]
    if len(I) < 50:
        return 0
    x0 = Q[I, 0].min() - bw
    xs = np.arange(x0, Q[I, 0].max() + 2 * bw, bw)
    zs = np.arange(zlo, zhi + bz, bz)
    Fy = np.full((len(xs), len(zs)), np.nan)
    ix = np.clip(np.round((Q[I, 0] - x0) / bw).astype(int), 0, len(xs) - 1)
    iz = np.clip(np.round((Q[I, 2] - zlo) / bz).astype(int), 0, len(zs) - 1)
    for i, a, b in zip(I, ix, iz):
        if np.isnan(Fy[a, b]) or Q[i, 1] < Fy[a, b]:
            Fy[a, b] = Q[i, 1]
    hulls = {}
    for a in range(len(xs)):
        ok = ~np.isnan(Fy[a])
        if ok.sum() < 3:
            continue
        pz, pv = zs[ok], -Fy[a, ok]                      # v = -y: forward is up; upper hull = concave cap
        hull = []
        for p in zip(pz, pv):
            while len(hull) >= 2:
                (z1, v1), (z2, v2) = hull[-2], hull[-1]
                if (z2 - z1) * (p[1] - v1) - (v2 - v1) * (p[0] - z1) >= 0:
                    hull.pop()
                else:
                    break
            hull.append(p)
        hz, hv = np.array(hull).T
        if round_w > 0:
            # round the hull corners from the front: max filter then box mean of the same width (>= the hull,
            # so forward only); the contact under the bust apex then reads as a soft turn, not a crease line
            fz = np.arange(pz[0], pz[-1] + 1e-4, 0.001)
            fv = np.interp(fz, hz, hv)
            k = int(round_w / 0.001)
            pad = np.concatenate([np.full(k, fv[0]), fv, np.full(k, fv[-1])])
            mx = np.array([pad[j:j + 2 * k + 1].max() for j in range(len(fv))])
            pad = np.concatenate([np.full(k, mx[0]), mx, np.full(k, mx[-1])])
            hz, hv = fz, np.convolve(pad, np.ones(2 * k + 1) / (2 * k + 1), mode="valid")
        hulls[a] = (hz, hv, pz[0], pz[-1])
    n = 0
    for i in I:
        fx = (Q[i, 0] - x0) / bw
        a0 = int(np.floor(fx)); w1 = fx - a0
        acc, ws = 0.0, 0.0
        for a, w in ((a0, 1 - w1), (a0 + 1, w1)):
            h = hulls.get(a)
            if h is None or w <= 0 or not (h[2] - bz <= Q[i, 2] <= h[3] + bz):
                continue
            acc += w * -np.interp(Q[i, 2], h[0], h[1]); ws += w
        if ws <= 0:
            continue
        t = acc / ws
        if Q[i, 1] > t:
            Q[i, 1] += (t - Q[i, 1]) * np.sqrt(wgt[i]); n += 1
    log("front bridge: %d verts moved forward" % n)
    return n


def cardigan(F, L, D, Wt, arm, mats, under=None):
    P, lab = F.P, F.lab
    wr = {s: L[f"wr_{s}"] for s in "lr"}; el = {s: L[f"el_{s}"] for s in "lr"}
    u = {s: (wr[s] - el[s]).normalized() for s in "lr"}
    hand = np.zeros(len(P), bool)
    for s, sg in (("l", 1), ("r", -1)):
        hand |= (lab == ARM) & (np.sign(P[:, 0]) == sg) & (((P - np.array(wr[s])) @ np.array(u[s])) > 0.02)
    # the synthetic neck rows (orig -1) are kept: the neck opening is cut from them at the neck base
    vm = (P[:, 2] > D["hem_z"] - 0.03) & ~hand & ((F.orig >= 0) | (P[:, 2] < D["neck_z"] + 0.03))
    used, T = region(F, vm)
    # ease (star chat 21:11): trunk 3..4 cm off the skin at the waist, less over the shoulders; sleeves 2.5..3 cm
    z = P[:, 2]
    clear_tr = np.interp(z, [D["hem_z"], D["waist_z"], L["bust_z"] - 0.02, L["armpit_z"], L["armpit_z"] + 0.05],
                         [0.030, 0.034, 0.022, 0.014, 0.010])
    clear = np.where(lab == ARM, 0.025, clear_tr)
    # ribbed cuff: 5 cm that closes in to the wrist bone
    for s, sg in (("l", 1), ("r", -1)):
        tw = (P - np.array(wr[s])) @ np.array(u[s])
        m = (lab == ARM) & (np.sign(P[:, 0]) == sg)
        clear = np.where(m, np.minimum(clear, np.interp(tw, [-0.09, -0.06, -0.05, -0.01], [0.027, 0.012, 0.008, 0.007])),
                         clear)

    armw_fit = Wt.WF[:, Wt.fam == ARM].sum(1)
    trunk_src = (lab[used] != ARM) & (armw_fit[used] < 0.2) & (np.abs(P[used, 0]) < 0.24)

    def env(Q):
        # the hang starts at the armpit: the whole bust (an elderly bust apex sits well below bust_z) is inside
        # the hull, the front falls straight from the apex to the hem
        envelope(Q, trunk_src, Q, lab[used] != ARM, D["hem_z"] - 0.03, P[used, 2].max(), L["armpit_z"],
                 (0.03, 0.5, 0.40), up=(L["armpit_z"], (0.55, 5.0, 5.0), L["armpit_z"] + 0.07), az_smooth=4)
    Q = shape_shell(F, used, T, clear, [env])
    # (the straight-line sleeve hull of 21:30 tore the sleeves at the elbow: not used)
    fm = (lab[used] != ARM) & (Q[:, 1] < F.neck["ring_c"].y)
    for _bz in (0.005, 0.003):
        front_bridge(Q, T, fm, D["hem_z"] - 0.03, L["bust_z"] + 0.01, bz=_bz)
    # the bridge packs the under-bust verts into a narrow band (crumpled small faces read as a crease):
    # spread them out again (Laplacian relax, front only), then bridge once more
    relax(Q, T, fm & (Q[:, 2] > D["hem_z"] - 0.02) & (Q[:, 2] < L["bust_z"] + 0.03) & (np.abs(Q[:, 0]) < 0.17), iters=40, lam=0.5)
    S.clamp_clearance(Q, F.tree, clear[used])        # the bust clearance first, so the last hull sees it
    front_bridge(Q, T, fm, D["hem_z"] - 0.03, L["bust_z"] + 0.035, bz=0.003, round_w=0.015)
    # the sides of the bust: per azimuth on the radius (trunk axis through the mean trunk y at the bust)
    tm = (lab[used] != ARM) & (np.abs(Q[:, 2] - L["bust_z"]) < 0.03)
    yc = float(Q[tm, 1].mean()) if tm.any() else 0.0
    # front quarter only: a wider azimuth pulled the side seams out into flaps round the hands (render 23 Nov)
    rb = (lab[used] != ARM) & (np.abs(Q[:, 0]) < 0.18) & (Q[:, 1] < yc)
    radial_bridge(Q, T, rb, D["hem_z"] - 0.03, L["armpit_z"] - 0.01, yc, az_max=60.0)
    relax(Q, T, rb & (Q[:, 2] > D["hem_z"] - 0.02) & (Q[:, 2] < L["armpit_z"] - 0.02), iters=6, lam=0.5)
    radial_bridge(Q, T, rb, D["hem_z"] - 0.03, L["armpit_z"] - 0.01, yc, az_max=60.0)
    S.clamp_clearance(Q, F.tree, clear[used])
    S.clamp_clearance(Q, F.tree, clear[used])
    if under is not None:
        push_over(Q, T, used, lab[used] != ARM, under, D["waist_z"] + 0.01, 0.006, bnd_pin=True)
    shell = (Q.copy(), T.copy(), used)
    bm = to_bmesh(Q, T)
    xA, zB = D["xA"], D["zB"]
    SNAP = 0.35
    S.implicit_cut(bm, lambda c: D["hem_z"] - c.z, snap=SNAP)
    for s, sg in (("l", 1), ("r", -1)):
        w, uu = Vector(wr[s]), Vector(u[s])
        S.implicit_cut(bm, lambda c, w=w, uu=uu, sg=sg: ((c - w).dot(uu) + 0.004) if c.x * sg > 0.2 else -1.0,
                       snap=SNAP)

    cy = F.neck["ring_c"].y
    nf = neck_field(D, F, D["neck_air_cardigan"])

    def vfn(c):
        v = -1.0
        if c.y < cy and c.z > zB:
            s = "l" if c.x > xA else "r"
            v = float(v_width(D, min(c.z, D["neckpt"][s].z), s)) - abs(c.x - xA)
        return max(v, nf(c))
    S.implicit_cut(bm, vfn, snap=SNAP)
    S.implicit_cut(bm, lambda c: c.x - xA, delete=False,
                   split_mask=lambda c: c.y < -0.03 and c.z < zB + 0.002)
    comps = S.keep_largest(bm)
    log("cardigan components", comps[:4])
    # button band: the top (wearer's right) front lies 0.15 cm over the under front
    bm.normal_update()
    moves = []
    for v in bm.verts:
        c = v.co
        if not (c.y < -0.03 and c.z < zB + 0.01 and xA - 0.035 < c.x < xA + 0.02):
            continue
        if abs(c.x - xA) < 1e-5:      # on the slit: the side is the side of its faces
            fx = sum(f.calc_center_median().x for f in v.link_faces) / max(1, len(v.link_faces))
            right = fx < xA
        else:
            right = c.x < xA
        moves.append((v, v.normal.copy() * (0.0015 if right else -0.0008)))
    for v, d in moves:
        v.co = v.co + d
    orient_out(bm, F.tree)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0008, edges=bm.edges)
    add_rim(bm, width=0.008, depth=0.003)       # 3 mm knit thickness at every border
    # buttons: six, on the centre line of the top front
    btree = BVHTree.FromBMesh(bm)
    zs = np.linspace(zB - 0.008, D["hem_z"] + 0.045, 6)
    cen = []
    for z in zs:
        hit = btree.ray_cast(Vector((0.0, -0.5, z)), Vector((0, 1, 0)))
        cen.append(hit[0])
    add_buttons(bm, btree, cen, 0.0075, 0.0032)
    ob = make_object("Maria_Cardigan_v8", bm, arm, mats)
    bm.free()
    if DRAPE:
        co = np.array([v.co[:] for v in ob.data.vertices])
        btn = button_mask(ob)
        # try 2: a soft goal everywhere (the shell already carries the ease), so the sim relaxes and settles
        # the cloth instead of letting it fall; sleeves are held harder (rest pose is an A-pose)
        pin = np.full(len(co), PIN_BASE)
        ac = Vector(L["acro_l"]); acx, acz = abs(ac.x), ac.z
        pin = np.where(np.abs(co[:, 0]) > acx, PIN_ARM, pin)
        # shoulder seam line and back neck: pinned; weight fades over 4 cm below the shoulder top
        top = (np.abs(co[:, 0]) < acx + 0.01)
        pin = np.maximum(pin, np.where(top, np.clip((co[:, 2] - (acz - 0.05)) / 0.03, 0, 1), 0))
        # neckline, V and button band: pinned within 3 cm of the front/neck edge
        fb, _, _ = split_boundary(ob, D, wr, u)
        if len(fb):
            kd = KDTree(len(fb))
            for j, i in enumerate(fb):
                kd.insert(Vector(co[i]), j)
            kd.balance()
            dist = np.array([kd.find(Vector(c))[2] for c in co])
            pin = np.maximum(pin, np.clip((0.035 - dist) / 0.01, 0, 1))
        # cuffs: held by the rib at the wrist
        for s, sg in (("l", 1), ("r", -1)):
            tw = (co - np.array(wr[s])) @ np.array(u[s])
            m = (co[:, 0] * sg > 0.2)
            pin = np.maximum(pin, np.where(m, np.clip((tw + 0.06) / 0.02, 0, 1), 0))
        pin[btn] = 1.0
        drape(ob, [bpy.data.objects["FitBody"]], pin, "knit", frames=DRAPE_FRAMES)
    edge_bands(ob, F, D, L, wr, u)
    if under is not None:
        push_object_over(ob, under, D["waist_z"] + 0.025, 0.007)
    snap_borders(ob, D, wr, u)
    skin(ob, Wt, shell, F, L, kind="cardigan")
    return ob, shell


def snap_borders(ob, D, wr, u):
    """Last step: the hem fold is one level planar loop at hem_z, each cuff fold one plane at the wrist."""
    me = ob.data
    co = np.array([v.co[:] for v in me.vertices])
    btn = button_mask(ob)
    arm_side = np.zeros(len(co), bool)
    n = 0
    for s, sg in (("l", 1), ("r", -1)):
        uu = np.array(u[s]); tw = (co - np.array(wr[s])) @ uu
        m = (co[:, 0] * sg > 0.2) & (np.abs(tw + 0.004) < 0.0035) & ~btn
        co[m] -= np.outer(tw[m] + 0.004, uu); n += int(m.sum())
        arm_side |= (co[:, 0] * sg > 0.2) & (tw > -0.25)
    m = ~arm_side & ~btn & (np.abs(co[:, 2] - D["hem_z"]) < 0.0035)
    co[m, 2] = D["hem_z"]; n += int(m.sum())
    low = ~arm_side & ~btn & (co[:, 2] < D["hem_z"])
    co[low, 2] = D["hem_z"]; n += int(low.sum())
    if low.any():
        log("snap borders: %d trunk verts were below the hem plane (clamped)" % int(low.sum()))
    me.vertices.foreach_set("co", co.ravel()); me.update()
    log("snap borders: %d verts" % n)


def trousers(F, L, D, Wt, arm, mats):
    P, lab = F.P, F.lab
    z_cut = L["an_l"].z + 0.07
    vm = (F.orig >= 0) & (lab != ARM) & (P[:, 2] > z_cut - 0.02) & (P[:, 2] < D["waist_z"] + 0.03)
    used, T = region(F, vm)
    zw, zh, zc = D["waist_z"], L["hip_z"], L["crotch_z"]
    z = P[:, 2]
    clear = np.interp(z, [zc - 0.10, zc, zh, zw - 0.02, zw], [0.022, 0.020, 0.015, 0.008, 0.005])

    zp = zc + 0.06

    def mid_clamp(Q, side, sg):
        lim = 0.006 + np.maximum(0.0, zc - Q[:, 2]) * 0.045
        m = side & (Q[:, 2] < zc + 0.005) & (Q[:, 0] * sg < lim)
        Q[m, 0] = sg * lim[m]

    def env(Q):
        pel = Q[:, 2] > zp
        armw_fit = Wt.WF[:, Wt.fam == ARM].sum(1)
        pel_src = pel & (armw_fit[used] < 0.2) & (np.abs(P[used, 0]) < 0.24)
        envelope(Q, pel_src, Q, pel, zp, zw + 0.03, zh, (0.20, 0.25, 0.06))
        for s, sg in (("l", 1), ("r", -1)):
            leg = (Q[:, 2] <= zp + 0.01) & (np.sign(Q[:, 0]) == sg)

            def sl(az, sg=sg):
                a = np.degrees(az)
                inner = np.interp(np.abs(a), [0, 90, 180], [0.07, 0.13, 0.07])
                return np.where(a * sg > 0, 0.07, inner)
            envelope(Q, leg, Q, leg, z_cut - 0.02, zp + 0.01, zp, sl)
            # below the knee the leg hangs straight (no taper to the ankle): same section down to the cut
            kz = L["kn_" + s].z
            def sl2(az, sg=sg):
                a = np.degrees(az)     # straight front/back/outside; the inside keeps a taper (legs close in narrow)
                inner = np.interp(np.abs(a), [0, 45, 90, 135, 180], [0.01, 0.06, 0.13, 0.06, 0.01])
                return np.where(a * sg > 0, 0.01, inner)
            envelope(Q, leg, Q, leg & (Q[:, 2] < kz + 0.02), z_cut - 0.02, kz + 0.02, kz, sl2)
            mid_clamp(Q, leg, sg)
    Q = shape_shell(F, used, T, clear, [env], inflate_it=30)
    # legs must not cross the mid plane; the margin grows down the leg (narrow pose turns the legs in)
    for s, sg in (("l", 1), ("r", -1)):
        mid_clamp(Q, np.sign(P[used, 0]) == sg, sg)
    shell = (Q.copy(), T.copy(), used)
    bm = to_bmesh(Q, T)
    quads(bm)
    S.implicit_cut(bm, lambda c: c.z - zw)
    S.implicit_cut(bm, lambda c: z_cut - c.z)
    S.keep_largest(bm)
    orient_out(bm, F.tree)
    # the mid clamp flattens the inner-thigh skin onto the clamp plane; where that skin was folded the
    # flattened strip overlaps itself (faces turned to the wrong side). Relax those verts in the plane.
    def flipped():
        out = []
        for f in bm.faces:
            c = f.calc_center_median()
            if zc - 0.10 < c.z < zc + 0.01 and abs(c.x) < 0.03:
                f.normal_update()
                if f.normal.x * (1 if c.x > 0 else -1) > 0.3:
                    out.append(f)
        return out
    fl = flipped(); n0 = len(fl); it = 0
    while fl and it < 200:
        vs = set()
        for f in fl:
            for v in f.verts:
                vs.add(v)
                for e in v.link_edges:
                    vs.add(e.other_vert(v))
        new = {}
        for v in vs:
            if v.is_boundary:
                continue
            nb_ = [e.other_vert(v).co for e in v.link_edges]
            new[v] = (sum(c.y for c in nb_) / len(nb_), sum(c.z for c in nb_) / len(nb_))
        for v, (y, zz) in new.items():
            v.co.y = y; v.co.z = zz
        fl = flipped(); it += 1
    log("trousers crotch: %d turned faces in the clamp plane -> %d after %d relax steps" % (n0, len(fl), it))
    # straight legs below the cut: extrude each leg loop down to the hem; hem 2 cm off the floor, up over the instep
    bnd = [e for e in bm.edges if e.is_boundary and all(v.co.z < z_cut + 0.003 for v in e.verts)]
    bv = list({v for e in bnd for v in e.verts})
    hemz = {}
    for v in bv:
        # level hem 2 cm off the floor from the heel round to the ankle bones; in front of the ankle it
        # rests on the instep (a real hem breaks over the foot)
        hz = D["floor"] + 0.02
        an = L["an_l"] if v.co.x > 0 else L["an_r"]
        if v.co.y < an.y - 0.01:
            hit = F.tree.ray_cast(Vector((v.co.x, v.co.y, z_cut - 0.01)), Vector((0, 0, -1)))
            if hit[0] is not None:
                w = min(1.0, (an.y - 0.01 - v.co.y) / 0.03)
                hz = max(hz, hz + (hit[0].z + 0.006 - hz) * w)
        hemz[v] = hz
    K = 8
    rows = {v: [v] for v in bv}
    nfoot = 0
    for k in range(1, K + 1):
        for v in bv:
            t = k / K
            p = v.co.copy(); p.z = v.co.z + (hemz[v] - v.co.z) * t
            # over the instep the hem rides out: keep 0.5 cm off the foot (horizontal push only)
            loc, n, fi, dd = F.tree.find_nearest(p, 0.08)
            if loc is not None and (p - loc).dot(n) < 0.005:
                h = Vector((n.x, n.y, 0.0))
                if h.length > 0.2:
                    h.normalize()
                    for _ in range(12):
                        loc, n, fi, dd = F.tree.find_nearest(p, 0.08)
                        if loc is None or (p - loc).dot(n) >= 0.005:
                            break
                        p = p + h * 0.003
                    nfoot += 1
            rows[v].append(bm.verts.new(p))
    log("trousers hem: level at %.1f cm, %d verts pushed over the foot" % ((D["floor"] + 0.02) * 100, nfoot))
    for e in bnd:
        a, b = e.verts
        for k in range(K):
            try:
                bm.faces.new((rows[a][k], rows[b][k], rows[b][k + 1], rows[a][k + 1]))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    orient_out(bm, F.tree)
    add_rim(bm)
    ob = make_object("Maria_Trousers_v8", bm, arm, mats)
    bm.free()
    skin(ob, Wt, shell, F, L, kind="trousers", z_cut=z_cut)
    return ob, shell


def blouse(F, L, D, Wt, arm, mats):
    """Blouse under-collar part, rebuilt as a clean parametric panel (no boolean cuts):
    one front panel that fills the cardigan V with a 3 cm margin, a round neck edge at the neck base,
    a centre placket with 2 small buttons, and two flat collar leaves of about 5 cm."""
    from v8common import world_mesh, bvh_np
    P, lab = F.P, F.lab
    nk = F.neck; cy = nk["ring_c"].y
    xA, zB = D["xA"], D["zB"]
    nl, nr = D["neckpt"]["l"], D["neckpt"]["r"]
    OFF = 0.005
    zbot = zB - 0.055                                   # lower edge 5.5 cm below the V point: hidden
    # round neck at the neck base: ellipse (rx, ry) + blouse air, front 1.2 cm lower (same as the cardigan)
    rxb, ryb = nk["rx"] + D["neck_air_blouse"], nk["ry"] + D["neck_air_blouse"]
    AMAX = math.radians(84.0)
    x_lo, x_hi = -rxb * math.sin(AMAX), rxb * math.sin(AMAX)

    def neck_pt(a):
        return Vector((rxb * math.sin(a), cy - ryb * math.cos(a), D["neck_z"] - 0.012 * math.cos(a) ** 2))

    def ztop(x):
        return neck_pt(math.asin(max(-1.0, min(1.0, x / rxb)))).z

    def zlow(x):
        return zbot

    cardigan = bpy.data.objects.get("Maria_Cardigan_v8")
    ctree = None
    if cardigan is not None:
        cco, ctri = world_mesh(cardigan)
        ctree = bvh_np(cco, ctri)

    def skin_front(x, z):
        hit = F.tree.ray_cast(Vector((x, -0.5, z)), Vector((0, 1, 0)))
        return hit[0]

    # columns across x: an edge loop exactly on both placket edges (x = +-1.25 cm)
    PL = 0.0125
    xs = np.concatenate([np.linspace(x_lo, -PL, 9)[:-1], np.linspace(-PL, PL, 4)[:-1], np.linspace(PL, x_hi, 9)])
    NZ = 18
    # skin height field and its bridge: per row (constant t) the front convex chain, below the bust a straight fall
    grid = np.zeros((NZ + 1, len(xs), 3))
    for j, x in enumerate(xs):
        z0, z1 = zlow(x), ztop(x)
        ytop = neck_pt(math.asin(max(-1.0, min(1.0, x / rxb)))).y
        for i in range(NZ + 1):
            z = z0 + (z1 - z0) * i / NZ
            h = skin_front(x, z)
            y = h.y - OFF if h is not None else ytop
            grid[i, j] = (x, min(y, ytop) + OFF, z)
        grid[NZ, j, 1] = ytop + OFF
    # straight fall below the bust: y may not step back going down
    for j in range(len(xs)):
        for i in range(NZ - 1, -1, -1):
            if grid[i, j, 2] < L["bust_z"]:
                grid[i, j, 1] = min(grid[i, j, 1], grid[i + 1, j, 1] if grid[i + 1, j, 2] <= L["bust_z"] + 0.02 else grid[i, j, 1])
    # front convex chain per row (bridges the cleavage)
    for i in range(NZ + 1):
        xy = grid[i, :, :2]
        hull = []
        for p in xy:
            while len(hull) >= 2 and np.cross(hull[-1] - hull[-2], p - hull[-2]) < 0:
                hull.pop()
            hull.append(p)
        hull = np.array(hull)
        grid[i, :, 1] = np.minimum(grid[i, :, 1], np.interp(xy[:, 0], hull[:, 0], hull[:, 1]))
    grid[:, :, 1] -= OFF
    pts = grid.reshape(-1, 3)
    # min 0.3 cm off the skin along the normal; >= 0.4 cm inside the cardigan
    for k in range(len(pts)):
        p = Vector(pts[k])
        for _ in range(2):
            loc, n, fi, d = F.tree.find_nearest(p, 0.05)
            if loc is not None and (p - loc).dot(n) < 0.004:
                p = loc + n * 0.004
        pts[k] = p
    nin = 0
    if ctree is not None:
        for k in range(len(pts)):
            p = Vector(pts[k])
            hit = ctree.ray_cast(p + Vector((0, 0.03, 0)), Vector((0, -1, 0)), 0.06)
            # the cardigan along the line: it must lie >= 0.4 cm in front of the blouse
            if hit[0] is not None and (hit[0] - p).dot(Vector((0, -1, 0))) < 0.004:
                p.y = hit[0].y + 0.004; nin += 1
            pts[k] = p
    pts = pts.reshape(NZ + 1, len(xs), 3)
    # placket: the centre strip stands 0.1 cm proud
    pl = np.abs(xs) <= PL + 1e-6
    pts[:, pl, 1] -= 0.001
    bm = bmesh.new()
    V = [[bm.verts.new(pts[i, j]) for j in range(len(xs))] for i in range(NZ + 1)]
    for i in range(NZ):
        for j in range(len(xs) - 1):
            bm.faces.new((V[i][j], V[i][j + 1], V[i + 1][j + 1], V[i + 1][j]))
    # collar leaves: two flat leaves of 5 cm from the neck edge, 0.8 cm off the skin, over the panel
    lay = bm.faces.layers.int.get("collar") or bm.faces.layers.int.new("collar")
    ptree = BVHTree.FromBMesh(bm)
    leaf_faces = 0
    trees = [ptree] + ([ctree] if ctree is not None else [])

    def hlim(p):
        # over the chest the cardigan front hangs up to 7 cm off the skin; at the shoulder only 4 cm counts
        return 0.075 if p.y < cy - 0.06 else 0.04

    def lay_on(q):
        """Put q 0.3 cm over the outermost cloth (cardigan or blouse panel) along the body normal."""
        loc, n, fi, dd = F.tree.find_nearest(q, 0.3)
        best = None
        for t in trees:
            hit = t.ray_cast(loc + n * 0.09, -n, 0.12)
            if hit[0] is not None:
                h = (hit[0] - loc).dot(n)
                if h > hlim(loc):     # a far surface (shoulder bulk of the cardigan): not the band under the leaf
                    continue
                if best is None or h > best:
                    best = h
        if best is None:
            best = 0.006
        return loc + n * (max(best, 0.004) + 0.003), n

    LEAF_W = 0.05
    for sg in (1, -1):
        A = np.linspace(7.0, 70.0, 15)
        K = 6
        G = []
        for a in A:
            ar = math.radians(sg * a)
            q0 = neck_pt(ar)
            out = Vector((math.sin(ar), -math.cos(ar), 0))
            W = LEAF_W * min(1.0, math.sqrt(max(0.0, (a - 6.0) / 16.0)))    # rounded front end
            W = max(W, 0.010) * float(np.interp(a, [45.0, 70.0], [1.0, 0.6]))   # narrows round to the back
            row = [q0 + Vector((0, 0, 0.004))]                                # small stand at the neck edge
            q = q0 + out * 0.006
            q, n = lay_on(q)
            row.append(q)
            step = (W - 0.006) / (K - 1)
            for k in range(2, K + 1):
                d = out * 0.55 + Vector((0, 0, -1)) * 0.45
                d = (d - n * d.dot(n)).normalized()
                q, n = lay_on(q + d * step)
                row.append(q)
            G.append(row)
        # the leaf is a flat piece of cloth: smooth the grid (no torn edge), then lay it on the cloth again
        G = np.array([[p[:] for p in row] for row in G])
        for _ in range(6):
            M = G.copy()
            M[1:-1, 1:] = (G[:-2, 1:] + G[2:, 1:] + 2 * G[1:-1, 1:]) / 4
            M[:, 1:-1] = (M[:, :-2] + M[:, 2:] + 2 * M[:, 1:-1]) / 4
            G[:, 1:] = M[:, 1:]
            for r in range(G.shape[0]):
                for k in range(1, G.shape[1]):
                    q = Vector(G[r, k]); loc, n, fi, dd = F.tree.find_nearest(q, 0.3)
                    best = 0.0
                    for t in trees:
                        hit = t.ray_cast(loc + n * 0.09, -n, 0.12)
                        if hit[0] is not None and (hit[0] - loc).dot(n) <= hlim(loc):
                            best = max(best, (hit[0] - loc).dot(n))
                    h = (q - loc).dot(n)
                    if h < best + 0.003:
                        G[r, k] = q + n * (best + 0.003 - h)
        rows = [[bm.verts.new(Vector(p)) for p in row] for row in G]
        for r in range(len(rows) - 1):
            for k in range(K):
                vs = (rows[r][k], rows[r + 1][k], rows[r + 1][k + 1], rows[r][k + 1])
                f = bm.faces.new(vs if sg > 0 else vs[::-1])
                f[lay] = 1; leaf_faces += 1
    bm.normal_update()
    flip = []
    for f in bm.faces:
        c = f.calc_center_median()
        loc, n, fi, dd = F.tree.find_nearest(c, 0.3)
        if loc is not None and f.normal.dot(c - loc) < 0:
            flip.append(f)
    if flip:
        bmesh.ops.reverse_faces(bm, faces=flip)
    bm.normal_update()
    add_rim(bm, width=0.003, depth=0.001)
    btree = BVHTree.FromBMesh(bm)
    cen = []
    for z in (zB + 0.025, zB + 0.055):
        hit = btree.ray_cast(Vector((0.0, -0.5, z)), Vector((0, 1, 0)))
        if hit[0] is not None:
            cen.append(hit[0])
    add_buttons(bm, btree, cen, 0.0045, 0.0018)
    ob = make_object("Maria_BlouseUC_v8", bm, arm, mats)
    bm.free()
    log("blouse: panel cols %d rows %d, leaves faces %d, pulled inside cardigan %d, buttons %d"
        % (len(xs), NZ, leaf_faces, nin, len(cen)))
    vm = (F.orig >= 0) & (lab == TRUNK) & (P[:, 2] > zbot - 0.06) & (P[:, 1] < cy + 0.02)
    used, T = region(F, vm)
    shell = (P[used].copy(), T.copy(), used)
    skin(ob, Wt, shell, F, L, kind="blouse")
    return ob, shell


def blouse_old(F, L, D, Wt, arm, mats):
    P, lab = F.P, F.lab
    xA, zB = D["xA"], D["zB"]
    rows = F.neck_rows
    loft_ok = np.zeros(len(P), bool)
    for r in rows[:3]:
        loft_ok[r] = True

    def g(c):
        x, y, z = c[0], c[1], c[2]
        gb = min(z - (float(neck_open_z(F, x, y)) - 0.05), 0.15 - abs(x))
        s = "l" if x > xA else "r"
        gc = min(float(v_width(D, z, s)) + 0.03 - abs(x - xA), z - (zB - 0.04), -y - 0.0)
        return max(gb, gc)
    gv = np.array([g(p) for p in P])
    vm = ((F.orig >= 0) | loft_ok) & (gv > -0.03) & (lab != ARM)
    used, T = region(F, vm)
    clear = np.full(len(P), 0.0045)

    def env(Q):
        src = np.ones(len(Q), bool)
        envelope(Q, src, Q, src, zB - 0.08, P[used, 2].max(), zB - 0.08, (1, 1, 1))
    Q = shape_shell(F, used, T, clear, [env], inflate_it=30)
    shell = (Q.copy(), T.copy(), used)
    bm = to_bmesh(Q, T)
    quads(bm)
    S.implicit_cut(bm, lambda c: -g(c))
    S.keep_largest(bm)
    orient_out(bm, F.tree)
    # flat collar from the neckline (top boundary loop): lies on the shoulders and chest, 0.35 cm over the blouse
    bm.verts.ensure_lookup_table()
    top = [e for e in bm.edges if e.is_boundary and all(v.co.z > float(neck_open_z(F, v.co.x, v.co.y)) - 0.004
                                                         for v in e.verts)]
    tv = {v for e in top for v in e.verts}
    nk = F.neck
    collar_faces = add_collar(bm, F, D, top, tv)
    orient_out(bm, F.tree)
    add_rim(bm, width=0.003, depth=0.001)
    btree = BVHTree.FromBMesh(bm)
    cen = []
    for z in np.linspace(zB + 0.03, zB + 0.11, 3):
        hit = btree.ray_cast(Vector((0.0, -0.5, z)), Vector((0, 1, 0)))
        if hit[0] is not None:
            cen.append(hit[0])
    add_buttons(bm, btree, cen, 0.0045, 0.0018)
    ob = make_object("Maria_BlouseUC_v8", bm, arm, mats)
    bm.free()
    skin(ob, Wt, shell, F, L, kind="blouse")
    return ob, shell


def add_collar(bm, F, D, top_edges, tv):
    """Flat collar: rows from the neckline outwards and down over the shoulders, at 0.75 cm off the skin."""
    nk = F.neck
    # make the face layer first: a new layer removes the python references to existing faces
    lay = bm.faces.layers.int.get("collar") or bm.faces.layers.int.new("collar")
    cy = nk["ring_c"].y
    tvl = list(tv)
    az = {v: math.degrees(math.atan2(v.co.x, -(v.co.y - cy))) for v in tvl}

    def width(a):
        a = abs(a)
        return 0.045 + 0.012 * min(1, max(0, (a - 20) / 40)) * (1 - min(1, max(0, (a - 100) / 60))) + \
            0.028 * max(0, 1 - a / 35)
    rows = {}
    K = 5
    for v in tvl:
        a = az[v]
        if abs(a) < 4.0:
            continue
        ar = math.radians(a)
        out = Vector((math.sin(ar), -math.cos(ar), 0))
        if abs(a) < 40:   # front: the points run down onto the chest, a little away from the centre
            d = (Vector((0, 0, -1)) * 1.0 + out * 0.35).normalized()
        else:
            d = (out * 1.0 + Vector((0, 0, -0.55))).normalized()
        W = width(a)
        row = [v]
        p = v.co.copy() + v.normal * 0.0035
        first = bm.verts.new(p); row.append(first)
        for k in range(1, K + 1):
            q = v.co + d * (W * k / K)
            for _ in range(3):
                loc, n, fi, dd = F.tree.find_nearest(q, 0.2)
                q = loc + n * 0.0075
            row.append(bm.verts.new(q))
        rows[v] = row
    faces = []
    for e in top_edges:
        a, b = e.verts
        if a in rows and b in rows:
            for k in range(1, K + 1):
                try:
                    f = bm.faces.new((rows[a][k], rows[b][k], rows[b][k + 1], rows[a][k + 1]))
                    faces.append(f)
                except ValueError:
                    pass
    # join the fold row to the neckline: share the neckline vertex (row 0 -> row 1 is a narrow fold strip)
    for e in top_edges:
        a, b = e.verts
        if a in rows and b in rows:
            try:
                faces.append(bm.faces.new((a, b, rows[b][1], rows[a][1])))
            except ValueError:
                pass
    for f in faces:
        f[lay] = 1
    log("collar faces", len(faces))
    return faces


# ----------------------------------------------------------------------------- skin (weights) per garment
def skin(ob, Wt, shell, F, L, kind, z_cut=None):
    Q, T, used = shell
    me = ob.data
    pts = np.array([v.co[:] for v in me.vertices])
    W = Wt.transfer(Q, T, used, pts)
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    E = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
    btn = np.zeros(len(pts), bool)
    for f in bm.faces:
        if f.material_index == 1:
            for v in f.verts:
                btn[v.index] = True
    bm.free()
    names = Wt.names
    col = lambda n: Wt.gi[n]
    armc = np.nonzero(Wt.fam == ARM)[0]
    legc = np.nonzero(Wt.fam == LEG)[0]
    clav = np.array([Wt.gi[n] for n in names if n.startswith("clavicle")])
    z = pts[:, 2]
    if kind == "cardigan":
        armw = W[:, armc].sum(1)
        trunk_panel = armw < 0.5
        # the side panel below the armpit follows the trunk (spine), not the upper arm or clavicle
        rows = np.nonzero(trunk_panel & (z < L["armpit_z"] + 0.01))[0]
        rows_hi = rows[z[rows] > L["waist_z"]]
        move_weight(W, np.concatenate([armc, clav]), col("spine_04"), rows_hi)
        rows_lo = rows[z[rows] <= L["waist_z"]]
        move_weight(W, np.concatenate([armc, clav]), col("spine_02"), rows_lo)
        # the hanging hem must not follow the thighs: keep 25 % of the thigh weight, move the rest to the pelvis
        rows = np.nonzero(trunk_panel & (z < L["hip_z"] + 0.06))[0]
        move_weight(W, legc, col("pelvis"), rows, keep=0.25)
    if kind == "trousers":
        # the lower leg tube hangs: calf only (no foot or toe weight)
        foot = np.array([Wt.gi[n] for n in names if n.startswith(("foot", "ball", "toe")) or "_toe" in n])
        if len(foot):
            for s in "lr":
                fs = np.array([Wt.gi[n] for n in names if n.endswith("_" + s) and
                               (n.startswith(("foot", "ball")) or "toe" in n)])
                cands = [n for n in ("calf_" + s, "calf_twist_02_" + s, "calf_twist_01_" + s) if n in Wt.gi]
                log("trousers calf target %s: %s" % (s, cands[:3]))
                if len(fs) and cands:
                    rows = np.nonzero(np.sign(pts[:, 0]) == (1 if s == "l" else -1))[0]
                    move_weight(W, fs, col(cands[0]), rows)
    if kind == "blouse":
        rows = np.arange(len(pts))
        # the body skin has no spine_05 group: the upper chest follows spine_04, as the body does
        move_weight(W, armc, col("spine_05" if "spine_05" in Wt.gi else "spine_04"), rows)
    adj = S.adjacency(len(pts), E)
    W = Wt.finish(W, adj, smooth_it=4)
    Wt.apply(ob, W)
    nz = (W > 0).sum(1)
    log("skin %s: verts %d, influences max %d mean %.1f, groups %d" % (ob.name, len(pts), nz.max(), nz.mean(),
                                                                       len(ob.vertex_groups)))
    ob["armw"] = W[:, armc].sum(1).tolist()
    ob["legw"] = W[:, legc].sum(1).tolist()
    return W


# ----------------------------------------------------------------------------- UV per garment
def _yc_table(P, mask, zb=0.02):
    z = P[mask, 2]; y = P[mask, 1]
    k = np.floor(z / zb).astype(int)
    T = {}
    for kk in np.unique(k):
        yy = y[k == kk]
        T[kk] = (yy.min() + yy.max()) / 2
    keys = np.array(sorted(T)); vals = np.array([T[x] for x in keys])
    return lambda zz: float(np.interp(zz / zb, keys + 0.5, vals))


def uv_cardigan(ob, L, D):
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices]); armw = np.array(ob["armw"])
    yc = _yc_table(P, armw < 0.5)
    ax = {}
    for s in "lr":
        sh, wr = L["sh_" + s], L["wr_" + s]
        u = (wr - sh).normalized()
        e1 = (Vector((0, 0, 1)) - u * u.z).normalized()
        ax[s] = (sh, u, e1, u.cross(e1))

    def part(f):
        a = sum(armw[v.index] for v in f.verts) / len(f.verts)
        c = f.calc_center_median()
        if a > 0.5:
            return "l" if c.x > 0 else "r"
        return None

    def panel(f, bm):
        if f.material_index == 1:
            return 9
        p = part(f)
        if p:
            return 1 if p == "l" else 2
        c = f.calc_center_median()
        if c.y < yc(c.z):
            return 3 if c.x > D["xA"] else 4
        return 5

    def seg_closest(p, a, b):
        ab = b - a
        t = max(0.0, min(1.0, (p - a).dot(ab) / ab.length_squared))
        return a + ab * t

    def arm_frame(p, s):
        """Continuous frame along the bent arm (upper arm -> forearm, blended over the elbow)."""
        sh, el, w = L["sh_" + s], L["el_" + s], L["wr_" + s]
        u1, u2 = (el - sh).normalized(), (w - el).normalized()
        bis = (u1 + u2).normalized()
        k = max(0.0, min(1.0, (p - el).dot(bis) / 0.06 + 0.5))
        c = seg_closest(p, sh, el).lerp(seg_closest(p, el, w), k)
        uu = u1.lerp(u2, k).normalized()
        e1 = (Vector((0, 0, 1)) - uu * uu.z).normalized()
        return c, e1, uu.cross(e1)

    def under(e, pid):
        if pid not in (1, 2):
            return False
        # seam = the boundary between faces on the two sides of the under-arm line (a continuous edge path)
        s = "l" if pid == 1 else "r"
        lf = e.link_faces
        if len(lf) != 2:
            return False
        a, b = [], []
        for f in lf:
            p = f.calc_center_median()
            c, e1, e2 = arm_frame(p, s)
            r = p - c
            a.append(r.dot(e2)); b.append(r.dot(e1))
        return (a[0] < 0) != (a[1] < 0) and b[0] < 0 and b[1] < 0

    def up(f, v):
        p = part(f)
        if p:
            sh, u, e1, e2 = ax[p]
            return -(v.co - sh).dot(u)
        return v.co.z
    return uv_panels(ob, panel, under, up)


def uv_trousers(ob, L):
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices])
    ycs = {sg: _yc_table(P, np.sign(P[:, 0]) == sg) for sg in (1, -1)}

    def panel(f, bm):
        c = f.calc_center_median()
        sg = 1 if c.x > 0 else -1
        fr = c.y < ycs[sg](c.z)
        return (1 if sg > 0 else 3) + (0 if fr else 1)
    return uv_panels(ob, panel, lambda e, p: False, lambda f, v: v.co.z)


def uv_blouse(ob, L, D):
    me = ob.data
    P = np.array([v.co[:] for v in me.vertices])
    yc = _yc_table(P, np.ones(len(P), bool))

    def panel(f, bm):
        if f.material_index == 1:
            return 9
        lay = bm.faces.layers.int.get("collar")
        if lay is not None and f[lay] == 1:
            return 6
        c = f.calc_center_median()
        if c.y < yc(c.z) or c.y < -0.02:
            return 3 if c.x > 0 else 4
        return 5

    def up(f, v):
        return v.co.z
    return uv_panels(ob, panel, lambda e, p: False, up)
