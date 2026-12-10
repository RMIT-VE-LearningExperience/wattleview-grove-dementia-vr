"""compare a Blender clip render with the Unreal shot: side-by-side crop + 50 % blend + edge offset estimate.
python cmp_ue.py <blender.png> <ue.png> <out.png> [x0 y0 x1 y1]"""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageChops

a = Image.open(sys.argv[1]).convert("RGB"); b = Image.open(sys.argv[2]).convert("RGB").resize(a.size)
box = tuple(int(v) for v in sys.argv[4:8]) if len(sys.argv) >= 8 else (0, 0) + a.size
A = a.crop(box); Bq = b.crop(box)
ea = np.asarray(A.convert("L").filter(ImageFilter.FIND_EDGES), float)
eb = np.asarray(Bq.convert("L").filter(ImageFilter.FIND_EDGES), float)
best = None
for dx in range(-12, 13):
    for dy in range(-12, 13):
        s = (np.roll(np.roll(ea, dy, 0), dx, 1) * eb).sum()
        if best is None or s > best[0]: best = (s, dx, dy)
print("edge shift (blender->ue) dx %d dy %d px" % best[1:])
w, h = A.size
out = Image.new("RGB", (w * 3, h))
out.paste(A, (0, 0)); out.paste(Bq, (w, 0)); out.paste(Image.blend(A, Bq, 0.5), (2 * w, 0))
out.save(sys.argv[3])
