"""paint.py CLEAN.png POS.npz OUT.png "strength=1,at=.055,turn=40,size=1" : the bruise of Maria (Astra's look: violet core, blue-purple blotch, soft pink edge) on the right forearm above the wrist"""
import sys,numpy as np
from PIL import Image
O=dict(strength=1.,at=.055,turn=40.,size=1.,seed=5,core=(-.86,-.93,-.52),edge=(-.26,-.56,-.24)); O.update(eval('dict(%s)'%(sys.argv[4] if len(sys.argv)>4 else '')))
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32); M=np.load(sys.argv[2])['M']; ok=~np.isnan(M[...,0]); al,ra,do=[np.nan_to_num(M[...,i]) for i in range(3)]
R=np.hypot(ra,do); an=np.arctan2(ra,do)-np.radians(O['turn']); an=(an+np.pi)%(2*np.pi)-np.pi; u=(al-O['at'])/O['size']; v=an*np.where(ok,R,1)/O['size']; rng=np.random.default_rng(int(O['seed']))   # metres on the skin
def noise(c):   # smooth noise in skin space
    g=rng.random((64,64)); x=(u/c+32)%63; y=(v/c+32)%63; i,j=np.floor(x).astype(int),np.floor(y).astype(int); a,b=x-i,y-j; a,b=a*a*(3-2*a),b*b*(3-2*b); i1,j1=(i+1)%64,(j+1)%64; return g[i,j]*(1-a)*(1-b)+g[i1,j]*a*(1-b)+g[i,j1]*(1-a)*b+g[i1,j1]*a*b
n1,n2,n3=noise(.011),noise(.005),noise(.002); wu,wv=u+(n1-.5)*.010,v+(noise(.012)-.5)*.010
G=lambda a,b,sa,sb:np.exp(-((wu-a)/sa)**2-((wv-b)/sb)**2)
core=np.maximum.reduce([G(0,0,.0105,.0085),.8*G(.010,.004,.0085,.006),.7*G(-.009,-.005,.008,.006),.5*G(.004,-.010,.006,.006)]); core=np.clip(core*(.85+.45*n2+.18*(n3-.5)),0,1)
halo=np.clip(np.exp(-(wu/.024)**2-(wv/.019)**2)*(.55+.75*n1),0,1); edge=np.clip(halo-core*.9,0,1); m=ok[...,None]
mul=1+O['strength']*(core[...,None]*np.array(O['core'])+edge[...,None]*np.array(O['edge'])); mul=np.clip(mul,.03,1.2); out=np.where(m,im*mul,im)
Image.fromarray(out.clip(0,255).astype(np.uint8)).save(sys.argv[3]); print('PAINTED pixels',int(((core>.3)&ok).sum()),'halo',int(((halo>.2)&ok).sum()))
