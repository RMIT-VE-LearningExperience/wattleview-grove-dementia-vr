# H7 picture tools (run with system python, outside Unreal).
#   python pics.py contact      -> drafts/animtest/H7_v2_contact.png (every 28th frame of clips/v2_frames, 4 cols x 960)
#   python pics.py measure      -> face mean luma per eye variant (A/B/C) at f000 and f311, percent change vs A
#   python pics.py crops        -> H7_eye_crops_f000.png / _f311.png (600x220 eye crops of A|B|C, scaled 2x, stacked)
import sys, os
from PIL import Image, ImageDraw, ImageStat
R = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters'
D = R + '/drafts/animtest'
# face boxes (x0,y0,x1,y1) and eye-crop centres, read from the v2 frames
FACE = {'f000': (930, 330, 1260, 700), 'f311': (790, 300, 1190, 780)}
EYEC = {'f000': (1000, 405), 'f311': (955, 420)}


def contact():
    fr = list(range(0, 312, 28))[:12]
    w, h = 960, 540
    sheet = Image.new('RGB', (4 * w, 3 * h))
    dr = ImageDraw.Draw(sheet)
    for n, f in enumerate(fr):
        im = Image.open(R + '/clips/v2_frames/f_%04d.png' % f).convert('RGB').resize((w, h), Image.LANCZOS)
        x, y = (n % 4) * w, (n // 4) * h
        sheet.paste(im, (x, y))
        dr.text((x + 10, y + 10), 'f%03d  %.2fs' % (f, f / 24.0), fill=(255, 255, 0))
    sheet.save(D + '/H7_v2_contact.png')
    print('contact', fr)


def luma(path, box):
    im = Image.open(path).convert('L').crop(box)
    return ImageStat.Stat(im).mean[0]


def measure():
    for f in ('f000', 'f311'):
        a = luma(D + '/H7_eye_A_%s.png' % f, FACE[f])
        out = ['%s A %.2f' % (f, a)]
        for v in ('B', 'C'):
            p = D + '/H7_eye_%s_%s.png' % (v, f)
            if os.path.exists(p):
                b = luma(p, FACE[f]); out.append('%s %.2f (%+.2f%%)' % (v, b, (b - a) / a * 100))
        cx, cy = EYEC[f]
        eb = (cx - 300, cy - 30, cx + 300, cy + 30)
        out.append('| eye band A %.2f' % luma(D + '/H7_eye_A_%s.png' % f, eb))
        for v in ('B', 'C'):
            p = D + '/H7_eye_%s_%s.png' % (v, f)
            if os.path.exists(p): out.append('%s %.2f' % (v, luma(p, eb)))
        print(' '.join(out))


def crops():
    for f in ('f000', 'f311'):
        cx, cy = EYEC[f]
        box = (cx - 300, cy - 110, cx + 300, cy + 110)
        tiles = []
        for v in ('A', 'B', 'C'):
            im = Image.open(D + '/H7_eye_%s_%s.png' % (v, f)).convert('RGB').crop(box).resize((1200, 440), Image.LANCZOS)
            ImageDraw.Draw(im).text((10, 10), v, fill=(255, 255, 0))
            tiles.append(im)
        sheet = Image.new('RGB', (1200, 440 * 3))
        for i, t in enumerate(tiles): sheet.paste(t, (0, i * 440))
        sheet.save(D + '/H7_eye_crops_%s.png' % f)
        print('crops', f, box)


if __name__ == '__main__':
    {'contact': contact, 'measure': measure, 'crops': crops}[sys.argv[1]]()
