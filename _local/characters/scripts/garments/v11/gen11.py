"""v11 procedural trousers (no cloth sim). Units metres. Front = -Y, her left = +X, up = +Z.
Per leg: polar rings round a fitted leg centre line. Body radius from the slice hull (pelvis half above the crotch,
leg below), plus ease; the cloth falls from the widest point above (per-direction slope: back and outer side fall
nearly plumb, the inner side follows the body); below the knee a straight leg (knee girth -> hem girth).
The two half tubes overlap above the crotch (voxel union = one pelvis), and separate below it through a smooth
crotch transition. Hem: one horizontal ring `hem_h` over the floor."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector
import v8common as C
import v8shape as S
import v9lib as V
from v8shape import TRUNK, ARM, LEG
from v8common import log

NAZ = 96
AZ = np.linspace(-np.pi, np.pi, NAZ, endpoint=False)
DX, DY = np.sin(AZ), -np.cos(AZ)


def _ring_girth(c, r):
    X = c[0] + r * DX; Y = c[1] + r * DY
    return float(np.hypot(np.diff(np.append(X, X[0])), np.diff(np.append(Y, Y[0]))).sum())


def _smooth_az(r, it=2):
    for _ in range(it):
        r = 0.25 * np.roll(r, 1) + 0.5 * r + 0.25 * np.roll(r, -1)
    return r


def trousers_proc(F, L, D, A):
    P = F.P
    tm = V.trunk_mask(F)
    waist, zc, fl = L["waist_z"], L["crotch_z"], L["floor"]
    hem_h = float(A.get("hem_h", 0.06))
    hem_z = fl + hem_h
    D["tr_waist_z"] = waist
    D["tr_hem_z"] = hem_z
    knee_g = float(A.get("knee_g", 0.42)); hem_g = float(A.get("hem_g", 0.40))
    ov = 0.012                                   # half tubes overlap past the centre plane above the crotch
    gap = float(A.get("leg_gap", 0.003))
    z_x = zc - float(A.get("crotch_drop", 0.012))   # trouser crotch point
    # radial ease (m) by height: waistband snug, hip, seat, thigh
    ez = [(waist + 0.02, 0.004), (waist - 0.03, 0.006), (L["hip_z"], float(A.get("hip_e", 0.007))),
          (zc, 0.010), (zc - 0.06, 0.012), (L["kn_l"].z, 0.010)]
    ezz = np.array([a for a, b in ez]); eze = np.array([b for a, b in ez]); o = np.argsort(ezz)
    ease_of = lambda z: float(np.interp(z, ezz[o], eze[o]))
    zs = np.arange(waist + 0.015, hem_z - 0.012, -0.005)
    parts, info = [], {}
    for s, sg in (("l", 1), ("r", -1)):
        kn, an = L["kn_" + s], L["an_" + s]
        # centre line: least squares over leg slice centroids (thigh -> just over the ankle)
        cz, cxy = [], []
        for z in np.arange(an.z + 0.10, zc - 0.04, 0.01):
            m = tm & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < 0.004) & (np.abs(P[:, 0]) > 0.004)
            if m.sum() > 8:
                H = V.hull_of(P[m][:, :2]); cz.append(z); cxy.append(H.mean(0))
        cz = np.array(cz); cxy = np.array(cxy)
        kx = np.polyfit(cz, cxy[:, 0], 1); ky = np.polyfit(cz, cxy[:, 1], 1)
        cen = lambda z: np.array([np.polyval(kx, z), np.polyval(ky, z)])
        # hem slice (ankle + foot at the hem height) must sit inside the hem ring
        mh = (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - hem_z) < 0.006) & (F.lab == LEG)
        Hh = V.hull_of(P[mh][:, :2])
        ch = 0.5 * (Hh.min(0) + Hh.max(0)) if Hh is not None else cen(hem_z)
        rh_need = float(np.max(np.linalg.norm(Hh - ch, axis=1))) + 0.008 if Hh is not None else 0
        # straight leg below the knee: centre line from the knee centre to the hem centre
        ck = cen(kn.z)
        cen2 = lambda z: ck + (ch - ck) * np.clip((kn.z - z) / (kn.z - hem_z), 0, 1) if z < kn.z else cen(z)
        f = np.cos(AZ); oo = sg * np.sin(AZ)
        wf, wb, wo, wi = np.maximum(f, 0) ** 2, np.maximum(-f, 0) ** 2, np.maximum(oo, 0) ** 2, np.maximum(-oo, 0) ** 2
        sl = (wf * float(A.get("sl_f", 0.30)) + wb * float(A.get("sl_b", 0.16)) + wo * float(A.get("sl_o", 0.12))
              + wi * 1.5) / (wf + wb + wo + wi)
        R, C2, BB, XIN = [], [], [], []
        prev = None
        knee_ring = None
        for z in zs:
            c = cen2(z)
            if z > z_x + 0.03:
                m = tm & (np.abs(P[:, 2] - z) < 0.004)
            else:
                m = tm & (np.sign(P[:, 0]) == sg) & (np.abs(P[:, 2] - z) < 0.010) & (np.abs(P[:, 0]) > 0.004)
            pts = P[m][:, :2]
            H = V.hull_of(pts) if len(pts) > 5 else None
            b = S.hull_radius(H, c, AZ) if H is not None else np.zeros(NAZ)
            # inner limit: plane x = sg * xin(z) (negative = past the centre plane: overlap)
            t = np.clip((z_x + 0.012 - z) / 0.03, 0, 1); t = t * t * (3 - 2 * t)
            xin = -ov + (gap + ov) * t
            g = b + ease_of(z) * (0.55 + 0.45 * (1 - wi / (wf + wb + wo + wi)))
            if prev is not None and z < waist - 0.02:
                g = np.maximum(g, prev - sl * 0.005)
            # inner plane clip (after ease)
            den = sg * DX
            with np.errstate(divide='ignore', invalid='ignore'):
                rp = np.where(den < -1e-6, (sg * c[0] - xin) / (-den), np.inf)
            g = np.minimum(g, rp)
            prev = g
            R.append(g); C2.append(c); BB.append(b); XIN.append(xin)
        R = np.array(R); C2 = np.array(C2); BB = np.array(BB)
        clear = float(A.get("leg_clear", 0.010))
        # straight leg: a cone from the top of the leg (just under the crotch) to the knee, then knee -> hem
        it = int(np.argmin(np.abs(zs - (z_x - 0.03)))); ik = int(np.argmin(np.abs(zs - kn.z)))
        kr = R[ik] * knee_g / _ring_girth(C2[ik], R[ik])
        kr = np.maximum(kr, BB[ik] + clear)
        for i in range(it + 1, len(zs)):
            z = zs[i]; c = C2[i]
            if i <= ik:
                t = (zs[it] - z) / (zs[it] - zs[ik])
                g = (1 - t) * R[it] + t * kr
                gg = _ring_girth(c, g)
            else:
                tt = np.clip((kn.z - z) / (kn.z - hem_z), 0, 1)
                g = kr * (1 - 0.5 * tt) + np.full(NAZ, kr.mean()) * 0.5 * tt
                g = g * (knee_g + (hem_g - knee_g) * tt) / _ring_girth(c, g)
                if z < hem_z + 0.04 and Hh is not None:
                    g = np.maximum(g, S.hull_radius(Hh, c, AZ) + 0.008)
            if z > an.z + 0.02:
                g = np.maximum(g, BB[i] + clear)
            den = sg * DX
            with np.errstate(divide='ignore', invalid='ignore'):
                rp = np.where(den < -1e-6, (sg * c[0] - XIN[i]) / (-den), np.inf)
            R[i] = np.minimum(g, rp)
        for _ in range(int(A.get("tr_zsmooth", 4))):
            R[1:-1] = 0.25 * R[:-2] + 0.5 * R[1:-1] + 0.25 * R[2:]
        R = np.array([_smooth_az(r, 2) for r in R])
        lo = zs < z_x - 0.03
        R[lo] = np.maximum(R[lo], BB[lo] + 0.8 * clear)
        R[lo] = np.array([_smooth_az(r, 1) for r in R[lo]])
        X = C2[:, None, 0] + R * DX[None]; Y = C2[:, None, 1] + R * DY[None]
        Z = np.repeat(zs[:, None], NAZ, 1)
        parts.append(V.tube_mesh(np.stack([X, Y, Z], 2)))
        ik = int(np.argmin(np.abs(zs - kn.z))); ih = len(zs) - 3
        info[s] = {"knee_girth_cm": round(_ring_girth(C2[ik], R[ik]) * 100, 1),
                   "hem_girth_cm": round(_ring_girth(C2[ih], R[ih]) * 100, 1),
                   "hem_need_r_cm": round(rh_need * 100, 1), "hem_c": [round(float(x) * 100, 1) for x in ch]}
        D["leg_axis_" + s] = (kx, ky, ck, ch, float(kn.z), float(hem_z))
    log("procedural trousers %s" % info)
    ob = V.solid_object("TrousersEnv", parts)
    return ob, info


def cut_trousers(ob, D):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    S.keep_largest(bm)
    V.plane_cut(bm, Vector((0, 0, D["tr_waist_z"])), Vector((0, 0, 1)))
    V.plane_cut(bm, Vector((0, 0, D["tr_hem_z"])), Vector((0, 0, -1)))
    S.keep_largest(bm)
    V.dissolve_slivers(bm, 0.003)
    nl = len(V.boundary_loops(bm))
    bm.to_mesh(ob.data); bm.free()
    log("trousers cut: verts %d faces %d, open loops %d" % (len(ob.data.vertices), len(ob.data.polygons), nl))
    return nl


def crease(ob, D, L, amp=0.0018, w_deg=7.0, folds=0.0012):
    """Pressed front crease (+ two soft long folds) as a small outward displacement along the vertex normal."""
    me = ob.data
    me.update()
    n = 0
    for v in me.vertices:
        z = v.co.z
        if z > L["crotch_z"] - 0.04 or z < D["tr_hem_z"] + 0.005:
            continue
        s = "l" if v.co.x > 0 else "r"
        kx, ky, ck, ch, knz, hz = D["leg_axis_" + s]
        c = (ck + (ch - ck) * np.clip((knz - z) / (knz - hz), 0, 1)) if z < knz else np.array([np.polyval(kx, z), np.polyval(ky, z)])
        a = math.degrees(math.atan2(v.co.x - c[0], -(v.co.y - c[1])))
        fade = min(1.0, (L["crotch_z"] - 0.04 - z) / 0.10) * min(1.0, (z - D["tr_hem_z"]) / 0.03)
        d = amp * math.exp(-(a / w_deg) ** 2)
        sg = 1 if s == "l" else -1
        for a0 in (sg * 95.0, 180.0 - sg * 40.0):
            da = (a - a0 + 180) % 360 - 180
            d += folds * math.exp(-(da / 14.0) ** 2)
        if d > 1e-5:
            v.co = v.co + v.normal * d * fade; n += 1
    me.update()
    log("crease: %d verts" % n)
