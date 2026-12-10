"""Paint a soft bruise into a copy of the neutral body skin map (system Python, PIL + numpy).

    python bruise.py <in.png> <out.png> <u> <v> [strength=1.0] [length_px=50] [axis_u=-0.46] [axis_v=0.89] [seed=7]

u, v: centre in the 0..1 tile (body UVs are in UDIM 1002: use u - 1).
The map is a grey detail map that the skin material multiplies with the skin tone, so the
paint is a relative change of each channel (a multiply), not an absolute colour.
About 16 px = 1 cm on the elderly forearm of MariaElder_G (2048 map). Probe, 2026-11-23.
"""
import sys

import numpy as np
from PIL import Image


C_PURPLE = (-0.50, -0.48, -0.16)
C_BROWN = (-0.32, -0.38, -0.44)
C_RING = (-0.10, -0.03, -0.32)


def _noise(rng, h, w, cell):
    small = rng.rand(h // cell + 2, w // cell + 2).astype(np.float32)
    big = Image.fromarray((small * 255).astype(np.uint8)).resize(
        ((w // cell + 2) * cell, (h // cell + 2) * cell), Image.BICUBIC)
    return np.asarray(big).astype(np.float32)[:h, :w] / 255.0


def _blur(x, sigma):
    r = int(sigma * 3) + 1
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    x = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, x)
    return np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, x).astype(np.float32)


def main(src, dst, u, v, strength=1.0, length=50.0, ax=-0.46, ay=0.89, seed=7):
    im = Image.open(src).convert("RGBA")
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    cx, cy = u * w, v * h
    # work only in a window around the mark
    r = int(length * 3)
    x0, x1 = max(0, int(cx) - r), min(w, int(cx) + r)
    y0, y1 = max(0, int(cy) - r), min(h, int(cy) + r)
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    n = (ax * ax + ay * ay) ** 0.5
    ax, ay = ax / n, ay / n
    along = (xx - cx) * ax + (yy - cy) * ay
    across = -(xx - cx) * ay + (yy - cy) * ax
    rng = np.random.RandomState(int(seed))
    hh, ww = along.shape

    def blob(da, dc, la, lc):
        return np.exp(-(((along - da) / la) ** 2 + ((across - dc) / lc) ** 2))

    # core: a few overlapping soft blobs, not one ellipse
    core = np.zeros((hh, ww), np.float32)
    for _ in range(5):
        core = np.maximum(core, blob(rng.uniform(-0.28, 0.28) * length, rng.uniform(-0.18, 0.18) * length,
                                     rng.uniform(0.32, 0.50) * length, rng.uniform(0.22, 0.34) * length))
    # broken edge: two scales of mottle
    m1 = _noise(rng, hh, ww, max(4, int(length * 0.25)))
    m2 = _noise(rng, hh, ww, max(2, int(length * 0.08)))
    core = np.clip(core * (0.55 + 0.6 * m1 + 0.12 * (m2 - 0.5)), 0, 1)
    # soften: blood under the skin has no sharp shape
    core = _blur(core, length * 0.07)
    # inner part of the core: purple-red; outer part: brown (a bruise of some days)
    inner = np.clip(core * 1.4 - 0.4, 0, 1)
    halo = blob(rng.uniform(-0.1, 0.1) * length, rng.uniform(-0.08, 0.08) * length, 0.80 * length, 0.55 * length)
    halo = np.clip(halo * (0.6 + 0.6 * m1), 0, 1)
    ring = np.clip(halo - core, 0, 1)
    # relative change of R, G, B
    c_purple = np.array(C_PURPLE)
    c_brown = np.array(C_BROWN)
    c_ring = np.array(C_RING)     # faint yellow-green
    for k in range(3):
        rel = (inner * c_purple[k] + (core - inner) * c_brown[k] + ring * c_ring[k]) * strength
        a[y0:y1, x0:x1, k] = np.clip(a[y0:y1, x0:x1, k] * (1.0 + rel), 0, 255)
    Image.fromarray(a.astype(np.uint8), "RGBA").save(dst)
    print("written", dst)


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], args[1], *[float(x) for x in args[2:]])
