"""Check sheet: Neda's 2D sheet views (top) over the Blender renders (bottom) + cuff/collar close views.
Run with system Python (PIL): python compose_sheet.py [tag] [out_name.jpg]
Round 2: a second close column (blouse collar, forearm + cuff at 0.5 m) when those renders exist."""
import os, sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
CHAR = os.path.abspath(os.path.join(HERE, "..", ".."))
DRAFT = os.path.join(CHAR, "drafts", "garments")
REF = os.path.abspath(os.path.join(CHAR, "..", "reference", "miro", "2D_sheet_Maria.png"))
tag = sys.argv[1] if len(sys.argv) > 1 else "Maria_outfit"
H = 720
views = ["front", "threequarter", "side", "back"]

ref = Image.open(REF).convert("RGB")
rw = ref.width // 4
tops = [ref.crop((i * rw, 0, (i + 1) * rw, ref.height)) for i in range(4)]
tops = [t.resize((round(t.width * H / t.height), H)) for t in tops]
bots = []
for v in views:
    im = Image.open(os.path.join(DRAFT, f"{tag}_{v}.png")).convert("RGB")
    im = im.crop((120, 280, 600, 1000))           # figure region of the 720x1280 render
    bots.append(im.resize((round(im.width * H / im.height), H)))
cols = [max(a.width, b.width) for a, b in zip(tops, bots)]
def img(v):
    p = os.path.join(DRAFT, f"{tag}_{v}.png")
    return Image.open(p).convert("RGB").resize((H, H)) if os.path.exists(p) else None


PAIRS = [(("cuff", "left cuff at 0.5 m"), ("collar", "collar / neckline")),
         (("forearm", "forearm + cuff, player view, 0.5 m"), ("blousecollar", "blouse collar + front strip, 0.38 m")),
         (("rcuff", "right cuff + hand, 0.5 m, soft light"), ("vneck", "blouse collar in cardigan V, 0.5 m, soft light"))]
pairs = [p for p in PAIRS if img(p[0][0]) and img(p[1][0])]
W = sum(cols) + (H + 20) * len(pairs)
sheet = Image.new("RGB", (W, 2 * H + 40), (30, 30, 32))
x = 0
for t, b, c in zip(tops, bots, cols):
    sheet.paste(t, (x + (c - t.width) // 2, 20))
    sheet.paste(b, (x + (c - b.width) // 2, H + 40))
    x += c
d = ImageDraw.Draw(sheet)
d.text((8, 4), "Neda 2D sheet (reference)", fill=(220, 220, 220))
body = sys.argv[3] if len(sys.argv) > 3 else "stand-in body"
d.text((8, H + 24), "Blender garments on " + body, fill=(220, 220, 220))
for (v1, l1), (v2, l2) in pairs:
    sheet.paste(img(v1), (x + 20, 20))
    sheet.paste(img(v2), (x + 20, H + 40))
    d.text((x + 28, 4), l1, fill=(220, 220, 220))
    d.text((x + 28, H + 24), l2, fill=(220, 220, 220))
    x += H + 20
out = os.path.join(DRAFT, sys.argv[2] if len(sys.argv) > 2 else f"{tag}_check.jpg")
sheet.save(out, quality=90)
print(out, sheet.size)
