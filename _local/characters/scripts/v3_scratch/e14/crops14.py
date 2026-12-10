# E14: full-pixel crop sheets of the proof shots. python crops14.py
from PIL import Image, ImageDraw
C = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/e14_v14'
BOX = {'collar_front': (400, 300, 1360, 840), 'shoulder_left': (300, 300, 1260, 840),
       'shoulder_right': (960, 400, 1920, 940), 'nape': (800, 250, 1760, 790)}
FR = (0, 156, 216, 240, 288, 296, 304, 311)
for v, b in BOX.items():
    for half in (0, 1):
        s = Image.new('RGB', (1920, 1080)); d = ImageDraw.Draw(s)
        for i, f in enumerate(FR[half * 4:half * 4 + 4]):
            im = Image.open('%s/f%03d_%s.png' % (C, f, v)).convert('RGB').crop(b)
            x, y = (i % 2) * 960, (i // 2) * 540
            s.paste(im, (x, y)); d.rectangle((x, y, x + 120, y + 22), fill=(0, 0, 0)); d.text((x + 6, y + 5), 'f%03d %s' % (f, v), fill=(255, 255, 0))
        s.save('%s/crop_%s_%d.png' % (C, v, half))
print('ok')
