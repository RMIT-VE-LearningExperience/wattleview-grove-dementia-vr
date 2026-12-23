"""sheet.py out.jpg cols width img... : labelled contact sheet"""
import sys, os
from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]
ims = [Image.open(f).convert("RGB") for f in fs]; ims = [i.resize((w, int(i.height * w / i.width))) for i in ims]
h = max(i.height for i in ims); s = Image.new("RGB", (c * w, -(-len(ims) // c) * h)); d = ImageDraw.Draw(s)
for k, (i, f) in enumerate(zip(ims, fs)):
    x, y = k % c * w, k // c * h; s.paste(i, (x, y)); d.text((x + 6, y + 6), os.path.basename(f)[:-4].replace("_face", ""), fill="white")
s.save(o, quality=90)
