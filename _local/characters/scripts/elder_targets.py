"""Elderly Maria face targets with per-vertex region masks (system Python). 2026-11-23.

Every source head is moved to the base centroid and scaled to the base size (RMS radius)
before it is mixed. Regions (base-centroid coordinates, cm; x right, y forward, z up;
nose tip near z 0, chin underside near z -8.5, eyes near z +3.5):
  LOW  : cheeks, jowls, mouth, chin, jaw (front half, z -11 .. +1.5), smooth edges
  MID  : nose and eye region (ellipsoid about (0, front, +2)), smooth edges, wins over LOW
Target = B + LOW * (S_low - B) + MID * (S_mid - B) + age terms.

    python elder_targets.py            -> cache/verts_MariaElder_T<n>_target.json
    python elder_targets.py --mask     -> cache/mask_preview.png (front view, red LOW, green MID)
"""
import json
import os
import sys

import numpy as np

C = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache")
N = 24049


def raw(n):
    return np.array(json.load(open(os.path.join(C, "verts_%s.json" % n))), dtype=np.float64).reshape(-1, 3)


def norm(a, ref_c, ref_r):
    """Move the whole set (all blocks) so the head centroid is ref_c and the head RMS radius is ref_r."""
    h = a[:N]
    c = h.mean(0)
    r = np.sqrt(((h - c) ** 2).sum(1).mean())
    return (a - c) * (ref_r / r) + ref_c


def mean(w, ref_c, ref_r):
    t = float(sum(w.values()))
    return sum(norm(raw(n), ref_c, ref_r) * (v / t) for n, v in w.items())


def smooth(x, a, b):
    """0 at a, 1 at b (either order), smoothstep."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def masks(base):
    p = base - base[:N].mean(0)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    front = smooth(y, -2.5, 0.5)
    # LOW: z from below the jaw line to the cheekbone; wide laterally, fades at the ears
    low = front * smooth(z, -12.5, -9.5) * smooth(z, 2.5, 0.0) * smooth(np.abs(x), 12.5, 10.0)
    # MID: ellipsoid on the nose and the eyes
    d = np.sqrt((x / 6.4) ** 2 + ((z - 1.3) / 4.2) ** 2)  # stops under the brow: brows stay female (base)
    mid = front * smooth(d, 1.0, 0.7)
    low = low * (1.0 - mid)
    # teeth and eyes: follow MID (eyes) and LOW (teeth) blocks fully
    return low, mid


VARIANTS = {
    # base (whole head), LOW source, MID source, MID age k, global age k
    "MariaElder_T1": ({"Grace": .6, "Jelena": .4}, {"Lani": .6, "Grace": .4}, {"Celeste": .6, "Lorenzo": .4}, 0.7, 0.10),
    "MariaElder_T2": ({"Grace": .5, "Celeste": .3, "Vivian": .2}, {"Lani": .8, "Sook-ja": .2}, {"Lorenzo": .5, "Jelena": .5}, 0.6, 0.15),
    "MariaElder_T3": ({"Grace": .7, "Jelena": .3}, {"Lani": .5, "Grace": .5}, {"Jelena": .4, "Celeste": .3, "Walter": .3}, 0.6, 0.20),
}


WORRY = 0.5  # cm lift of the inner brow (tired, worried; not stern)


def worry(f, amount):
    """Lift the inner brow ends, lower the outer brow ends a little (a worried, not a stern, brow)."""
    p = f - f[:N].mean(0)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    front = smooth(y, -1.0, 2.0)
    inner = np.exp(-((np.abs(x) - 1.8) / 1.6) ** 2 - ((z - 6.0) / 1.6) ** 2) * front
    outer = np.exp(-((np.abs(x) - 5.2) / 1.4) ** 2 - ((z - 5.6) / 1.4) ** 2) * front
    out = f.copy()
    out[:, 2] += amount * inner - 0.3 * amount * outer
    return out


def build():
    g = raw("Grace")
    ref_c = g[:N].mean(0)
    ref_r = np.sqrt(((g[:N] - ref_c) ** 2).sum(1).mean())
    old = mean({"Walter": 1, "Lorenzo": 1, "Grace": 1, "Sook-ja": 1}, ref_c, ref_r)
    young = mean({"Bruce": 1, "Orlando": 1, "Aera": 1, "Tuya": 1}, ref_c, ref_r)
    age = old - young
    out = {}
    for name, (wb, wl, wm, kmid, kall) in VARIANTS.items():
        b = mean(wb, ref_c, ref_r)
        lo, mi = masks(b)
        s_low = mean(wl, ref_c, ref_r)
        s_mid = mean(wm, ref_c, ref_r) + kmid * age
        f = b + lo[:, None] * (s_low - b) + mi[:, None] * (s_mid - b) + kall * age
        f = worry(f, WORRY)
        out[name] = f
        json.dump([round(float(v), 5) for v in f.reshape(-1)],
                  open(os.path.join(C, "verts_%s_target.json" % name), "w"))
        print(name, "ok", len(f))
    return out


def preview():
    from PIL import Image, ImageDraw
    g = raw("Grace")
    lo, mi = masks(g)
    p = g[:N] - g[:N].mean(0)
    im = Image.new("RGB", (600, 800), (40, 40, 40))
    d = ImageDraw.Draw(im)
    order = np.argsort(p[:, 1])  # back first
    for i in order:
        if p[i, 1] < -1:
            continue
        X = 300 + p[i, 0] * 18
        Y = 420 - p[i, 2] * 18
        col = (int(60 + 195 * lo[i]), int(60 + 195 * mi[i]), 60)
        d.point((X, Y), fill=col)
    im.save(os.path.join(C, "mask_preview.png"))
    print("mask_preview.png")


if __name__ == "__main__":
    if "--mask" in sys.argv:
        preview()
    else:
        build()
