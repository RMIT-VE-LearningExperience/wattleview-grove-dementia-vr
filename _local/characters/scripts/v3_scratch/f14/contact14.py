# F14 contact sheet: all f14 PNGs, labelled, 6 columns.
import os, sys
from PIL import Image, ImageDraw, ImageFont
D = sys.argv[1]
names = sorted(n for n in os.listdir(D) if n.endswith('.png') and n != 'f14_contact.png')
order = ['full_', 'wide_', 'waistup', 'hand_', 'cuff_', 'cardigan', 'trousers', 'feet_', 'motion_f', 'motion_hands', 'motion_feet']
names.sort(key=lambda n: (next((i for i, p in enumerate(order) if n.startswith(p)), 99), n))
W, H, C = 480, 270, 6
R = (len(names) + C - 1) // C
sheet = Image.new('RGB', (W * C, (H + 26) * R), (20, 20, 20))
try: font = ImageFont.truetype('arial.ttf', 18)
except Exception: font = ImageFont.load_default()
d = ImageDraw.Draw(sheet)
for i, n in enumerate(names):
    im = Image.open(os.path.join(D, n)).convert('RGB').resize((W, H), Image.LANCZOS)
    x, y = (i % C) * W, (i // C) * (H + 26)
    sheet.paste(im, (x, y + 26))
    d.text((x + 6, y + 4), n[:-4], fill=(255, 220, 120), font=font)
sheet.save(os.path.join(D, 'f14_contact.png'))
print(len(names), 'pictures', sheet.size)
