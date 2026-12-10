import os
from PIL import Image, ImageDraw, ImageFont
D = r"C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\drafts\garments"
names = ["round_front", "round_tq", "round_side", "round_back", "A_front",
         "neck_front", "neck_back", "neck_turn", "chest_edge", "cuff",
         "belly_tq", "blouse_only_front", "blouse_only_tq"]
W, H, PAD = 760, 1140, 40
cols = 5; rows = (len(names) + cols - 1) // cols
sheet = Image.new("RGB", (cols * W, rows * (H + PAD) + 60), (24, 24, 26))
dr = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype("arial.ttf", 28); ft = ImageFont.truetype("arial.ttf", 36)
except Exception:
    f = ft = ImageFont.load_default()
dr.text((20, 12), "Maria outfit 4a: blouse 4a (new geometry) + cardigan 3f + trousers. Rounded pose unless named.", fill=(230, 230, 230), font=ft)
for i, n in enumerate(names):
    im = Image.open(os.path.join(D, "skin4a_%s.png" % n)).convert("RGB")
    im.thumbnail((W, H))
    x = (i % cols) * W; y = 60 + (i // cols) * (H + PAD)
    sheet.paste(im, (x + (W - im.width) // 2, y + PAD))
    dr.text((x + 12, y + 6), n, fill=(240, 240, 240), font=f)
sheet.save(os.path.join(D, "Maria_outfit_skinned_check_4a.jpg"), quality=90)
print("ok", sheet.size)
