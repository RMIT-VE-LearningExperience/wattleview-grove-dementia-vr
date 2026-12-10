# Build H2_eyes_ABC.png: eye close-ups A, B, C stacked with labels (crop of the 1920x1080 eye shots).
import sys
from PIL import Image, ImageDraw, ImageFont
D = r'C:\Users\homie\Documents\Unreal Projects\WattleviewGrove\_local\characters\drafts\animtest\\'
LAB = {'A': 'A  medium brown (hue .84/.86, val .55/.45, sat .85, pupil 1.0, limbal ring .70)',
       'B': 'B  hazel-brown (hue .80/.68, val .60/.50, sat .75, pupil 1.0, limbal ring .70)',
       'C': 'C  A + sat .65 + grey limbus .35 size .08, cloudy .5, fake refl .35'}
tiles = []
for k in 'ABC':
    im = Image.open(D + 'H2_eyes_%s.png' % k).convert('RGB').crop((300, 220, 1660, 700))
    d = ImageDraw.Draw(im)
    try:
        f = ImageFont.truetype('arial.ttf', 30)
    except OSError:
        f = ImageFont.load_default()
    d.rectangle((0, 0, 1360, 46), fill=(0, 0, 0))
    d.text((12, 8), LAB[k], fill=(255, 255, 255), font=f)
    tiles.append(im)
W, H = tiles[0].size
out = Image.new('RGB', (W, H * 3 + 8), (40, 40, 40))
for i, t in enumerate(tiles):
    out.paste(t, (0, i * (H + 4)))
out.save(D + 'H2_eyes_ABC.png')
print(out.size)
