"""lines.py DIR OUT base w1 w2 w3 : base normal (NP.png) x base + wrinkle maps of expression x weight, for fine age lines at rest"""
import sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as G
d,o,b,w1,w2,w3=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]); L=lambda n:np.asarray(Image.open(f'{d}/{n}.png').convert('RGB'),float)[...,:2]/127.5-1
n=L('NP')*b; H,W,_=n.shape; yy=np.mgrid[0:H,0:W][0]
fade=np.clip((1500-yy)/200,0,1)[...,None]         # face only, no extra neck lines
for k,w in ((1,w1),(2,w2),(3,w3)):
    m=L(f'NORMAL_ANIMATED_WM{k}'); m=m-np.median(m,axis=(0,1)); print(k,np.abs(m).max().round(2)); n=n+w*m*fade
n=np.clip(n,-.95,.95); z=np.sqrt(np.clip(1-(n**2).sum(-1,keepdims=True),.05,1)); v=np.concatenate([n,z],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True)
Image.fromarray(((v*.5+.5)*255+.5).astype('uint8')).save(o)
