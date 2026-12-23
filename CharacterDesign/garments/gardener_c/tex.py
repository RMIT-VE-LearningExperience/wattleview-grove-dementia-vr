"""tex.py: Canvas (0.42 m tile) and Chambray (0.24 m tile), 2048, seamless, near-white colour maps. python tex.py NAME"""
import numpy as np,sys,os
from PIL import Image
N=2048; OUT=os.path.dirname(os.path.abspath(__file__))+'/tex/'; os.makedirs(OUT,exist_ok=True)
fx=np.fft.fftfreq(N)[:,None]; fy=np.fft.rfftfreq(N)[None]
def blur(a,sx,sy=None): sy=sx if sy is None else sy; return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*np.pi**2*((fy*sx)**2+(fx*sy)**2)),s=a.shape)
def nz(r,sx,sy=None): a=blur(r.normal(size=(N,N)),sx,sy); return (a-a.mean())/a.std()
def save(n,h,col,k,rough,ao):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; m=np.dstack([-gx,-gy,np.ones_like(h)]); m/=np.linalg.norm(m,axis=2,keepdims=True); I=lambda a:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
    I(m*.5+.5).save(OUT+n+'_NormalDX.png'); I(col).save(OUT+n+'_Colour.png'); I(np.dstack([ao,rough,np.zeros_like(h)])).save(OUT+n+'_Surface.png'); print(n,'mean',col.reshape(-1,3).mean(0).round(2),'normal std',m[...,:2].std().round(3))
y,x=np.mgrid[0:N,0:N]/N
def weave(T,r,wob,soft=1.):
    u=(x+wob*nz(r,26)/T)*T; v=(y+wob*nz(r,26)/T)*T; i,j=np.floor(u).astype(int),np.floor(v).astype(int); fu,fv=u-i-.5,v-j-.5; over=((i+j)%2==0); a=np.cos(np.pi*fu*.92); b=np.cos(np.pi*fv*.92)
    wa=r.normal(size=T); we=r.normal(size=T); warp=a*(.62+.38*np.cos(np.pi*fv)*np.where(over,1,-1)); weft=b*(.62+.38*np.cos(np.pi*fu)*np.where(over,-1,1)); top=warp>weft; h=np.maximum(warp,weft); return h,top,wa[i%T],we[j%T]
def canvas():
    r=np.random.default_rng(4); h,top,wa,we=weave(420,r,.35); yarn=np.where(top,wa,we); stain=nz(r,90)*.5+nz(r,170)*.5; worn=np.clip(nz(r,34)*.6+nz(r,120)*.8,-2,2); spot=np.clip(nz(r,22)+.7*nz(r,95)-1.75,0,1.2)
    c=.60*(1+.018*yarn+.022*stain+.022*worn+.03*nz(r,1.2))*(.74+.26*np.clip(h,0,1))*(1-.05*spot); warm=.012*stain; col=np.dstack([c*(1+warm),c,c*(1-warm*1.6)]); save('Canvas2',h+.05*yarn+.10*nz(r,1.5),col,1.0,np.clip(.86+.03*worn,0,1),np.clip(.80+.2*h,0,1))
def chambray():
    r=np.random.default_rng(7); h,top,wa,we=weave(400,r,.30); fade=np.clip(nz(r,70)*.6+nz(r,150)*.8,-2,2); slub=nz(r,1.2,60)*.5+nz(r,60,1.2)*.5; base=np.where(top[...,None],np.array([.40,.47,.56]),np.array([.62,.67,.72])); c=base*(1+.035*fade+.010*slub+.018*np.where(top,wa,we))[...,None]*(.80+.20*np.clip(h,0,1))[...,None]
    save('Chambray2',h+.04*slub,c,.75,np.clip(.88+.02*fade,0,1),np.clip(.85+.15*h,0,1))
dict(Canvas=canvas,Chambray=chambray)[sys.argv[1]]()
