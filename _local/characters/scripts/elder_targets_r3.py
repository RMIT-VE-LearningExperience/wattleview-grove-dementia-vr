"""Elderly Maria round 3 face target: R2A pushed much further toward frame A (system Python). 2026-11-23.

Finding: the face fit reaches its vertex target closely (R2B: mean 0.19 cm), so the limit is the
target, not the fit. Round 3 deforms the R2A target directly (the "target head mesh" route).
Frame A against R2A, in units of the pupil distance: the R2A nose is long (eye to tip 0.75 vs 0.61),
the upper lip short, temples and cheeks hollow, lids open, lips full. New terms (cm, base centroid,
x right, y forward, z up):
  NOSE   : nose tip and wings lifted, tip a little broader (shorter nose, longer upper lip)
  WIDE   : face wider at the cheekbones and jaw (x scale), eyes move with it
  TEMPLE : temple hollow filled
  LIPS   : lips thinner (z compressed to the mouth line)
plus the R2 terms at more strength (jowl, hollow, lid).

    python elder_targets_r3.py [tag]     build verts_MariaElder_R3<tag>_target.json + preview png
"""
import json
import os
import sys

import numpy as np

import elder_targets_r2 as r2
from elder_targets import C, N, mean, smooth, masks, worry, WORRY

EYES = ((28955, 29725), (29725, 30495))
SETS = {
    #      age  nose  tipw  wide  temple hollow jowl(out,down) lid(down,fwd) lips short
    "A": (0.9, 0.45, 0.12, 0.05, 0.30, 0.50, (0.60, 0.40), (0.40, 0.15), 0.30, 0.05),
    "B": (0.9, 0.60, 0.15, 0.07, 0.40, 0.60, (0.70, 0.45), (0.50, 0.18), 0.35, 0.07),
    "C": (0.9, 0.50, 0.04, 0.05, 0.35, 0.50, (0.40, 0.35), (0.45, 0.18), 0.30, 0.05),
}
# round 3 C and later: width band (z ramps), lid opening (upper down, lower up, cm), worry, nose wings in (cm)
EXTRA = {"C": {"band": (-8.0, -2.0, 5.0, 9.0), "aperture": (0.12, 0.08), "worry": 0.15, "alar": 0.12}}
SETS["D"] = SETS["C"]
EXTRA["D"] = dict(EXTRA["C"], worry=-0.2, aperture=(0.16, 0.10))
SETS["E"] = SETS["C"]
EXTRA["E"] = dict(EXTRA["C"], worry=0.1, aperture=(0.16, 0.10), calm=(12, 0.8))
SETS["F"] = SETS["C"]
EXTRA["F"] = dict(EXTRA["E"], calm=(80, 1.0))
SETS["G"] = SETS["C"]
EXTRA["G"] = dict(EXTRA["F"], neck=(60, 1.0))
X = {}


def neck(f, iters, strength):
    """Taubin smoothing under the chin and jaw (removes the crease that shades as a dark smudge)."""
    c = f[:N].mean(0)
    p = f[:N] - c
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    tip = p[np.argmax(y)]
    mid = (np.abs(x) < 1.0) & (y > tip[1] - 4.5) & (z < tip[2]) & (z > tip[2] - 12.0)
    chin = z[mid].min()
    w = bump(z, chin - 5.0, chin - 3.5, chin - 0.6, chin + 0.2) * (1 - smooth(np.abs(x), 4.5, 6.0)) * smooth(y, -6.0, -3.0)
    idx = np.where(w > 0.01)[0]
    q = f[idx].copy()
    d = ((q[:, None, :] - q[None, :, :]) ** 2).sum(-1)
    nb = np.argsort(d, 1)[:, 1:11]
    wi = (w[idx] * strength)[:, None]
    for _ in range(iters):
        for lam in (0.5, -0.53):
            q = q + lam * wi * (q[nb].mean(1) - q)
    out = f.copy()
    out[idx] = q
    print("neck verts", len(idx), "chin z", round(chin, 2))
    return out


def calm(f, iters, strength):
    """Taubin smoothing of the forehead and glabella (removes the deep frown furrows, keeps the form)."""
    c = f[:N].mean(0)
    p = f[:N] - c
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    w = bump(z, 3.6, 4.8, 9.0, 11.0) * (1 - smooth(np.abs(x), 5.0, 6.8)) * smooth(y, -2.0, 1.0)
    idx = np.where(w > 0.01)[0]
    q = f[idx].copy()
    d = ((q[:, None, :] - q[None, :, :]) ** 2).sum(-1)
    nb = np.argsort(d, 1)[:, 1:11]
    wi = (w[idx] * strength)[:, None]
    for _ in range(iters):
        for lam in (0.5, -0.53):
            q = q + lam * wi * (q[nb].mean(1) - q)
    out = f.copy()
    out[idx] = q
    print("calm verts", len(idx))
    return out


def bump(v, lo0, lo1, hi1, hi0):
    """0 below lo0, ramps to 1 at lo1, 1 to hi1, ramps to 0 at hi0."""
    return smooth(v, lo0, lo1) * (1 - smooth(v, hi1, hi0))


def r3_terms(f, s):
    age, nose, tipw, wide, temple, hollow, jowl, lid, lips, short = s
    r2.JOWL, r2.HOLLOW, r2.LID, r2.SHORT = jowl, hollow, lid, short
    out = r2.shape_terms(f)
    c = f[:N].mean(0)
    p = f - c
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax, sx = np.abs(x), np.sign(x)
    head = np.zeros(len(f), bool)
    head[:N] = True
    h = p[:N]
    tip = h[np.argmax(h[:, 1])]
    front = smooth(y, tip[1] - 6.0, tip[1] - 4.0)
    # NOSE: lift the lower nose (tip, columella, wings); fade on the bridge and into the upper lip
    nz = z - tip[2]
    wn = bump(nz, -2.6, -1.1, 1.2, 3.2) * (1 - smooth(ax, 2.3, 3.4)) * smooth(y, tip[1] - 3.2, tip[1] - 1.8) * head
    out[:, 2] += nose * wn
    # tip a little broader
    dt = np.sqrt((x - tip[0]) ** 2 + (z - tip[2]) ** 2)
    wt = (1 - smooth(dt, 0.6, 1.8)) * smooth(y, tip[1] - 2.5, tip[1] - 1.0) * head
    out[:, 0] += sx * tipw * wt * smooth(ax, 0.0, 0.6)
    # WIDE: x scale, full from the brow to the jaw, fades above and on the neck
    band = X.get("band", (-10.0, -7.5, 5.0, 9.0))
    ww = bump(z, *band)
    dx = wide * x * ww
    dx[N:] = 0
    out[:N, 0] += dx[:N]
    teeth = slice(*r2.TEETH)
    out[teeth, 0] += wide * x[teeth] * ww[teeth]
    for a, b in EYES:  # eyes move rigidly with the face at their centre
        cx = p[a:b, 0].mean()
        cz = p[a:b, 2].mean()
        out[a:b, 0] += wide * cx * bump(cz, *band)
    # nose wings in
    al = X.get("alar", 0.0)
    if al:
        wa = bump(nz, -2.0, -1.2, 0.3, 1.2) * bump(ax, 0.6, 1.2, 2.2, 3.0) * smooth(y, tip[1] - 3.5, tip[1] - 2.5) * head
        out[:, 0] -= sx * al * wa
    # lid opening smaller: upper margin down, lower margin up, both kept on the eyeball surface (a little forward)
    ap = X.get("aperture")
    if ap:
        le, re_, r = r2.eye_centres(f)
        for e in (le, re_):
            q = f - e
            lat = 1 - smooth(np.abs(q[:, 0]), 0.9 * r, 1.3 * r)
            fr = smooth(q[:, 1], 0.1 * r, 0.4 * r) * head
            up = bump(q[:, 2], 0.1 * r, 0.3 * r, 0.6 * r, 0.95 * r) * lat * fr
            dn = bump(q[:, 2], -0.95 * r, -0.6 * r, -0.3 * r, -0.1 * r) * lat * fr
            out[:, 2] += -ap[0] * up + ap[1] * dn
            out[:, 1] += 0.5 * (ap[0] * up + ap[1] * dn)
    # TEMPLE fill
    wtm = np.exp(-((ax - 6.2) / 1.6) ** 2 - ((z - 4.5) / 2.2) ** 2) * smooth(y, -4.0, -1.0) * head
    out[:, 0] += sx * temple * wtm
    out[:, 1] += 0.3 * temple * wtm
    # LIPS thinner: mouth line = most inward midline point between the nose and the chin
    mid = (np.abs(h[:, 0]) < 0.25) & (h[:, 2] < tip[2] - 1.5) & (h[:, 2] > tip[2] - 5.5) & (h[:, 1] > tip[1] - 4.0)
    cand = h[mid]
    # the slit: deepest point between the two lip bulges
    zs = np.round(cand[:, 2], 1)
    best = None
    for zz in np.unique(zs):
        yy = cand[zs == zz, 1].max()
        if best is None or yy < best[1]:
            if tip[2] - 4.6 < zz < tip[2] - 2.0:
                best = (zz, yy)
    zm = best[0]
    wl = (1 - smooth(np.abs(z - zm), 0.9, 1.6)) * (1 - smooth(ax, 2.2, 3.0)) * smooth(y, tip[1] - 3.5, tip[1] - 2.0) * head
    out[:, 2] -= lips * (z - zm) * wl
    return out, zm + c[2]


def render(f, path, ref=None):
    """Depth-shaded front and profile of the head vertices (point splat), for a quick shape check."""
    from PIL import Image
    h = f[:N] - f[:N].mean(0)
    S = 14

    def view(u, v, d):
        W, H = 360, 440
        img = np.full((H, W), -1e9)
        px = (u * S + W / 2).astype(int)
        py = (H / 2 - (v - 1.0) * S).astype(int)
        ok = (px >= 1) & (px < W - 1) & (py >= 1) & (py < H - 1)
        for k in (-1, 0, 1):
            for m in (-1, 0, 1):
                np.maximum.at(img, (py[ok] + k, px[ok] + m), d[ok])
        msk = img > -1e8
        gy, gx = np.gradient(np.where(msk, img, np.nan) * S)
        nrm = np.sqrt(gx ** 2 + gy ** 2 + 1)
        sh = np.clip((0.4 * gx - 0.5 * gy + 1) / nrm, 0, 1)
        sh = np.nan_to_num(sh) * msk
        return (sh * 235).astype(np.uint8)
    a = view(h[:, 0], h[:, 2], h[:, 1])
    b = view(h[:, 1], h[:, 2], h[:, 0] * -1 + 0)  # seen from +x? use -x side as depth
    Image.fromarray(np.hstack([a, b])).save(path)


def build(tag):
    g = r2.raw("Grace")
    ref_c = g[:N].mean(0)
    ref_r = np.sqrt(((g[:N] - ref_c) ** 2).sum(1).mean())
    young = mean({"Bruce": 1, "Orlando": 1, "Aera": 1, "Tuya": 1}, ref_c, ref_r)
    wb, wl, wm, kmid, olds = r2.VARIANTS["R2A"]
    age = mean({n: 1 for n in olds}, ref_c, ref_r) - young
    b = mean(wb, ref_c, ref_r)
    lo, mi = masks(b)
    s_low = mean(wl, ref_c, ref_r)
    s_mid = mean(wm, ref_c, ref_r) + kmid * age
    core = b + lo[:, None] * (s_low - b) + mi[:, None] * (s_mid - b)
    s = SETS[tag]
    X.clear()
    X.update(EXTRA.get(tag, {}))
    f, zm = r3_terms(core + s[0] * age, s)
    f = worry(f, X.get("worry", WORRY))
    if "calm" in X:
        f = calm(f, *X["calm"])
    if "neck" in X:
        f = neck(f, *X["neck"])
    full = "MariaElder_R3%s" % tag
    r2.measure(f, full)
    json.dump([round(float(v), 5) for v in f.reshape(-1)], open(os.path.join(C, "verts_%s_target.json" % full), "w"))
    render(f, os.path.join(C, "preview_%s.png" % full))
    old = np.array(json.load(open(os.path.join(C, "verts_MariaElder_R2A_k8_target.json")))).reshape(-1, 3)
    render(old, os.path.join(C, "preview_MariaElder_R2A_k8.png"))
    d = np.sqrt((((f[:N] - f[:N].mean(0)) - (old[:N] - old[:N].mean(0))) ** 2).sum(1))
    print(full, "mouth z", round(zm, 2), "move vs R2A mean %.2f max %.2f" % (d.mean(), d.max()))


if __name__ == "__main__":
    for t in (sys.argv[1:] or SETS):
        build(t)
