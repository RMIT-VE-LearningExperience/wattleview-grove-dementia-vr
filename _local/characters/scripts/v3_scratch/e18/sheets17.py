# E18 v17 compare sheets v16 | v17 | v18 (PIL)
from PIL import Image, ImageDraw, ImageFont
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/'
def lab(im, t):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('arial.ttf', 48)
    except Exception: f = ImageFont.load_default()
    d.rectangle([0, 0, 200, 70], fill=(0, 0, 0)); d.text((20, 10), t, fill=(255, 255, 255), font=f)
    return im
def sheet(ps, out, crop=None, w=900):
    ims = []
    for p, t in ps:
        im = Image.open(p).convert('RGB')
        if crop: im = im.crop(crop)
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); ims.append(lab(im, t))
    S = Image.new('RGB', (w * len(ims) + 10 * (len(ims) - 1), max(i.height for i in ims)), (255, 255, 255))
    for i, im in enumerate(ims): S.paste(im, (i * (w + 10), 0))
    S.save(out); print(out, S.size)
E = R + 'e18_proofs/'
sheet([(R + 'e16_proofs/a_f150_front.png', 'v16'), (E + 'v17_a_f150_front.png', 'v17'), (E + 'a_f150_front.png', 'v18')],
      E + 'v17_cmp_front.png', crop=(800, 200, 1140, 600))
sheet([(R + 'e16_proofs/e16_underbust_f150.png', 'v16'), (E + 'v17_underbust_f150.png', 'v17'), (E + 'e18_underbust_f150.png', 'v18')],
      E + 'v17_cmp_underbust.png')
