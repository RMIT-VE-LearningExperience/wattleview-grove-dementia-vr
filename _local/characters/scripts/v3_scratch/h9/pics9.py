# H9 picture tools (system python).
#   python pics9.py contact             -> drafts/animtest/H9_v2b_contact.png (every 28th frame of clips/v2b_frames)
#   python pics9.py shimmer             -> drafts/animtest/H9_weave_shimmer.png (collar crops f150-152, f300-302, 2x) + diffs
#   python pics9.py eyecmp A B out      -> side-by-side eye crops of two clip frames at 2x (box env EBOX)
#   python pics9.py seam                -> H9_blink_seam_compare.png (v2b_frames vs h9_seam)
#   python pics9.py strip               -> H9_blink_strip.png (clips/h9_blink_test f56..76 step 2)
#   python pics9.py diff a b box
import sys, os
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


def contact(run='v2b'):
    fr = list(range(0, 312, 28))[:12]
    w, h = 960, 540
    sheet = Image.new('RGB', (4 * w, 3 * h))
    dr = ImageDraw.Draw(sheet)
    for n, f in enumerate(fr):
        im = rgb(C + '/%s_frames/f_%04d.png' % (run, f)).resize((w, h), Image.LANCZOS)
        x, y = (n % 4) * w, (n // 4) * h
        sheet.paste(im, (x, y))
        dr.text((x + 10, y + 10), 'f%03d  %.2fs' % (f, f / 24.0), fill=(255, 255, 0))
    sheet.save(D + '/H9_%s_contact.png' % run)
    print('contact', fr)


def shimmer():
    boxes = {150: tuple(int(v) for v in os.environ.get('B1', '820,600,1220,820').split(',')),
             300: tuple(int(v) for v in os.environ.get('B2', '760,640,1160,860').split(','))}
    rows = []
    for base, bx in boxes.items():
        row = []
        prev = None
        for f in (base, base + 1, base + 2):
            im = rgb(C + '/v2b_frames/f_%04d.png' % f).crop(bx)
            if prev is not None:
                d = ImageChops.difference(prev, im)
                print('f%d->f%d collar mean diff %.2f max %s' % (f - 1, f, sum(ImageStat.Stat(d).mean) / 3, d.getextrema()))
            prev = im
            row.append(lab(im.resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), Image.LANCZOS), 'f%03d' % f))
        rows.append(row)
    w, h = rows[0][0].size
    sheet = Image.new('RGB', (w * 3, h * 2))
    for j, r in enumerate(rows):
        for i, t in enumerate(r): sheet.paste(t.resize((w, h)), (i * w, j * h))
    sheet.save(D + '/H9_weave_shimmer.png'); print('saved', sheet.size)


def eyecmp(a, b, out):
    bx = tuple(int(v) for v in os.environ.get('EBOX', '700,300,1300,560').split(','))
    ta = lab(rgb(a).crop(bx).resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), Image.LANCZOS), os.path.basename(a))
    tb = lab(rgb(b).crop(bx).resize(((bx[2] - bx[0]) * 2, (bx[3] - bx[1]) * 2), Image.LANCZOS), os.path.basename(b))
    s = Image.new('RGB', (ta.size[0], ta.size[1] * 2)); s.paste(ta, (0, 0)); s.paste(tb, (0, ta.size[1]))
    s.save(out); print('saved', out, s.size)


def seam():
    box = tuple(int(v) for v in os.environ.get('SBOX', '700,250,1500,1080').split(','))
    rows = []
    for f in (0, 140, 311):
        a = rgb(C + '/v2b_frames/f_%04d.png' % f); b = rgb(C + '/h9_seam/f_%04d.png' % f)
        d = ImageChops.difference(a, b)
        print('f%03d full mean diff %.2f  box diff %.2f' % (f, sum(ImageStat.Stat(d).mean) / 3,
                                                          sum(ImageStat.Stat(d.crop(box)).mean) / 3))
        dd = d.crop(box).point(lambda v: min(255, v * 4))
        rows.append([lab(a.crop(box), 'f%03d leader (v2b)' % f), lab(b.crop(box), 'f%03d face anim' % f),
                     lab(dd, 'diff x4')])
    w, h = rows[0][0].size
    sheet = Image.new('RGB', (w * 3, h * 3))
    for j, r in enumerate(rows):
        for i, t in enumerate(r): sheet.paste(t, (i * w, j * h))
    sheet = sheet.resize((sheet.size[0] // 2, sheet.size[1] // 2), Image.LANCZOS)
    sheet.save(D + '/H9_blink_seam_compare.png'); print('saved', sheet.size)


def strip():
    cx, cy = [int(v) for v in os.environ.get('EYEC', '960,420').split(',')]
    box = (cx - 200, cy - 60, cx + 200, cy + 60)
    tiles = []
    for f in range(56, 77, 2):
        im = rgb(C + '/h9_blink_test/f_%04d.png' % f).crop(box).resize((800, 240), Image.LANCZOS)
        tiles.append(lab(im, 'f%03d %.3fs' % (f, f / 24.0)))
    cols = 2; rows = (len(tiles) + 1) // 2
    sheet = Image.new('RGB', (800 * cols, 240 * rows))
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 800, (i // cols) * 240))
    sheet.save(D + '/H9_blink_strip.png'); print('saved', sheet.size, box)


def seam2():
    # rows f0/140/216/311: v2b (leader) | h9_seam (face anim) | neck crop 2x v2b | anim | hairline crop 2x v2b | anim
    nb = tuple(int(v) for v in os.environ.get('NBOX', '960,640,1410,910').split(','))
    hb = tuple(int(v) for v in os.environ.get('HBOX', '800,150,1250,420').split(','))
    rows = []
    for f in (0, 140, 216, 311):
        a = rgb(C + '/v2b_frames/f_%04d.png' % f); b = rgb(C + '/h9_seam/f_%04d.png' % f)
        for nm, bx in (('full', (0, 0, 1920, 1080)), ('neck', nb), ('hair', hb)):
            d = ImageChops.difference(a.crop(bx), b.crop(bx))
            print('f%03d %s mean diff %.2f' % (f, nm, sum(ImageStat.Stat(d).mean) / 3))
        r = [lab(a.resize((960, 540), Image.LANCZOS), 'f%03d leader v2b' % f), lab(b.resize((960, 540), Image.LANCZOS), 'f%03d face anim' % f)]
        for nm, bx in (('neck', nb), ('hair', hb)):
            r.append(lab(a.crop(bx).resize((900, 540), Image.LANCZOS), '%s leader 2x' % nm))
            r.append(lab(b.crop(bx).resize((900, 540), Image.LANCZOS), '%s anim 2x' % nm))
        rows.append(r)
    sheet = Image.new('RGB', (960 * 2 + 900 * 4, 540 * 4))
    for j, r in enumerate(rows):
        x = 0
        for t in r: sheet.paste(t, (x, j * 540)); x += t.size[0]
    sheet.save(D + '/H9_blink_seam_compare.png'); print('saved', sheet.size)


def diff(a, b, box):
    bx = tuple(int(v) for v in box.split(','))
    d = ImageChops.difference(rgb(a).crop(bx), rgb(b).crop(bx))
    print('mean diff %.3f max %s' % (sum(ImageStat.Stat(d).mean) / 3, d.getextrema()))


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'diff': diff(*sys.argv[2:5])
    elif a == 'eyecmp': eyecmp(*sys.argv[2:5])
    elif a == 'contact': contact(*sys.argv[2:3])
    else: { 'shimmer': shimmer, 'seam': seam, 'seam2': seam2, 'strip': strip}[a]()
