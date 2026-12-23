"""neckclean.py IN.png OUT.png [grain] [keep]: flatten deep neck folds in a MetaHuman face normal image (2048). Where the relief is stronger than normal skin grain, it is reduced to the grain level; the face above the jaw is not changed."""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
i,o=sys.argv[1:3]; g=float(sys.argv[3]) if len(sys.argv)>3 else .035; keep=float(sys.argv[4]) if len(sys.argv)>4 else .12
a=np.asarray(Image.open(i).convert('RGB'),float); n=a[...,:2]/127.5-1; H,W,_=n.shape; y,x=np.mgrid[0:H,0:W]; r=np.hypot(x-1024,y-900)
m=np.clip((r-610)/90,0,1)*np.clip((y-1180)/120,0,1); m=m*m*(3-2*m)
bl=np.stack([G(n[...,k],14) for k in(0,1)],-1); d=n-bl; e=np.sqrt(G((d**2).sum(-1),7)); gain=np.minimum(1,g/np.maximum(e,1e-6))
wide=np.stack([G(n[...,k],70) for k in(0,1)],-1); new=wide+(bl-wide)*keep+d*gain[...,None]
v=n*(1-m[...,None])+new*m[...,None]; z=np.sqrt(np.clip(1-(v**2).sum(-1,keepdims=True),.05,1)); v=np.concatenate([v,z],-1)
print('grain on cheek %.3f, fold energy max %.3f, changed %.1f%%'%(np.median(e[1100:1300,500:800]),e[1500:].max(),100*(m>.5).mean())); Image.fromarray(((v*.5+.5)*255+.5).astype('uint8')).save(o)
b=Image.new('RGB',(1600,800)); b.paste(Image.open(i).convert('RGB').resize((800,800)),(0,0)); b.paste(Image.open(o).resize((800,800)),(800,0)); b.save('/tmp/star3/t.jpg')
