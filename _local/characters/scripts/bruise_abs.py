"""Absolute-colour bruise for the R3 body VT map (the material damps small multiply changes).

    python bruise_abs.py in.png out.png u v gain length_px axis_u axis_v seed

Paints a yellow-green halo and a smaller purple core, blended towards fixed target colours.
gain 0..1 scales the blend weights.
"""
import sys
import numpy as np
from PIL import Image
import bruise

HALO = np.array([190, 210, 20], np.float32)   # yellow-green (material damps the map)
CORE = np.array([60, 0, 110], np.float32)     # purple


def main(src, dst, u, v, gain=0.8, length=72.0, ax=0.1, ay=0.99, seed=11):
    a = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    h, w = a.shape[:2]
    cx, cy = u * w, v * h
    n = np.hypot(ax, ay)
    ax, ay = ax / n, ay / n
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    du, dv = xx - cx, yy - cy
    along = du * ax + dv * ay
    across = -du * ay + dv * ax
    rng = np.random.RandomState(int(seed))
    nz = bruise._noise(rng, h, w, 18)
    nz2 = bruise._noise(rng, h, w, 7)
    r_halo = np.sqrt((along / (length * 0.5)) ** 2 + (across / (length * 0.32)) ** 2)
    m_halo = np.clip(1.0 - r_halo + 0.35 * (nz - 0.5), 0, 1) ** 1.2
    r_core = np.sqrt(((along + length * 0.06) / (length * 0.26)) ** 2 + (across / (length * 0.16)) ** 2)
    m_core = np.clip(1.0 - r_core + 0.45 * (nz2 - 0.5), 0, 1) ** 0.9
    m_halo = np.clip(m_halo * 1.3, 0, 1) * gain
    m_core = np.clip(m_core * 1.4, 0, 1) * gain
    out = a * (1 - m_halo[..., None]) + HALO * m_halo[..., None]
    out = out * (1 - m_core[..., None]) + CORE * m_core[..., None]
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
    print("written", dst)


if __name__ == "__main__":
    s = sys.argv[1:]
    main(s[0], s[1], *[float(x) for x in s[2:]])
