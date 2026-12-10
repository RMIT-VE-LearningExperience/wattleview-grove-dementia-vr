# E14: contact sheet of the 9 clip14 stills + far-leaf full-pixel crops (f184, f240, f311).
from PIL import Image, ImageDraw
import json
C = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/e14_v14'
FR = (0, 48, 95, 96, 140, 183, 184, 240, 311)
W, H = 640, 360
s = Image.new('RGB', (W * 3, H * 3)); d = ImageDraw.Draw(s)
for i, f in enumerate(FR):
    im = Image.open('%s/shots/f_%04d.png' % (C, f)).convert('RGB')
    x, y = (i % 3) * W, (i // 3) * H
    s.paste(im.resize((W, H), Image.LANCZOS), (x, y))
    d.rectangle((x, y, x + 120, y + 22), fill=(0, 0, 0)); d.text((x + 6, y + 5), 'e14 f%03d' % f, fill=(255, 255, 0))
s.save(C + '/e14_contact.png')
print(Image.open('%s/shots/f_0184.png' % C).size)
# far-leaf crops: full pixels, collar V region in shot 3.
B = (560, 760, 1520, 1080)
t = Image.new('RGB', (960, 320 * 3)); d = ImageDraw.Draw(t)
for i, f in enumerate((184, 240, 311)):
    t.paste(Image.open('%s/shots/f_%04d.png' % (C, f)).convert('RGB').crop(B), (0, i * 320))
    d.rectangle((0, i * 320, 150, i * 320 + 22), fill=(0, 0, 0)); d.text((6, i * 320 + 5), 'f%03d far leaf 1:1' % f, fill=(255, 255, 0))
t.save(C + '/e14_farleaf_shot3.png')
