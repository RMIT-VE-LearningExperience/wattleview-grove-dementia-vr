# E18 compare sheets v16 | v18 (PIL)
from PIL import Image, ImageDraw, ImageFont
import os
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/'
def lab(im, t):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('arial.ttf', 48)
    except Exception: f = ImageFont.load_default()
    d.rectangle([0, 0, 200, 70], fill=(0, 0, 0)); d.text((20, 10), t, fill=(255, 255, 255), font=f)
    return im
def sheet(a, b, out, crop=None, w=960):
    ims = []
    for p, t in ((a, 'v16'), (b, 'v18')):
        im = Image.open(p).convert('RGB')
        if crop: im = im.crop(crop)
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        ims.append(lab(im, t))
    S = Image.new('RGB', (w * 2 + 10, max(i.height for i in ims)), (255, 255, 255))
    S.paste(ims[0], (0, 0)); S.paste(ims[1], (w + 10, 0)); S.save(out); print(out, S.size)
sheet(R + 'e16_proofs/a_f150_front.png', R + 'e18_proofs/a_f150_front.png', R + 'e18_proofs/e18_cmp_front.png', crop=(800, 200, 1140, 600))
sheet(R + 'e16_proofs/e16_underbust_f150.png', R + 'e18_proofs/e18_underbust_f150.png', R + 'e18_proofs/e18_cmp_underbust.png')
