"""plaid2.py: the soft plaid of 23 December (low contrast, taupe and cream; simple pattern as Dementia Australia advises). _Colour sRGB, _NormalDX (green down), _Surface R=AO G=roughness B=height."""
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; from scipy.spatial import cKDTree
import os; D=os.path.dirname(os.path.abspath(__file__))+'/fabrics/'; S=1024; rng=np.random.default_rng(5); G=lambda a,s:gf(a,s,mode='wrap')
def noise(s): n=G(rng.standard_normal((S,S)),s); return n/n.std()
def save(n,col,h,rough,k,ao=None,alpha=None):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,1,0)-np.roll(h,-1,0))*k; N=np.stack([-gx,gy,np.ones_like(h)],2)   # image row down = -v; DX green = -v
    N/=np.linalg.norm(N,axis=2,keepdims=True); f=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); f(N*.5+.5).save(D+n+'_NormalDX.png')
    if col is not None: c=col if alpha is None else np.dstack([col,alpha]); f(c).save(D+n+'_Colour.png')
    ao=np.clip(.72+.28*(h-h.min())/np.ptp(h)*1.5,0,1) if ao is None else ao; f(np.dstack([ao,rough,(h-h.min())/np.ptp(h)])).save(D+n+'_Surface.png')
y,x=np.mgrid[0:S,0:S]+.5
# ---- plaid flannel, 2/2 twill, repeat 66 mm: dark band with a thin yellow line in its middle, cream band
T=128; p=S/T; i=(x/p).astype(int); j=(y/p).astype(int); fx=x/p-i; fy=y/p-j
def yarn(k):
    u=k/T; dark=(u<.25)|(u>=.75); c=np.where(dark[...,None],[136,120,102],[218,207,184]); ye=(np.minimum(u,1-u)<.0135); c=np.where(ye[...,None],[184,154,104],c); return c/255.
v1=rng.normal(1,.035,T); v2=rng.normal(1,.035,T); up=((i+j)%4)<2
cw=yarn(i)*v1[i][...,None]; cf=yarn(j)*v2[j][...,None]
hw=np.cos((fx-.5)*np.pi*.95)*(.75+.25*np.cos(((i+j)%4+fy-1.)*np.pi*.5)); hf=np.cos((fy-.5)*np.pi*.95)*(.75+.25*np.cos((((i+j)%4)-2+fx-1.)*np.pi*.5)); h=np.where(up,hw,hf); fz=noise(1.2)*.10+noise(5)*.05; h=G(h,.8)+fz*.7
c=np.where(up[...,None],cw,cf); c=np.stack([G(c[...,k],.9) for k in range(3)],2); fib=1+.045*noise(1.)+.03*noise(14); c=c*(.80+.20*np.clip(h,0,1))[...,None]*fib[...,None]
save('Plaid2',c,h,np.clip(.86+.03*noise(2),0,1),1.6)
