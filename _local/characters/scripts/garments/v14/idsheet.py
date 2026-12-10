"""contact sheet of the collar zone of clip renders: crop round the yellow (leaf) pixels.
python idsheet.py <dir> <pattern> <out.png> [cell_w] [margin_px]"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageDraw
d, pat, out = sys.argv[1:4]; cw = int(sys.argv[4]) if len(sys.argv) > 4 else 600; mg = int(sys.argv[5]) if len(sys.argv) > 5 else 60
fs = sorted(glob.glob(os.path.join(d, pat))); cells = []
for f in fs:
    im = Image.open(f).convert("RGB"); a = np.asarray(im).astype(int)
    Y = (a[..., 0] > 200) & (a[..., 1] > 180) & (a[..., 2] < 80)
    if f.endswith("_id.png") and Y.any():
        ys, xs = np.nonzero(Y)
    else:
        idf = f.replace("_real.png", "_id.png").replace("_skin.png", "_id.png")
        b = np.asarray(Image.open(idf).convert("RGB")).astype(int) if os.path.exists(idf) else a
        Yb = (b[..., 0] > 200) & (b[..., 1] > 180) & (b[..., 2] < 80); ys, xs = np.nonzero(Yb) if Yb.any() else (np.array([0, a.shape[0]-1]), np.array([0, a.shape[1]-1]))
    box = (max(0, xs.min() - mg), max(0, ys.min() - mg), min(a.shape[1], xs.max() + mg), min(a.shape[0], ys.max() + mg))
    c = im.crop(box); c = c.resize((cw, int(cw * c.height / c.width)))
    ImageDraw.Draw(c).text((5, 5), os.path.basename(f) + " %s" % (box,), fill=(0, 0, 0))
    cells.append(c)
n = len(cells); cols = 3; rows = (n + cols - 1) // cols; ch = max(c.height for c in cells)
S = Image.new("RGB", (cols * cw, rows * ch), (128, 128, 128))
for i, c in enumerate(cells): S.paste(c, ((i % cols) * cw, (i // cols) * ch))
S.save(out); print(out, S.size)
