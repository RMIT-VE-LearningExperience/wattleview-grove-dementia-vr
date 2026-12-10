"""System Python (PIL). python contact_sheet.py <renders_dir> <out_png>"""
import sys, os
from PIL import Image, ImageDraw
src, out = sys.argv[1], sys.argv[2]
files = sorted(f for f in os.listdir(src) if f.endswith(".png"))
order = lambda f: (0 if f.startswith("rest") else 1 if "f0000" in f and not f.startswith("full") else 2 if "f0240" in f else 3, f)
files.sort(key=order)
tw, th, cols = 480, 270, 5
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (30, 30, 30))
d = ImageDraw.Draw(sheet)
for k, f in enumerate(files):
    im = Image.open(os.path.join(src, f)).convert("RGB").resize((tw, th), Image.LANCZOS)
    x, y = (k % cols) * tw, (k // cols) * (th + 22)
    sheet.paste(im, (x, y + 22)); d.text((x + 6, y + 5), f[:-4], fill=(230, 230, 230))
sheet.save(out); print(out, len(files), sheet.size)
