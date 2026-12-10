# E14 step A: mean sRGB of a lit slipper-upper patch and a lit cardigan patch in a shot-1 f0 still. python slipmeas.py <png>
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGB')
P = {'slip_R': (1035, 953, 1070, 972), 'slip_L': (928, 950, 958, 966), 'card': (1000, 300, 1060, 360)}
for k, b in P.items():
    px = list(im.crop(b).getdata()); n = len(px)
    print(k, b, tuple(round(sum(p[i] for p in px) / n, 1) for i in range(3)))
if len(sys.argv) > 2: im.crop((900, 200, 1200, 420)).resize((900, 660), Image.NEAREST).save(sys.argv[2])
