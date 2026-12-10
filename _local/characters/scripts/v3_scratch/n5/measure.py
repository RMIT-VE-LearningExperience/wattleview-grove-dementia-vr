# N5 patch measure (system Python: PIL + numpy).
# usage: python measure.py <png> <view>   view in shoulder|chest ; prints JSON line and writes <png>_patches.png
import sys, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw
# patch centres (x,y), 40x40, about 30 px from the border to each side. B = Body side, F = Face side.
P = {
    'shoulder': {'B': (830, 500), 'F': (925, 500)},
    'chest':    {'F': (700, 575), 'B': (700, 675)},
}
H = 20
def srgb2lin(c):
    c = c / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lab(rgb):
    l = srgb2lin(np.asarray(rgb, float))
    M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = M @ l / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])
def de2000(a, b):
    L1, a1, b1 = a; L2, a2, b2 = b
    C1 = np.hypot(a1, b1); C2 = np.hypot(a2, b2); Cm = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p = (1 + G) * a1; a2p = (1 + G) * a2
    C1p = np.hypot(a1p, b1); C2p = np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360; h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp = L2 - L1; dCp = C2p - C1p
    dh = h2p - h1p
    if C1p * C2p == 0: dh = 0
    elif dh > 180: dh -= 360
    elif dh < -180: dh += 360
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lm = (L1 + L2) / 2; Cmp = (C1p + C2p) / 2
    hs = h1p + h2p
    if C1p * C2p == 0: hm = hs
    elif abs(h1p - h2p) <= 180: hm = hs / 2
    else: hm = (hs + 360) / 2 if hs < 360 else (hs - 360) / 2
    T = 1 - 0.17 * np.cos(np.radians(hm - 30)) + 0.24 * np.cos(np.radians(2 * hm)) + 0.32 * np.cos(np.radians(3 * hm + 6)) - 0.20 * np.cos(np.radians(4 * hm - 63))
    dth = 30 * np.exp(-((hm - 275) / 25) ** 2)
    Rc = 2 * np.sqrt(Cmp ** 7 / (Cmp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lm - 50) ** 2 / np.sqrt(20 + (Lm - 50) ** 2)
    Sc = 1 + 0.045 * Cmp; Sh = 1 + 0.015 * Cmp * T
    Rt = -np.sin(np.radians(2 * dth)) * Rc
    return float(np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh)))
def main(fn, view):
    im = Image.open(fn).convert('RGB')
    a = np.asarray(im, float)
    Y = Image.fromarray(np.clip(0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2], 0, 255).astype(np.uint8))
    Yf = np.asarray(Y, float); Yb = np.asarray(Y.filter(ImageFilter.GaussianBlur(3)), float)
    hp = Yf - Yb
    R = {'file': fn.replace('\\', '/').split('/')[-1], 'view': view}
    labs = {}
    dr = ImageDraw.Draw(im)
    for k, (x, y) in P[view].items():
        pa = a[y - H:y + H, x - H:x + H].reshape(-1, 3)
        m = pa.mean(0)
        labs[k] = lab(m)
        R[k] = {'srgb': [round(v, 1) for v in m], 'lab': [round(v, 2) for v in labs[k]], 'detail': round(float(hp[y - H:y + H, x - H:x + H].std()), 3)}
        dr.rectangle([x - H, y - H, x + H, y + H], outline=(0, 255, 0) if k == 'B' else (0, 0, 255), width=2)
    R['dE2000'] = round(de2000(labs['F'], labs['B']), 2)
    R['dE76'] = round(float(np.linalg.norm(labs['F'] - labs['B'])), 2)
    dF, dB = R['F']['detail'], R['B']['detail']
    R['detail_ratio_B_over_F'] = round(dB / dF, 3)
    if '--boxes' in sys.argv:
        import os
        im.crop((max(0, P[view]['F'][0] - 300), max(0, min(P[view]['F'][1], P[view]['B'][1]) - 250), min(1920, P[view]['F'][0] + 300), min(1080, max(P[view]['F'][1], P[view]['B'][1]) + 250))).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boxes_' + R['file']))
    print(json.dumps(R))
if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
