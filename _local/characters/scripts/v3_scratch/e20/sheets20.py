# E20 sheets: rename clip frames, v5 | v20 side by side at full height, collar 2x crops. G: python sheets20.py [x0 y0 x1 y1 for collar]
import sys, shutil
from PIL import Image, ImageDraw, ImageFont
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/'
E = R + 'e20_proofs/'
def lab(im, t):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype('arial.ttf', 40)
    except Exception: f = ImageFont.load_default()
    d.rectangle([0, 0, 330, 60], fill=(0, 0, 0)); d.text((14, 8), t, fill=(255, 255, 255), font=f)
    return im
def pair(f, out, crop=None, z=1):
    ims = []
    for p, t in ((R + 'clip_v5/frames/f_%04d.png' % f, 'v5 f%d' % f), (E + 'e20_clip_f%04d.png' % f, 'v20 f%d' % f)):
        im = Image.open(p).convert('RGB')
        if crop: im = im.crop(crop)
        if z != 1: im = im.resize((im.width * z, im.height * z), Image.LANCZOS)
        ims.append(lab(im, t))
    S = Image.new('RGB', (ims[0].width * 2 + 10, ims[0].height), (255, 255, 255))
    S.paste(ims[0], (0, 0)); S.paste(ims[1], (ims[0].width + 10, 0)); S.save(out); print(out, S.size)
for f in (40, 130, 200, 240, 290):
    shutil.copyfile(E + 'clipframes/f_%04d.png' % f, E + 'e20_clip_f%04d.png' % f)
for f in (240, 200, 130, 40):
    pair(f, E + 'e20_cmp_f%04d.png' % f)
if len(sys.argv) > 1:
    c = tuple(int(x) for x in sys.argv[1:5])
    c2 = tuple(int(x) for x in sys.argv[5:9]) if len(sys.argv) > 8 else c
    pair(240, E + 'e20_cmp_collar_f0240.png', c, 2)
    pair(290, E + 'e20_cmp_collar_f0290.png', c2, 2)
