import numpy as np, sys
from PIL import Image
D='frames/'
def load(n,zc,wd,thr=8):
    a=np.asarray(Image.open(D+n+'.png').convert('L')).astype(int); h,w=a.shape; s=wd/w
    return a>thr,s,(lambda r: zc+(h/2-r)*s),(lambda zz: int(round(h/2-(zz-zc)/s)))
tag=sys.argv[1]
mask,s,z,rz=load(tag+'_front',80,300); rows=np.where(mask.any(1))[0]
top=z(rows.min()); bot=z(rows.max()); print('stature top %.1f bottom %.1f -> %.1f'%(top,bot,top-bot))
for v in ('front','side'):
    mask,s,z,rz=load(tag+'_'+v,80,300); print(v)
    for zz in np.arange(150,96,-1.0):
        r=rz(zz); c=np.where(mask[r])[0]
        if len(c): 
            # widest single run containing centre
            print('  z %5.1f span %5.1f min %6.1f max %6.1f'%(zz,(c.max()-c.min())*s,(c.min()-960)*s,(c.max()-960)*s))
