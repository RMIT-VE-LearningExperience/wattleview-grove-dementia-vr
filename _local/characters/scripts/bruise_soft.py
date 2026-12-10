"""v3 bruise (2 days old): soft mottled yellow-green halo, wider than a low-opacity dull purple-blue centre.

    python bruise_soft.py in.png out.png u v length_px [halo_gain core_gain seed]

No hard core: both layers use a Gaussian falloff with noise on the radius (mottled edge).
The body map is about 10 px per cm on the forearm, so length 110 px gives a 4-5 cm visible bruise
(the outer halo fades to zero well before its nominal edge).
"""
import sys
import numpy as np
from PIL import Image
import bruise

HALO = np.array([166, 168, 98], np.float32)   # yellow-green, desaturated
CORE = np.array([92, 52, 128], np.float32)    # dull purple-blue


def main(src, dst, u, v, length=110.0, halo_gain=0.75, core_gain=0.45, seed=21, ax=0.10, ay=0.99):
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
    nz = bruise._noise(rng, h, w, 14)     # mottling, large
    nz2 = bruise._noise(rng, h, w, 5)     # mottling, small
    mot = 0.6 * nz + 0.4 * nz2
    # halo: broad, soft
    r2 = (along / (length * 0.62)) ** 2 + (across / (length * 0.44)) ** 2
    r2 = r2 * (1.0 + 0.55 * (mot - 0.5))
    m_halo = np.exp(-r2 * 1.2) * halo_gain * (0.75 + 0.5 * nz2)
    # centre: smaller, offset a little up the arm, low opacity, soft
    rc = ((along + length * 0.05) / (length * 0.46)) ** 2 + (across / (length * 0.32)) ** 2
    rc = rc * (1.0 + 0.5 * (mot - 0.5))
    m_core = np.exp(-rc * 0.9) * core_gain * (0.8 + 0.4 * mot)
    m_halo = np.clip(m_halo, 0, 1)[..., None]
    m_core = np.clip(m_core, 0, 1)[..., None]
    out = a * (1 - m_halo) + HALO * m_halo
    out = out * (1 - m_core) + CORE * m_core
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(dst)
    # preview crop for a quick look
    x0, y0 = int(cx - 2 * length), int(cy - 2 * length)
    crop = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((x0, y0, x0 + int(4 * length), y0 + int(4 * length)))
    crop.resize((crop.width * 2, crop.height * 2)).save(dst.replace(".png", "_crop.png"))
    print("written", dst)


if __name__ == "__main__":
    s = sys.argv[1:]
    main(s[0], s[1], *[float(x) for x in s[2:]])
