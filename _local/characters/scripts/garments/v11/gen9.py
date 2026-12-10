"""v9 garment generators: ease envelopes -> voxel union -> quadriflow quads -> clean cuts -> sim groups."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
import v8common as C
import v8shape as S
import v8garm as G
import v9lib as V
from v8shape import TRUNK, ARM, LEG
from v8common import log


def interp(z, table):
    zs = np.array([a for a, b in table]); ds = np.array([b for a, b in table])
    o = np.argsort(zs)
    return float(np.interp(z, zs[o], ds[o]))


def girth_offsets(zs, hulls, body_hulls, ease_table, dmin):
    """Per slice: Minkowski offset so that the garment girth = body girth + ease(z) (convex: +2*pi*d)."""
    out = []
    for z, H, B in zip(zs, hulls, body_hulls):
        target = S.perimeter(B) + interp(z, ease_table)
        d = max(dmin, (target - S.perimeter(H)) / (2 * math.pi))
        out.append(d)
    out = np.array(out)
    for _ in range(4):
        out[1:-1] = 0.25 * out[:-2] + 0.5 * out[1:-1] + 0.25 * out[2:]
    return out


def torso_solid(F, L, proxies, z_top, z_bot, ease_table, dmin, hang_from, hang=0.25, extra_pts=None):
    zs, hulls = V.torso_hulls(F, L, proxies, z_top, z_bot, None, hang=hang, hang_from=hang_from)
    if extra_pts is not None:                     # a lower layer (frozen) the slice must also clear
        hulls2 = []
        for z, H in zip(zs, hulls):
            m = np.abs(extra_pts[:, 2] - z) < 0.004
            if m.sum() > 3:
                H = S.hull2d(np.concatenate([H, extra_pts[m][:, :2]]))
            hulls2.append(H)
        hulls = hulls2
    nonarm = V.trunk_mask(F)
    bh = [V.hull_of(F.P[nonarm & (np.abs(F.P[:, 2] - z) < 0.004)][:, :2]) for z in zs]
    bh = [b if b is not None else h for b, h in zip(bh, hulls)]
    ds = girth_offsets(zs, hulls, bh, ease_table, dmin)
    off = [V.minkowski(h, d) for h, d in zip(hulls, ds)]
    rings = V.rings_from_hulls(off, zs)
    return rings, zs, ds


def cardigan_envelope(F, L, D, proxies, under_pts=None):
    hem = D["hem_z"]
    z_top = min(F.neck["ring_c"].z + 0.05, float(F.P[F.lab != ARM, 2].max()) - 0.006)
    log("cardigan z_top %.1f (body top %.1f)" % (z_top * 100, F.P[:, 2].max() * 100))
    ease = [(hem - 0.02, 0.10), (L["hip_z"], 0.10), (L["waist_z"], 0.12), (L["bust_z"], 0.11),   # r10 tried 0.135: bust ease only 7.4 -> 7.8 and the hem rib broke again; reverted
            (L["armpit_z"], 0.08), (L["acro_l"].z, 0.05), (z_top, 0.03)]
    rings, zs, ds = torso_solid(F, L, proxies, z_top, hem - 0.03, ease, 0.007, hang_from=L["bust_z"] + 0.01,
                                hang=0.22, extra_pts=under_pts)
    parts = [V.tube_mesh(rings)]

    def dsl(t, te, tw):                          # sleeve ease: upper arm +6 cm, elbow +7, forearm +5.5, cuff close
        return float(np.interp(t, [-0.03, 0.06, te, tw - 0.07, tw], [0.012, 0.0095, 0.011, 0.0088, 0.0055]))
    sl = {}
    for s in "lr":
        sh, el, wr, mid = V.arm_chain(L, s)
        tw = (el - sh).length + (wr - el).length
        R, ts, te, tw = V.sleeve_rings(F, L, s, dsl, t_end=tw + 0.01, t_start=-0.02)
        parts.append(V.tube_mesh(R))
        sl[s] = (R, ts, te, tw)
    ob = V.solid_object("CardiganEnv", parts)
    log("cardigan envelope: d(z) cm hem %.2f waist %.2f bust %.2f pit %.2f" % tuple(
        100 * ds[np.argmin(np.abs(zs - z))] for z in (hem, L["waist_z"], L["bust_z"], L["armpit_z"])))
    return ob, sl


def blouse_envelope(F, L, D, proxies, under_pts=None):
    hem = D["hem_z"] + 0.04
    z_top = min(F.neck["ring_c"].z + 0.05, float(F.P[F.lab != ARM, 2].max()) - 0.006)
    ease = [(hem - 0.02, 0.07), (L["waist_z"], 0.08), (L["bust_z"], 0.06), (L["armpit_z"], 0.05),
            (L["acro_l"].z, 0.03), (z_top, 0.02)]
    rings, zs, ds = torso_solid(F, L, proxies, z_top, hem - 0.03, ease, 0.004, hang_from=L["bust_z"] + 0.01,
                                hang=0.30, extra_pts=under_pts)
    parts = [V.tube_mesh(rings)]

    def dsl(t, te, tw):
        return float(np.interp(t, [-0.03, 0.06, te, tw - 0.07, tw], [0.007, 0.0055, 0.0065, 0.005, 0.003]))
    for s in "lr":
        sh, el, wr, mid = V.arm_chain(L, s)
        tw = (el - sh).length + (wr - el).length
        R, ts, te, tw = V.sleeve_rings(F, L, s, dsl, t_end=tw + 0.02, t_start=-0.02)
        parts.append(V.tube_mesh(R))
    ob = V.solid_object("BlouseEnv", parts)
    return ob


def cut_blouse(ob, F, L, D):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    V.plane_cut(bm, Vector((0, 0, D["hem_z"] + 0.04)), Vector((0, 0, -1)))
    for s in "lr":
        sh, el, wr, u = arm_axis(L, s)
        c0 = wr + u * (0.005 if s == "l" else -0.005)

        def fc(c, c0=c0, u=u, wr=wr):
            if (c - wr).length > 0.16:
                return -1.0
            return (c - c0).dot(u)
        S.implicit_cut(bm, fc, delete=True)
    nf = G.neck_field(D, F, air=D.get("blouse_neck_air", 0.009), dip=0.008, rise=1.5)
    S.implicit_cut(bm, nf, delete=True)
    S.keep_largest(bm)
    V.dissolve_slivers(bm, 0.003)
    V.smooth_boundary(bm, 6, 0.5)
    bm.to_mesh(ob.data); bm.free()
    log("blouse cut: verts %d faces %d" % (len(ob.data.vertices), len(ob.data.polygons)))


def trouser_envelope(F, L, D, proxies):
    """Upper tube (waist -> under the crotch) + two straight legs (thigh -> hem 2 cm over the floor)."""
    waist = L["waist_z"]
    D["tr_waist_z"] = waist
    D["tr_hem_z"] = L["floor"] + 0.02
    zc = L["crotch_z"]
    ease = [(waist + 0.01, 0.03), (waist - 0.04, 0.035), (L["hip_z"], 0.05), (zc, 0.06)]
    rings, zs, ds = torso_solid(F, L, proxies, waist + 0.012, zc - 0.035, ease, 0.004, hang_from=L["hip_z"],
                                hang=0.05)
    parts = [V.tube_mesh(rings)]
    P = F.P
    legm = V.trunk_mask(F)
    for s, sg in (("l", 1), ("r", -1)):
        an = L["an_" + s]
        zs2 = np.arange(zc + 0.02, D["tr_hem_z"] - 0.025, -0.005)
        hulls, bodyh, prev = [], [], None
        for z in zs2:
            m = legm & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < 0.004) & (np.abs(P[:, 0]) > 0.004)
            pts = P[m][:, :2] if z > an.z + 0.04 else np.zeros((0, 2))
            H = V.hull_of(pts) if len(pts) >= 3 else None
            B = H
            if prev is not None:
                Hc = V.contract(prev, prev.mean(0), 0.02 * 0.005)
                H = S.hull2d(np.concatenate([H, Hc])) if H is not None else Hc
            hulls.append(H); bodyh.append(B if B is not None else H); prev = H
        kn = L["kn_" + s].z
        out = []
        for z, H, B in zip(zs2, hulls, bodyh):
            tg = S.perimeter(B) + float(np.interp(z, [kn, zc], [0.08, 0.07]))
            tg = max(tg, float(np.interp(z, [D["tr_hem_z"], kn - 0.05, kn + 0.05], [0.43, 0.43, 0.0])))
            out.append(V.minkowski(H, max(0.005, (tg - S.perimeter(H)) / (2 * math.pi))))
        parts.append(V.tube_mesh(V.rings_from_hulls(out, zs2, smooth_c=10)))
    ob = V.solid_object("TrousersEnv", parts)
    return ob


def cut_trousers(ob, F, L, D):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    V.plane_cut(bm, Vector((0, 0, D["tr_waist_z"])), Vector((0, 0, 1)))
    V.plane_cut(bm, Vector((0, 0, D["tr_hem_z"])), Vector((0, 0, -1)))
    S.keep_largest(bm)
    V.dissolve_slivers(bm, 0.003)
    V.smooth_boundary(bm, 4, 0.5)
    bm.to_mesh(ob.data); bm.free()
    log("trousers cut: verts %d faces %d" % (len(ob.data.vertices), len(ob.data.polygons)))


def arm_axis(L, s):
    sh, el, wr, mid = V.arm_chain(L, s)
    return sh, el, wr, (wr - el).normalized()


def cut_cardigan(ob, F, L, D, cuff_back=0.005, cuff_back_r=0.015):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    # hem
    V.plane_cut(bm, Vector((0, 0, D["hem_z"])), Vector((0, 0, -1)))
    # cuffs (only near the hand)
    for s, back in (("l", cuff_back), ("r", cuff_back_r)):
        sh, el, wr, u = arm_axis(L, s)
        c0 = wr - u * back

        def fc(c, c0=c0, u=u, wr=wr):
            if (c - wr).length > 0.16:
                return -1.0
            return (c - c0).dot(u)
        S.implicit_cut(bm, fc, delete=True)
    # neck + V opening (front stays closed under the V point zB)
    nf = G.neck_field(D, F, air=D.get("cardigan_neck_air", 0.012), dip=0.012, rise=1.5)
    cy = F.neck["ring_c"].y

    def fv(c):
        a = nf(c)
        if c.z > D["zB"] and c.y < cy - 0.02:
            s = "l" if c.x >= 0 else "r"
            w = float(G.v_width(D, c.z, s))
            a = max(a, w - abs(c.x))
        return a
    S.implicit_cut(bm, fv, delete=True)
    S.keep_largest(bm)
    V.dissolve_slivers(bm, 0.003)
    V.smooth_boundary(bm, 6, 0.5)
    bm.to_mesh(ob.data); bm.free()
    log("cardigan cut: verts %d faces %d" % (len(ob.data.vertices), len(ob.data.polygons)))


def bnd_dist(ob, mask_fn=None):
    """Graph distance (m, along edges) from each vertex to the open border (optionally only borders with mask_fn)."""
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table()
    import heapq
    dist = np.full(len(bm.verts), 9.0)
    h = []
    for e in bm.edges:
        if e.is_boundary:
            for v in e.verts:
                if mask_fn is None or mask_fn(v.co):
                    if dist[v.index] > 0:
                        dist[v.index] = 0.0; h.append((0.0, v.index))
    heapq.heapify(h)
    while h:
        d, i = heapq.heappop(h)
        if d > dist[i] or d > 0.2:
            continue
        v = bm.verts[i]
        for e in v.link_edges:
            j = e.other_vert(v).index
            nd = d + e.calc_length()
            if nd < dist[j]:
                dist[j] = nd; heapq.heappush(h, (nd, j))
    bm.free()
    return dist
