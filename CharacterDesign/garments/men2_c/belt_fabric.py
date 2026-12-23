"""belt_fabric.py: full-grain belt leather, one tile = 300 mm along x 40 mm across the strap (edges burnished dark) -> fabrics/Belt_*.png"""
import numpy as np,os; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; from scipy.spatial import cKDTree
D=os.path.dirname(os.path.abspath(__file__))+'/fabrics/'; W,H=4096,512; rng=np.random.default_rng(11); y,x=np.mgrid[0:H,0:W].astype(np.float32)+.5; mm=W/300.
G=lambda a,s:gf(a,s,mode='wrap')
def noise(s): n=G(rng.standard_normal((H,W)).astype(np.float32),s); return n/n.std()
n=26000; P=rng.random((n,2))*[W,H]; Q=np.vstack([P+[a*W,b*H] for a in(-1,0,1) for b in(-1,0,1)]); Q=Q[(Q[:,0]>-60)&(Q[:,0]<W+60)&(Q[:,1]>-60)&(Q[:,1]<H+60)]
wx=x+noise(6)*2.2; wy=y+noise(6)*2.2; d=cKDTree(Q).query(np.stack([wx.ravel(),wy.ravel()],1),2,workers=8)[0]; e=(d[:,1]-d[:,0]).reshape(H,W)
depth=np.clip(.55+.35*noise((14,30)),.1,1.2); crease=np.exp(-e/1.5)*depth; por=G((rng.random((H,W))>.9985).astype(float),.9)*3.2
h=-G(crease,.7)*.55-por*.35+.10*noise(3)+.10*noise((10,24)); v=np.abs(y/H-.5)*2*20.   # mm from the middle
burn=np.clip((v-10.5)/6.,0,1)**1.5; burn=np.clip(burn+.10*noise((9,60))*burn*(1-burn)*4,0,1)
lin=lambda c:(np.array(c)/255.)**2.2; mid,dark=lin((92,54,34)),lin((36,20,14)); c=mid*(1-burn[...,None])+dark*burn[...,None]
c=c*(1+.05*noise((40,160))+.035*noise(9)-.22*G(crease,.6)-.25*por)[...,None]; c[...,1:]*=(1-.03*noise((40,160)))[...,None]; c=np.clip(c,0,1)**(1/2.2)
k=1.15; gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; gy=(np.roll(h,1,0)-np.roll(h,-1,0))*k; N=np.stack([-gx,gy,np.ones_like(h)],2); N/=np.linalg.norm(N,axis=2,keepdims=True)
f=lambda a,s:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(D+'Belt_'+s+'.png'); f(N*.5+.5,'NormalDX'); f(c,'Colour'); f(np.dstack([1-.35*G(crease,.8),.42+.10*G(crease,1)+.03*noise(12),(h-h.min())/np.ptp(h)]),'Surface'); print('Q belt leather')
