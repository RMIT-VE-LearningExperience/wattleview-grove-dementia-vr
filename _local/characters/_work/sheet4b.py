"""Round 4b check sheet: collar views large (1140 px panels at full size, rows of 3)."""
import os
from PIL import Image, ImageDraw
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "drafts", "garments"))
names = ["neck_front", "shoulder_charR", "shoulder_charL", "neck_turn_charR", "neck_turn_charL", "neck_back",
         "rest_neck_front", "round_front", "round_tq"]
ims = [(n, Image.open(os.path.join(D, "skin4b_%s.png" % n)).convert("RGB")) for n in names if os.path.exists(os.path.join(D, "skin4b_%s.png" % n))]
W, H = 760, 1200
cols = 3
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (W * cols, (H + 40) * rows), (30, 30, 30))
dr = ImageDraw.Draw(sheet)
for i, (n, im) in enumerate(ims):
    im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
    x, y = (i % cols) * W, (i // cols) * (H + 40)
    sheet.paste(im, (x, y + 40))
    dr.text((x + 10, y + 12), "4b " + n, fill=(230, 230, 230))
sheet.save(os.path.join(D, "Maria_outfit_skinned_check_4b.jpg"), quality=92)
print("sheet", sheet.size)
