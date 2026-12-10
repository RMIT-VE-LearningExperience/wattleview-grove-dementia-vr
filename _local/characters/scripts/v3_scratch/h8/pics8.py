# H8 picture tools (system python).
#   python pics8.py olive   -> drafts/animtest/H8_olive_compare.png + patch colour numbers
#   python pics8.py weave   -> drafts/animtest/H8_weave_compare.png
#   python pics8.py seam    -> drafts/animtest/H8_blink_seam_compare.png
#   python pics8.py strip   -> drafts/animtest/H8_blink_strip.png
#   python pics8.py diff a b box -> mean abs diff
import sys, os, colorsys
from PIL import Image, ImageDraw, ImageStat, ImageChops
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters'
D = R + '/drafts/animtest'
C = R + '/clips'


def rgb(p):
    return Image.open(p).convert('RGB')


def lab(im, t):
    dr = ImageDraw.Draw(im)
    dr.rectangle((0, 0, 8 * len(t) + 16, 22), fill=(0, 0, 0))
    dr.text((8, 5), t, fill=(255, 255, 0))
    return im


def mean(im, box):
    return [round(v, 1) for v in ImageStat.Stat(im.crop(box)).mean]


def hue(c):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255.0 for x in c])
    return round(h * 360, 1), round(s, 3), round(v, 3)


def olive():
    box = (1060, 400, 1400, 800)          # her left cheek + jaw (shadow side), f140
    patch = (1150, 560, 1230, 640)        # olive patch centre
    lit = (930, 600, 1010, 660)           # lit cheek near the nose/mouth (reference)
    tiles = []
    for tag, p in (('A0 ref (eye light B)', C + '/h8_olive_A0/f_0140.png'),
                   ('A1 Fill+FillR warm (1,.92,.84)', C + '/h8_olive_A1/f_0140.png'),
                   ('A2 Fill+FillR +40%', C + '/h8_olive_A2/f_0140.png'),
                   ('A3 base colour buffer', C + '/h8_olive_A3/f_0140_rgb.png')):
        im = rgb(p)
        m = mean(im, patch); l = mean(im, lit)
        print('%-32s patch %s hsv %s | lit %s hsv %s' % (tag, m, hue(m), l, hue(l)))
        t = im.crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2), Image.LANCZOS)
        dr = ImageDraw.Draw(t)
        pb = [(v - o) * 2 for v, o in zip(patch, (box[0], box[1], box[0], box[1]))]
        dr.rectangle(pb, outline=(0, 255, 255))
        tiles.append(lab(t, tag))
    w, h = tiles[0].size
    sheet = Image.new('RGB', (w * len(tiles), h))
    for i, t in enumerate(tiles): sheet.paste(t, (i * w, 0))
    sheet.save(D + '/H8_olive_compare.png')
    print('saved', sheet.size)


def weave():
    tiles = []
    box = tuple(int(v) for v in os.environ.get('WBOX', '700,560,1300,900').split(','))
    cbox = tuple(int(v) for v in os.environ.get('CBOX', '560,300,1360,800').split(','))
    rows = []
    for kind, bx in (('f311', box), ('close', cbox)):
        row = []
        for v in ('0', 'A', 'B'):
            im = rgb(D + '/H8_weave_%s_%s.png' % (v, kind)).crop(bx)
            sc = 2 if kind == 'f311' else 1
            im = im.resize(((bx[2] - bx[0]) * sc, (bx[3] - bx[1]) * sc), Image.LANCZOS)
            row.append(lab(im, '%s %s' % (v, kind)))
        rows.append(row)
    W = max(sum(t.size[0] for t in r) for r in rows)
    H = sum(r[0].size[1] for r in rows)
    sheet = Image.new('RGB', (W, H)); y = 0
    for r in rows:
        x = 0
        for t in r: sheet.paste(t, (x, y)); x += t.size[0]
        y += r[0].size[1]
    sheet.save(D + '/H8_weave_compare.png'); print('saved', sheet.size)


def seam():
    box = tuple(int(v) for v in os.environ.get('SBOX', '700,250,1500,1080').split(','))
    rows = []
    for f in (0, 140, 311):
        a = rgb(C + '/v2_frames/f_%04d.png' % f); b = rgb(C + '/h8_seam/f_%04d.png' % f)
        d = ImageChops.difference(a, b)
        print('f%03d full mean diff %.2f  box diff %.2f' % (f, sum(ImageStat.Stat(d).mean) / 3,
                                                          sum(ImageStat.Stat(d.crop(box)).mean) / 3))
        dd = d.crop(box).point(lambda v: min(255, v * 4))
        rows.append([lab(a.crop(box), 'f%03d leader (v2)' % f), lab(b.crop(box), 'f%03d face anim' % f),
                     lab(dd, 'diff x4')])
    w, h = rows[0][0].size
    sheet = Image.new('RGB', (w * 3, h * 3))
    for j, r in enumerate(rows):
        for i, t in enumerate(r): sheet.paste(t, (i * w, j * h))
    sheet = sheet.resize((sheet.size[0] // 2, sheet.size[1] // 2), Image.LANCZOS)
    sheet.save(D + '/H8_blink_seam_compare.png'); print('saved', sheet.size)


def strip():
    meta = os.environ.get('EYEC', '960,420')
    cx, cy = [int(v) for v in meta.split(',')]
    box = (cx - 200, cy - 60, cx + 200, cy + 60)
    tiles = []
    for f in range(56, 77, 2):
        im = rgb(C + '/h8_blink_test/f_%04d.png' % f).crop(box).resize((800, 240), Image.LANCZOS)
        tiles.append(lab(im, 'f%03d %.3fs' % (f, f / 24.0)))
    cols = 2; rows = (len(tiles) + 1) // 2
    sheet = Image.new('RGB', (800 * cols, 240 * rows))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 800, (i // cols) * 240))
    sheet.save(D + '/H8_blink_strip.png'); print('saved', sheet.size, box)


def diff(a, b, box):
    bx = tuple(int(v) for v in box.split(','))
    d = ImageChops.difference(rgb(a).crop(bx), rgb(b).crop(bx))
    print('mean diff %.3f max %s' % (sum(ImageStat.Stat(d).mean) / 3, d.getextrema()))


if __name__ == '__main__':
    if sys.argv[1] == 'diff':
        diff(*sys.argv[2:5])
    else:
        {'olive': olive, 'weave': weave, 'seam': seam, 'strip': strip}[sys.argv[1]]()
