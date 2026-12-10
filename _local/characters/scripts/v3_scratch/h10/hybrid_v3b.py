"""Hybrid clip v3b.

Base = clip v3 frames (v13b cardigan, full 0-311 render: `clips/v3_frames`).
Patch = v13c cardigan frames f240-311 (`clips/v3c_frames`), used ONLY in a soft box on her
left collar leaf and shoulder (image right), where v13b shows two pink specks from f295.
The box stays below the hair, because the hair strands differ between the two renders
(sub-range render = different groom history).

The patch fades in from frame A to frame B (both renders are clean there), so there is no pop.

usage: python hybrid_v3b.py [A B]      (default 270 290)
"""
import os
import shutil
import sys

import numpy as np
from PIL import Image

ROOT = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\clips"
SRC_B = os.path.join(ROOT, "v3_frames")
SRC_C = os.path.join(ROOT, "v3c_frames")
OUT = os.path.join(ROOT, "v3b_frames")

W, H = 1920, 1080
X0, Y0, FEATHER = 1080, 820, 40   # full patch right of X0 and below Y0; feather goes outward


def ramp(v, lo, hi):
    t = np.clip((v - lo) / float(hi - lo), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def mask():
    xs = ramp(np.arange(W, dtype=np.float32), X0 - FEATHER, X0)
    ys = ramp(np.arange(H, dtype=np.float32), Y0 - FEATHER, Y0)
    return (ys[:, None] * xs[None, :])[:, :, None]


def load(d, i):
    return np.asarray(Image.open(os.path.join(d, "f_%04d.png" % i)).convert("RGB"), dtype=np.float32)


def build(a0, a1):
    os.makedirs(OUT, exist_ok=True)
    m = mask()
    for i in range(312):
        dst = os.path.join(OUT, "f_%04d.png" % i)
        if i <= a0:
            shutil.copyfile(os.path.join(SRC_B, "f_%04d.png" % i), dst)
            continue
        t = float(ramp(np.float32(i), a0, a1))
        k = m * t
        out = load(SRC_B, i) * (1 - k) + load(SRC_C, i) * k
        Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(dst)
    print("built", len(os.listdir(OUT)), "frames in", OUT)


if __name__ == "__main__":
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (270, 290)
    build(a, b)
