# B14 patch meter: mean sRGB (0-255, mean of R,G,B) of fixed boxes per still.
import sys, os
from PIL import Image
import numpy as np
P = {  # (x0,y0,x1,y1)
 'f_0000': dict(headL=(820,80,900,180), headR=(1100,80,1180,180), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0095': dict(headL=(820,80,900,180), headR=(1100,80,1180,180), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0096': dict(headL=(650,100,760,220), headR=(1080,100,1190,220), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0183': dict(headL=(650,100,760,220), headR=(1080,100,1190,220), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0184': dict(headL=(500,200,700,400), headR=(1600,150,1800,350), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0240': dict(headL=(400,200,600,400), headR=(1650,150,1850,350), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
 'f_0311': dict(headL=(400,200,600,400), headR=(1650,150,1850,350), edgeL=(0,300,80,500), edgeR=(1840,300,1920,500)),
}
for d in sys.argv[1:]:
    for k, boxes in P.items():
        fp = os.path.join(d, k + '.png')
        if not os.path.exists(fp): continue
        a = np.asarray(Image.open(fp).convert('RGB')).astype(float)
        s = ' '.join('%s %.1f' % (n, a[y0:y1, x0:x1].mean()) for n, (x0, y0, x1, y1) in boxes.items())
        print(os.path.basename(d.rstrip('/')), k, s)
