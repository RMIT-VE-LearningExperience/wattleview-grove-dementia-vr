"""fabrics.py: self-made tiling maps. _Colour sRGB, _NormalDX (green down), _Surface R=AO G=roughness B=height."""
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
    u=k/T; dark=(u<.25)|(u>=.75); c=np.where(dark[...,None],[70,62,56],[226,219,201]); ye=(np.minimum(u,1-u)<.0135); c=np.where(ye[...,None],[205,166,92],c); return c/255.
v1=rng.normal(1,.035,T); v2=rng.normal(1,.035,T); up=((i+j)%4)<2
cw=yarn(i)*v1[i][...,None]; cf=yarn(j)*v2[j][...,None]
hw=np.cos((fx-.5)*np.pi*.95)*(.75+.25*np.cos(((i+j)%4+fy-1.)*np.pi*.5)); hf=np.cos((fy-.5)*np.pi*.95)*(.75+.25*np.cos((((i+j)%4)-2+fx-1.)*np.pi*.5)); h=np.where(up,hw,hf); fz=noise(1.2)*.10+noise(5)*.05; h=G(h,.8)+fz*.7
c=np.where(up[...,None],cw,cf); c=np.stack([G(c[...,k],.9) for k in range(3)],2); fib=1+.045*noise(1.)+.03*noise(14); c=c*(.80+.20*np.clip(h,0,1))[...,None]*fib[...,None]
save('Plaid',c,h,np.clip(.86+.03*noise(2),0,1),1.6)
# ---- rib knit for the polo collar and sleeve bands, repeat 24 mm x 24 mm, 16 ribs, neutral grey (use the tint)
r=np.abs(np.cos(x/S*np.pi*16)); lo=np.abs(((y/S*24+.25*np.abs(((x/S*32)%1)-.5)*2)%1)-.5)*2; h=r**.8+.30*(1-lo)*r+.05*noise(1.3); h=G(h,1.2); c=(.55+.45*np.clip(h/1.2,0,1))*(1+.03*noise(1.2)+.02*noise(10)); save('Rib',np.repeat(np.clip(c,0,1)[...,None],3,2),h,np.clip(.88+.02*noise(2),0,1),3.2)
# ---- leather grain, repeat 40 mm
n=2600; P=rng.random((n,2))*S; Q=np.vstack([P+[a*S,b*S] for a in(-1,0,1) for b in(-1,0,1)]); d=cKDTree(Q).query(np.stack([x.ravel(),y.ravel()],1),2)[0]; e=(d[:,1]-d[:,0]).reshape(S,S); h=G(1-np.exp(-e/3.2),1.)+.10*noise(7)+.05*noise(30); por=G((rng.random((S,S))>.9993).astype(float),1.4)*9; h-=por*.35; c=1-.10*np.exp(-e/2.5)+.03*noise(40)+.02*noise(4); save('Leather',np.repeat(np.clip(c*.93,0,1)[...,None],3,2),h,np.clip(.42+.05*noise(12)+.10*np.exp(-e/2.5),0,1),1.3)
# ---- stitch: one stitch in the tile; alpha = the thread. U along the seam 3.2 mm, V 0.9 mm
u=(x/S-.5)*2; v=(y/S-.5)*2; a=np.clip((1-(np.abs(u)/.86)**4-(v/.72)**2)*3.5,0,1); tw=.5+.5*np.cos((x/S*9+v*.5)*2*np.pi); h=np.sqrt(np.clip(1-(v/.75)**2,0,1))*np.clip((1-(np.abs(u)/.9)**6)*2,0,1)+.12*tw*a; c=np.repeat((.62+.30*tw*.6+.12*h)[...,None],3,2); 
for f_ in('Stitch',): save(f_,np.clip(c,0,1),G(h,2),np.full((S,S),.7),14.,alpha=a)
for f_ in('Stitch_Colour','Stitch_NormalDX','Stitch_Surface'): Image.open(D+f_+'.png').resize((128,128),1).save(D+f_+'.png')
