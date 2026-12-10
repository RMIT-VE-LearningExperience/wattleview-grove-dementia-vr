"""Elderly Maria round 2 face targets (system Python, numpy). 2026-11-23.

Builds on elder_targets.py (same masks, same normalisation). New terms, all in cm,
base-centroid coordinates (x right, y forward, z up):
  jowl   : LOW cheek and jowl vertices pushed outward (x) and down (z)  -> widest at the lower cheeks
  hollow : the hollow under the cheekbone pushed out along (sign x, forward)
  short  : the lower face (below the nose tip) compressed in z, chin goes up
  lid    : upper-lid fold skin moved down and forward over the lash line, more at the outer part
R2A: Grace-based base (as T2).  R2B: no Grace in base, LOW, MID or AGE.
Each variant is built at global age k 0.5 and 0.8 -> verts_MariaElder_R2A_k5_target.json etc.

    python elder_targets_r2.py           build all targets
    python elder_targets_r2.py --report  only the measurements
"""
import json
import os
import sys

import numpy as np

from elder_targets import C, N, raw, mean, smooth, masks, worry, WORRY

EYE = (28955, 30495)
TEETH = (24049, 28295)

VARIANTS = {
    # base, LOW source, MID source, MID age k, age set
    "R2A": ({"Grace": .5, "Celeste": .3, "Vivian": .2}, {"Lani": .6, "Grace": .4},
            {"Celeste": .5, "Lorenzo": .3, "Vivian": .2}, 0.6, ("Walter", "Lorenzo", "Grace", "Sook-ja")),
    "R2B": ({"Vivian": .4, "Celeste": .3, "Jelena": .3}, {"Lani": .6, "Vivian": .4},
            {"Celeste": .5, "Vivian": .3, "Lorenzo": .2}, 0.6, ("Walter", "Lorenzo", "Sook-ja")),
}
AGES = {"k5": 0.5, "k8": 0.8}

JOWL = (0.40, 0.30)   # outward, down (cm) at the jowl centre
HOLLOW = 0.30         # cm fill under the cheekbone
SHORT = 0.05          # fraction of the lower face height removed
LID = (0.20, 0.10)    # down, forward (cm) at the outer upper lid


def eye_centres(f):
    e = f[EYE[0]:EYE[1]]
    l, r = e[: len(e) // 2], e[len(e) // 2:]
    return l.mean(0), r.mean(0), float(np.sqrt(((l - l.mean(0)) ** 2).sum(1).max()))


def shape_terms(f):
    c = f[:N].mean(0)
    out = f.copy()
    p = f - c
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    head = np.zeros(len(f), bool)
    head[:N] = True
    teeth = np.zeros(len(f), bool)
    teeth[TEETH[0]:TEETH[1]] = True
    front = smooth(y, -3.0, 0.5)
    sx = np.sign(x)
    ax = np.abs(x)
    # jowl: lower cheeks, beside the mouth corners and toward the jaw angle
    jowl = np.exp(-((ax - 5.5) / 2.6) ** 2 - ((z + 5.5) / 2.6) ** 2) * front * head
    out[:, 0] += sx * JOWL[0] * jowl
    out[:, 2] -= JOWL[1] * jowl
    # hollow under the cheekbone
    hol = np.exp(-((ax - 5.3) / 1.8) ** 2 - ((z + 1.8) / 1.6) ** 2) * front * head
    out[:, 0] += sx * 0.7 * HOLLOW * hol
    out[:, 1] += 0.7 * HOLLOW * hol
    # shorter lower face: z' = z * (1 - SHORT) below the nose tip, constant shift below the chin, fade on the neck
    zc = np.clip(z, -9.0, 0.0)
    dz = -SHORT * zc * smooth(z, -15.0, -10.0)
    w = smooth(y, -6.0, -1.0) * (head | teeth)
    out[:, 2] += dz * w
    # lid: upper-lid fold over the lash line, per eye, more at the outer part
    le, re, r = eye_centres(f)
    lidw = np.zeros(len(f))
    for e in (le, re):
        q = f - e
        side = np.sign(e[0] - c[0])
        outer = smooth(side * q[:, 0], -0.6 * r, 0.8 * r)  # 0 inner corner, 1 outer corner
        band = smooth(q[:, 2], 0.45 * r, 0.75 * r) * smooth(q[:, 2], 1.9 * r, 1.3 * r)
        lat = smooth(np.abs(q[:, 0]), 1.6 * r, 1.1 * r)
        fr = smooth(q[:, 1], -0.2 * r, 0.4 * r)
        lidw = np.maximum(lidw, band * lat * fr * (0.45 + 0.55 * outer))
    lidw *= head
    out[:, 2] -= LID[0] * lidw
    out[:, 1] += LID[1] * lidw
    return out


def measure(f, tag):
    c = f[:N].mean(0)
    p = f[:N] - c
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    nose = p[np.argmax(y)]
    mid = (np.abs(x) < 1.0) & (y > nose[1] - 4.5) & (z < nose[2]) & (z > nose[2] - 12.0)
    chin = z[mid].min()
    fr = y > -1.0

    def width(z0):
        s = fr & (np.abs(z - z0) < 0.4)
        return x[s].max() - x[s].min()
    print("%-14s nose-chin %.2f  width cheekbone(z+1) %.2f  low cheek(z-4) %.2f  jaw(z-7) %.2f  top-chin %.2f"
          % (tag, nose[2] - chin, width(1.0), width(-4.0), width(-7.0), z.max() - chin))


def build(report_only=False):
    g = raw("Grace")
    ref_c = g[:N].mean(0)
    ref_r = np.sqrt(((g[:N] - ref_c) ** 2).sum(1).mean())
    young = mean({"Bruce": 1, "Orlando": 1, "Aera": 1, "Tuya": 1}, ref_c, ref_r)
    measure(raw("Grace"), "Grace")
    measure(np.array(json.load(open(os.path.join(C, "verts_MariaElder_T2_target.json")))).reshape(-1, 3), "T2 target")
    for name, (wb, wl, wm, kmid, olds) in VARIANTS.items():
        age = mean({n: 1 for n in olds}, ref_c, ref_r) - young
        b = mean(wb, ref_c, ref_r)
        lo, mi = masks(b)
        s_low = mean(wl, ref_c, ref_r)
        s_mid = mean(wm, ref_c, ref_r) + kmid * age
        core = b + lo[:, None] * (s_low - b) + mi[:, None] * (s_mid - b)
        for tag, k in AGES.items():
            f = worry(shape_terms(core + k * age), WORRY)
            full = "MariaElder_%s_%s" % (name, tag)
            measure(f, full)
            if not report_only:
                json.dump([round(float(v), 5) for v in f.reshape(-1)],
                          open(os.path.join(C, "verts_%s_target.json" % full), "w"))
        measure(core + 0.8 * age, name + " k8 noshape")


if __name__ == "__main__":
    build("--report" in sys.argv)
