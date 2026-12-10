"""v8: fit body (welded, holes closed, neck filled), landmarks, envelope tools, implicit cuts, remesh."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from v8common import log, new_obj, select_only

ARM_KEYS = ("upperarm", "lowerarm", "hand", "thumb", "index", "middle", "ring", "pinky")
LEG_KEYS = ("thigh", "calf", "foot", "ball", "toe")
TRUNK, ARM, LEG = 0, 1, 2


def fam(name):
    n = name.lower()
    if any(k in n for k in ARM_KEYS):
        return ARM
    if any(k in n for k in LEG_KEYS):
        return LEG
    return TRUNK


# ----------------------------------------------------------------------------- fit body
class Fit:
    """Closed rest-pose body for fitting. Arrays: P (n,3), N (n,3) normals, lab (n), side (n: +1 left, -1 right, 0),
    W list of {group: weight} (body weights of the source vertex), tris (m,3), edges (k,2)."""


def body_weights(body):
    names = [vg.name for vg in body.vertex_groups]
    W = []
    for v in body.data.vertices:
        W.append({names[g.group]: g.weight for g in v.groups if g.weight > 0.0})
    return W


def make_fit(body, arm):
    me = body.data
    BW = body_weights(body)
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.int.new("orig")
    for v in bm.verts:
        v[lay] = v.index
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0002)
    # boundary loops
    bnd = [e for e in bm.edges if e.is_boundary]
    seen, loops = set(), []
    for e in bnd:
        if e in seen:
            continue
        comp, stack = [], [e]
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x); comp.append(x)
            for v in x.verts:
                for y in v.link_edges:
                    if y.is_boundary and y not in seen:
                        stack.append(y)
        loops.append(comp)
    neck = max(loops, key=lambda c: (sum(v.co.z for x in c for v in x.verts) / (2 * len(c)) > 1.0) * len(c))
    for c in loops:
        if c is not neck:
            bmesh.ops.holes_fill(bm, edges=c, sides=0)
    # order the neck loop
    vs = {v for x in neck for v in x.verts}
    start = next(iter(vs)); order = [start]; prev = None
    while True:
        cur = order[-1]
        nxt = [e.other_vert(cur) for e in cur.link_edges if e.is_boundary and e.other_vert(cur) is not prev]
        nxt = [n for n in nxt if n in vs]
        if not nxt or nxt[0] is start:
            break
        prev = cur; order.append(nxt[0])
    nb = arm.matrix_world @ arm.data.bones["neck_01"].head_local
    hd = arm.matrix_world @ arm.data.bones["head"].head_local
    # neck column: old woman, circumference ~34 cm; axis leans forward a little toward the head
    ring_c = Vector((0.0, nb.y - 0.014, nb.z - 0.010))
    axis = (hd - nb).normalized()
    rx, ry = 0.053, 0.056
    K = 6
    newv = {}       # vert -> (t, boundary orig index)
    rows = [order]
    m = len(order)
    # make sure the loop runs counter-clockwise seen from above (consistent faces)
    area = sum(order[i].co.x * order[(i + 1) % m].co.y - order[(i + 1) % m].co.x * order[i].co.y for i in range(m))
    if area < 0:
        order.reverse(); rows = [order]
    targets, tans, Ds = [], [], []
    for b in order:
        az = math.atan2(b.co.x, -(b.co.y - ring_c.y))
        n = ring_c + Vector((rx * math.sin(az), -ry * math.cos(az), 0.0))
        inner = [e.other_vert(b) for e in b.link_edges if not e.is_boundary]
        tb = Vector((0, 0, 0))
        for v in inner:
            tb += (b.co - v.co).normalized()
        tb = tb.normalized() if tb.length > 1e-6 else axis
        targets.append(n); tans.append(tb); Ds.append((n - b.co).length)
    for k in range(1, K + 1):
        t = k / K
        h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
        row = []
        for b, n, tb, D in zip(order, targets, tans, Ds):
            p = h00 * b.co + h10 * tb * D * 0.9 + h01 * n + h11 * axis * D * 0.9
            v = bm.verts.new(p); v[lay] = -1; newv[v] = (t, b[lay]); row.append(v)
        rows.append(row)
    # neck column above the ring
    for j in range(1, 5):
        row = []
        for n in targets:
            v = bm.verts.new(n + axis * 0.02 * j); v[lay] = -1; newv[v] = (1.0 + j * 0.25, -1); row.append(v)
        rows.append(row)
    for a, b in zip(rows[:-1], rows[1:]):
        for i in range(m):
            bm.faces.new((a[i], a[(i + 1) % m], b[(i + 1) % m], b[i]))
    top = rows[-1]
    c = bm.verts.new(sum((v.co for v in top), Vector()) / m); c[lay] = -1; newv[c] = (2.0, -1)
    for i in range(m):
        bm.faces.new((top[i], top[(i + 1) % m], c))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    nb_e = sum(1 for e in bm.edges if e.is_boundary)
    F = Fit()
    F.P = np.array([v.co[:] for v in bm.verts])
    F.N = np.array([v.normal[:] for v in bm.verts])
    F.orig = np.array([v[lay] for v in bm.verts])
    F.tris = np.array([[v.index for v in f.verts] for f in bm.faces])
    F.edges = np.array([[e.verts[0].index, e.verts[1].index] for e in bm.edges])
    W, lab, side = [], [], []
    for v in bm.verts:
        o = v[lay]
        if o >= 0:
            w = BW[o]
        else:
            t, bo = newv[v]
            tt = min(1.0, t)
            w = {}
            if bo >= 0 and tt < 1.0:
                for g, x in BW[bo].items():
                    w[g] = w.get(g, 0) + x * (1 - tt)
            if t <= 1.0:
                w["neck_01"] = w.get("neck_01", 0) + tt
            else:
                f2 = min(1.0, t - 1.0)
                w["neck_01"] = 1 - f2; w["neck_02"] = f2
        W.append(w)
        if w:
            g = max(w, key=w.get)
            lab.append(fam(g))
            side.append(1 if g.endswith("_l") else (-1 if g.endswith("_r") else 0))
        else:
            lab.append(TRUNK); side.append(0)
    F.W, F.lab, F.side = W, np.array(lab), np.array(side)
    for i in range(len(F.P)):
        if F.side[i] == 0 and F.lab[i] != TRUNK:
            F.side[i] = 1 if F.P[i, 0] > 0 else -1
    F.bm = bm
    F.tree = BVHTree.FromBMesh(bm)
    F.neck = dict(ring_c=ring_c, axis=axis, rx=rx, ry=ry)
    F.neck_open = np.array([v.co[:] for v in order])
    F.neck_rows = [[v.index for v in r] for r in rows]
    log("fit body: verts %d tris %d open edges %d neck loop %d, labels trunk/arm/leg %s" %
        (len(F.P), len(F.tris), nb_e, m, np.bincount(F.lab).tolist()))
    return F


# ----------------------------------------------------------------------------- 2D hull + polar envelope
def hull2d(pts):
    pts = sorted(set(map(tuple, np.round(pts, 6))))
    if len(pts) < 3:
        return np.array(pts)

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return np.array(lo[:-1] + up[:-1])


def hull_radius(H, c, ang):
    """Distance from c along directions ang (radians, 0 = -Y front, +90 = +X) to the convex polygon H."""
    d = np.stack([np.sin(ang), -np.cos(ang)], 1)          # (n,2)
    A = H - c; B = np.roll(H, -1, 0) - c                  # edges A->B (m,2)
    E = B - A
    # solve c + t d = A + u E  ->  t d - u E = A
    den = d[:, None, 0] * (-E[None, :, 1]) - d[:, None, 1] * (-E[None, :, 0])
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (A[None, :, 0] * (-E[None, :, 1]) - A[None, :, 1] * (-E[None, :, 0])) / den
        u = (d[:, None, 0] * A[None, :, 1] - d[:, None, 1] * A[None, :, 0]) / den
    ok = (u >= -1e-9) & (u <= 1 + 1e-9) & (t > 0) & np.isfinite(t)
    t = np.where(ok, t, np.inf)
    r = t.min(1)
    r[~np.isfinite(r)] = 0
    return r


def perimeter(H):
    return float(np.linalg.norm(np.roll(H, -1, 0) - H, axis=1).sum()) if len(H) > 2 else 0.0


def az_of(xy, c):
    return np.arctan2(xy[:, 0] - c[0], -(xy[:, 1] - c[1]))


# ----------------------------------------------------------------------------- landmarks
def measure(F, arm):
    P, lab = F.P, F.lab
    AW = arm.matrix_world
    bh = lambda n: AW @ arm.data.bones[n].head_local
    L = {"floor": float(P[:, 2].min())}
    for s in "lr":
        for k, n in (("sh", "upperarm"), ("el", "lowerarm"), ("wr", "hand"), ("hip", "thigh"), ("kn", "calf"),
                     ("an", "foot"), ("mid", "middle_01")):
            L[f"{k}_{s}"] = bh(f"{n}_{s}")
    L["neck_01"], L["head"] = bh("neck_01"), bh("head")
    nonarm = lab != ARM
    # crotch: lowest midline point of the trunk/legs
    mid = nonarm & (np.abs(P[:, 0]) < 0.006) & (P[:, 2] > 0.4) & (P[:, 2] < 0.85)
    L["crotch_z"] = float(P[mid, 2].min())

    def slice_(z, h=0.005, mask=None):
        m = nonarm & (np.abs(P[:, 2] - z) < h)
        if mask is not None:
            m &= mask
        return P[m]
    # hip: widest between crotch and crotch + 20 cm
    best = None
    for z in np.arange(L["crotch_z"] + 0.01, L["hip_l"].z + 0.03, 0.005):
        S = slice_(z)
        if len(S) < 10:
            continue
        w = perimeter(hull2d(S[:, :2]))
        if best is None or w > best[1]:
            best = (z, w)
    L["hip_z"] = float(best[0])
    S = slice_(L["hip_z"]); L["hip_w"] = float(S[:, 0].ptp()); L["hip_g"] = float(best[1])
    # bust apex: most forward trunk point, z 0.95 .. 1.15
    m = (lab == TRUNK) & (P[:, 2] > 0.95) & (P[:, 2] < 1.15) & (np.abs(P[:, 0]) < 0.15)
    i = np.argmin(np.where(m, P[:, 1], 9))
    L["bust"] = Vector(P[i]); L["bust_z"] = float(P[i, 2])
    # waist: smallest trunk girth (hull perimeter) between hip + 8 cm and bust - 12 cm
    log("crotch %.3f hip %.3f bust %.3f" % (L["crotch_z"], L["hip_z"], L["bust_z"]))
    best = None
    for z in np.arange(L["hip_z"] + 0.08, L["bust_z"] - 0.08, 0.005):
        S = slice_(z)
        if len(S) < 10:
            continue
        g = perimeter(hull2d(S[:, :2]))
        if best is None or g < best[1]:
            best = (z, g)
    L["waist_z"], L["waist_g"] = float(best[0]), float(best[1])
    # armpit: highest z where the trunk slice and the arm verts are separated by > 1 cm at the side
    for s, sg in (("l", 1), ("r", -1)):
        za = None
        for z in np.arange(1.15, 0.95, -0.005):
            A = P[(lab == ARM) & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < 0.004)]
            T = P[(lab == TRUNK) & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < 0.004)]
            if len(A) and len(T):
                gap = np.abs(A[:, 0]).min() - np.abs(T[:, 0]).max()
                if gap > 0.01:
                    za = z; break
        L[f"armpit_z_{s}"] = float(za)
    L["armpit_z"] = (L["armpit_z_l"] + L["armpit_z_r"]) / 2
    # acromion: top of the shoulder 2.5 cm outside the shoulder joint
    for s, sg in (("l", 1), ("r", -1)):
        x = L[f"sh_{s}"].x + sg * 0.025
        m = (np.abs(P[:, 0] - x) < 0.006) & (np.abs(P[:, 1] - L[f"sh_{s}"].y) < 0.04) & (F.orig >= 0)
        i = np.argmax(np.where(m, P[:, 2], -9))
        L[f"acro_{s}"] = Vector(P[i])
    # neck point: neck base at the side (on the neck ring, 75 deg from front)
    nk = F.neck
    NO = F.neck_open                                     # (m,3) body neck opening loop
    naz = np.degrees(np.arctan2(NO[:, 0], -(NO[:, 1] - nk["ring_c"].y)))
    F.neck_open_az = naz
    for s, sg in (("l", 1), ("r", -1)):
        i = int(np.argmin(np.abs(naz - 80 * sg)))
        L[f"neckpt_{s}"] = Vector(NO[i])
    # widths
    L["deltoid_w"] = float(P[(np.abs(P[:, 2] - (L["sh_l"].z - 0.04)) < 0.01), 0].ptp())
    log("landmarks (cm, floor %.1f): crotch %.1f hip %.1f (w %.1f) waist %.1f (girth %.1f) bust %.1f armpit %.1f acromion %s"
        % (L["floor"] * 100, L["crotch_z"] * 100, L["hip_z"] * 100, L["hip_w"] * 100, L["waist_z"] * 100,
           L["waist_g"] * 100, L["bust_z"] * 100, L["armpit_z"] * 100, [round(c * 100, 1) for c in L["acro_l"]]))
    return L


# ----------------------------------------------------------------------------- mesh ops on arrays
def adjacency(nv, edges):
    i, j = edges[:, 0], edges[:, 1]
    deg = np.bincount(np.concatenate([i, j]), minlength=nv).astype(float)
    return i, j, np.maximum(deg, 1)


def nbr_mean(Q, adj):
    i, j, deg = adj
    S = np.zeros_like(Q)
    np.add.at(S, i, Q[j]); np.add.at(S, j, Q[i])
    return S / deg[:, None]


def vertex_normals(Q, tris):
    a, b, c = Q[tris[:, 0]], Q[tris[:, 1]], Q[tris[:, 2]]
    fn = np.cross(b - a, c - a)
    N = np.zeros_like(Q)
    for k in range(3):
        np.add.at(N, tris[:, k], fn)
    n = np.linalg.norm(N, axis=1, keepdims=True)
    return N / np.maximum(n, 1e-12)


def clamp_clearance(Q, tree, cmin, mask=None):
    """Push points that are closer than cmin (or inside) out along the nearest-face normal of `tree`."""
    moved = 0
    idx = range(len(Q)) if mask is None else np.nonzero(mask)[0]
    for k in idx:
        p = Vector(Q[k])
        loc, n, fi, d = tree.find_nearest(p, 0.3)
        if loc is None:
            continue
        s = (p - loc).dot(n)
        c = cmin[k] if hasattr(cmin, "__len__") else cmin
        if s < c:
            Q[k] = (loc + n * c)[:]
            moved += 1
    return moved


def tri_tree(Q, tris):
    return BVHTree.FromPolygons([Vector(q) for q in Q], [tuple(int(i) for i in t) for t in tris])


# ----------------------------------------------------------------------------- implicit cut on a bmesh
def implicit_cut(bm, fn, delete=True, split_mask=None, eps=1e-7, snap=0.0):
    """Cut bm along fn(co)=0 (fn on a Vector). delete=True: remove faces with fn>0.
    delete=False: split the mesh along the cut line where split_mask(co) is True (a slit).
    snap > 0 (clean mode, triangles): a vertex closer than snap (edge fraction) to the crossing moves onto the
    cut line instead of a split, so the border is one clean loop without slivers."""
    if snap > 0:
        return _implicit_cut_clean(bm, fn, delete, snap)
    val = {v: fn(v.co) for v in bm.verts}
    for v in val:
        if abs(val[v]) < eps:
            val[v] = -eps
    new = set()
    for e in list(bm.edges):
        a, b = e.verts
        fa, fb = val[a], val[b]
        if (fa < 0) != (fb < 0):
            if not delete and split_mask is not None and not (split_mask(a.co) and split_mask(b.co)):
                continue
            t = fa / (fa - fb)
            ne, nv = bmesh.utils.edge_split(e, a, t)
            val[nv] = 0.0
            new.add(nv)
    cut_edges = []
    for f in list(bm.faces):
        nv = [v for v in f.verts if v in new]
        if len(nv) == 2:
            if any(e.other_vert(nv[0]) is nv[1] for e in nv[0].link_edges):
                continue
            try:
                f2, le = bmesh.utils.face_split(f, nv[0], nv[1])
                cut_edges.append(le.edge if hasattr(le, "edge") else le)
            except Exception:
                pass
    if delete:
        kill = []
        for f in bm.faces:
            s = sum(val[v] for v in f.verts)
            if s > 0:
                kill.append(f)
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        # loose verts
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    else:
        es = [e for e in cut_edges if e.is_valid and e.verts[0] in new and e.verts[1] in new]
        bmesh.ops.split_edges(bm, edges=es)
    return len(new)


def _implicit_cut_clean(bm, fn, delete, snap):
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    val = {v: fn(v.co) for v in bm.verts}
    # 1) snap: a vert near a crossing moves onto the zero line (best crossing per vert)
    best = {}
    for e in bm.edges:
        a, b = e.verts
        fa, fb = val[a], val[b]
        if fa * fb < 0:
            t = fa / (fa - fb)
            for v, tt, o in ((a, t, b), (b, 1 - t, a)):
                if tt < snap and (v not in best or tt < best[v][0]):
                    best[v] = (tt, v.co.lerp(o.co, tt))
    for v, (tt, p) in best.items():
        v.co = p
    for v in best:
        val[v] = 0.0
    # refine: one Newton-like correction along the gradient is not needed for linear-ish fields; re-evaluate
    for v in bm.verts:
        if v not in best:
            val[v] = fn(v.co)
            if abs(val[v]) < 1e-9:
                val[v] = 0.0
    # 2) split the remaining strict crossings
    on = {v for v in bm.verts if val[v] == 0.0}
    for e in list(bm.edges):
        a, b = e.verts
        fa, fb = val[a], val[b]
        if fa * fb < 0:
            t = fa / (fa - fb)
            ne, nv = bmesh.utils.edge_split(e, a, t)
            val[nv] = 0.0
            on.add(nv)
    for f in list(bm.faces):
        nv = [v for v in f.verts if v in on]
        if len(nv) == 2 and len(f.verts) > 3:
            if any(e.other_vert(nv[0]) is nv[1] for e in nv[0].link_edges):
                continue
            try:
                bmesh.utils.face_split(f, nv[0], nv[1])
            except Exception:
                pass
    if delete:
        kill = [f for f in bm.faces if any(val[v] > 0 for v in f.verts)]
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    return len(on)


def keep_largest(bm):
    seen, comps = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        comp, st = [], [f]
        while st:
            x = st.pop()
            if x in seen:
                continue
            seen.add(x); comp.append(x)
            for e in x.edges:
                for g in e.link_faces:
                    if g not in seen:
                        st.append(g)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    kill = [f for c in comps[1:] for f in c]
    if kill:
        bmesh.ops.delete(bm, geom=kill, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    return [len(c) for c in comps]


def quad_remesh(ob, edge):
    select_only(ob)
    nf0 = len(ob.data.polygons)
    r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=False, use_preserve_sharp=False, use_preserve_boundary=True,
                                         preserve_attributes=False, smooth_normals=False, mode='EDGE',
                                         target_edge_length=edge, seed=3)
    log("quadriflow", ob.name, r, "faces", nf0, "->", len(ob.data.polygons))
    return r
