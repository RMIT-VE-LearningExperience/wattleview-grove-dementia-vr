"""v10 garment generators (on top of gen9): measured neck ring, two-leg trousers with a crotch seam, foot-aware
trouser hem, sleeve-free cardigan envelope. Units metres. Front = -Y, her left = +X, up = +Z."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
import v8common as C
import v8shape as S
import v8garm as G
import v9lib as V
import gen9 as N
from v8shape import TRUNK, ARM, LEG
from v8common import log


# ----------------------------------------------------------------------------- neck ring (measured)
def measure_neck(F, apply=False):
    """Neck ring from the body's own top opening (neck base): centre, half widths, mean z. Replaces the fixed
    ellipse of make_fit in F.neck (the synthetic neck column of the fit body stays only for collision)."""
    NO = F.neck_open
    c = NO.mean(0)
    rx = float((NO[:, 0].max() - NO[:, 0].min()) / 2)
    ry = float((NO[:, 1].max() - NO[:, 1].min()) / 2)
    old = dict(F.neck)
    meas = dict(ring_c=Vector((0.0, float((NO[:, 1].max() + NO[:, 1].min()) / 2), float(c[2]))), rx=rx, ry=ry)
    F.neck_meas = meas
    if apply:
        F.neck.update(meas)
    log("neck ring applied=%s" % apply)
    log("neck ring measured: c %s rx %.1f ry %.1f cm (fit column was rx %.1f ry %.1f c %s)" % (
        [round(x * 100, 1) for x in meas["ring_c"]], rx * 100, ry * 100, old["rx"] * 100, old["ry"] * 100,
        [round(x * 100, 1) for x in old["ring_c"]]))
    return meas


def cut_blouse(ob, F, L, D, hem_z):
    """Blouse: hem tucked under the trouser waistband (hidden by the closed cardigan), cuffs at the wrist,
    neck at the measured ring + air."""
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    V.plane_cut(bm, Vector((0, 0, hem_z)), Vector((0, 0, -1)))
    for s in "lr":
        sh, el, wr, u = N.arm_axis(L, s)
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
    log("blouse cut: hem %.1f verts %d faces %d" % (hem_z * 100, len(ob.data.vertices), len(ob.data.polygons)))


# ----------------------------------------------------------------------------- trousers
def _leg_hull(F, z, sg, h=0.004):
    P = F.P
    m = V.trunk_mask(F) & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < h) & (np.abs(P[:, 0]) > 0.004)
    pts = P[m][:, :2]
    return V.hull_of(pts) if len(pts) >= 3 else None


def _offset_to(H, girth):
    return V.minkowski(H, max(0.004, (girth - S.perimeter(H)) / (2 * math.pi)))


def trouser_envelope(F, L, D, proxies, thigh_ease=0.05, knee_girth=0.42, gap=0.005):
    # r7: thigh_ease 0.07 -> 0.05, crotch-cap ease 0.055/0.06 -> 0.04/0.035, hip hang 0.05 -> 0.03
    # (measured thigh ease was 13-15 cm and the seat / crotch hung low)
    """Hip tube (waist -> 3 cm under the crotch, capped) + two separate straight legs whose inner sides stay
    `gap` off the centre plane. The voxel union then closes only where the hip tube is: the cap under the crotch
    becomes the crotch seam, and the legs stay two tubes below it."""
    waist = L["waist_z"]
    D["tr_waist_z"] = waist
    zc = L["crotch_z"]
    fl = L["floor"]
    ease = [(waist + 0.01, 0.03), (waist - 0.04, 0.035), (L["hip_z"], 0.05), (zc + 0.03, 0.04), (zc - 0.03, 0.035)]
    rings, zs, ds = N.torso_solid(F, L, proxies, waist + 0.012, zc - 0.03, ease, 0.004, hang_from=L["hip_z"],
                                  hang=0.03)
    parts = [V.tube_mesh(rings)]
    info = {}
    for s, sg in (("l", 1), ("r", -1)):
        kn, an = L["kn_" + s], L["an_" + s]
        z_top = zc + 0.01
        zs2 = np.arange(z_top, fl - 0.005, -0.005)
        Htop = _leg_hull(F, zc - 0.02, sg)
        Hkn = _leg_hull(F, kn.z, sg)
        g_top = S.perimeter(Htop) + thigh_ease
        g_kn = max(knee_girth, S.perimeter(Hkn) + 0.04)
        Kshape = _offset_to(Hkn, g_kn)
        out = []
        for z in zs2:
            B = _leg_hull(F, z, sg) if z > an.z + 0.06 else None
            if z >= kn.z:
                t = (z - kn.z) / max(1e-6, (zc - 0.02 - kn.z))
                g = g_kn + (g_top - g_kn) * min(1.0, t)
                if B is None:
                    B = Hkn
                g = max(g, S.perimeter(B) + 0.04)
                H = _offset_to(B, g)
            else:                                   # straight leg: the knee ring falls plumb to the hem
                H = Kshape
                if B is not None:
                    Bc = V.minkowski(B, 0.008)
                    H = S.hull2d(np.concatenate([H, Bc]))
            out.append(H)
        R = V.rings_from_hulls(out, zs2, smooth_c=10)
        X = R[:, :, 0]
        R[:, :, 0] = sg * np.maximum(sg * X, gap)
        parts.append(V.tube_mesh(R))
        info[s] = {"thigh_body_cm": round(S.perimeter(Htop) * 100, 1), "thigh_target_cm": round(g_top * 100, 1),
                   "knee_body_cm": round(S.perimeter(Hkn) * 100, 1), "knee_target_cm": round(g_kn * 100, 1)}
    log("trouser envelope legs %s" % info)
    ob = V.solid_object("TrousersEnv", parts)
    return ob, info


def foot_cut_field(F, L, base=0.02, clear=0.01, cell=0.004, rad=0.015):   # r11 tried clear 0.022 / rad 0.022: hem still on the foot top, hem girth 34.8 -> 32.0; reverted
    """Hem line as a height field over the floor: floor + base, raised over the foot to the foot top + clear.
    Returns fn(c) > 0 below the hem (delete)."""
    P = F.P
    fl = L["floor"]
    m = (F.lab == LEG) & (P[:, 2] < max(L["an_l"].z, L["an_r"].z) + 0.03)
    Q = P[m]
    x0, y0 = Q[:, 0].min() - 0.05, Q[:, 1].min() - 0.05
    nx = int((Q[:, 0].max() + 0.05 - x0) / cell) + 1
    ny = int((Q[:, 1].max() + 0.05 - y0) / cell) + 1
    Hf = np.full((nx, ny), fl + base)
    r = int(math.ceil(rad / cell))
    ix = ((Q[:, 0] - x0) / cell).astype(int); iy = ((Q[:, 1] - y0) / cell).astype(int)
    for dx in range(-r, r + 1):
        for dy in range(-r, r + 1):
            if dx * dx + dy * dy > r * r:
                continue
            jx, jy = np.clip(ix + dx, 0, nx - 1), np.clip(iy + dy, 0, ny - 1)
            np.maximum.at(Hf, (jx, jy), Q[:, 2] + clear)
    for _ in range(4):                                   # soften the line
        Hp = np.pad(Hf, 1, mode='edge')
        Hf = np.maximum(Hf * 0.0 + fl + base, (Hp[:-2, 1:-1] + Hp[2:, 1:-1] + Hp[1:-1, :-2] + Hp[1:-1, 2:] + 2 * Hf) / 6)

    def zc(x, y):
        i = int((x - x0) / cell); j = int((y - y0) / cell)
        if i < 0 or j < 0 or i >= nx or j >= ny:
            return fl + base
        return float(Hf[i, j])

    def fn(c):
        if c.z > fl + 0.25:
            return -1.0
        return zc(c.x, c.y) - c.z
    return fn, zc


def cut_trousers(ob, F, L, D):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    V.plane_cut(bm, Vector((0, 0, D["tr_waist_z"])), Vector((0, 0, 1)))
    fn, zc = foot_cut_field(F, L)
    S.implicit_cut(bm, fn, delete=True)
    S.keep_largest(bm)
    V.dissolve_slivers(bm, 0.003)
    V.smooth_boundary(bm, 4, 0.5)
    nl = len(V.boundary_loops(bm))
    bm.to_mesh(ob.data); bm.free()
    log("trousers cut: verts %d faces %d, open loops %d (expect 3: waist + 2 hems)" % (
        len(ob.data.vertices), len(ob.data.polygons), nl))
    return nl
