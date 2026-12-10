# H10 blouse colour sheet + patch means (system python).
#   python sheet10.py measure      -> mean sRGB of lit blouse / cardigan patches (env BP0, CP0, BP311, CP311 boxes)
#   python sheet10.py sheet        -> drafts/animtest/H10_blouse_colour.png (rows f0, f311; cols A C1 C2 C3)
import sys, os
from PIL import Image, ImageDraw, ImageStat
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters'
C = R + '/clips/h10_colour'
V = ('A', 'C1', 'C2', 'C3')
BOX = lambda k, d: tuple(int(v) for v in os.environ.get(k, d).split(','))
CROP = {0: BOX('CR0', '700,760,1180,1080'), 311: BOX('CR311', '700,800,1380,1080')}
BP = {0: BOX('BP0', '0,0,1,1'), 311: BOX('BP311', '0,0,1,1')}
CP = {0: BOX('CP0', '0,0,1,1'), 311: BOX('CP311', '0,0,1,1')}


def img(v, f):
    return Image.open(C + '/%s/f_%04d.png' % (v, f)).convert('RGB')


def mean(im, b):
    s = ImageStat.Stat(im.crop(b))
    return tuple(round(x, 1) for x in s.mean), tuple(e[1] for e in s.extrema)


def measure():
    for f in (0, 311):
        for v in V:
            im = img(v, f)
            bm, bx = mean(im, BP[f]); cm, _ = mean(im, CP[f])
            print('f%03d %-2s blouse %s max %s  cardigan %s' % (f, v, bm, bx, cm))


def sheet():
    cells = []
    for f in (0, 311):
        row = []
        for v in V:
            t = img(v, f).crop(CROP[f])
            dr = ImageDraw.Draw(t)
            lab = '%s  f%03d' % (v, f)
            dr.rectangle((0, 0, 8 * len(lab) + 16, 22), fill=(0, 0, 0)); dr.text((8, 5), lab, fill=(255, 255, 0))
            row.append(t)
        cells.append(row)
    w = max(c.size[0] for r in cells for c in r); h0 = cells[0][0].size[1]; h1 = cells[1][0].size[1]
    s = Image.new('RGB', (w * 4, h0 + h1), (40, 40, 40))
    for i, t in enumerate(cells[0]): s.paste(t, (i * w, 0))
    for i, t in enumerate(cells[1]): s.paste(t, (i * w, h0))
    s.save(R + '/drafts/animtest/H10_blouse_colour.png'); print('saved', s.size)


if __name__ == '__main__':
    {'measure': measure, 'sheet': sheet}[sys.argv[1]]()
