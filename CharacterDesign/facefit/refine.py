"""refine.py IN OUT key=cm ... : small, smooth, symmetric face corrections, from measure.py. Origin between the eyes: x side, y front, z up.
brow (down), browin (inner end down), lid (outer eye corner up), corner (mouth corners up and out), nosew (each nostril in), lipt (lips thinner), chin (longer), cheek (hollow), jaw (each side in), neck (smooth the neck rings, 0 to 1)"""
import numpy as np,json,os,sys
from scipy.spatial import cKDTree
C=os.path.expanduser('/path/to/CharacterDesign/Content/Python/claude/cache/verts_%s.json'); N=24049
i,o=sys.argv[1:3]; k={a.split('=')[0]:float(a.split('=')[1]) for a in sys.argv[3:]}; K=lambda n:k.get(n,0.)
v=np.array(json.load(open(C%i))).reshape(-1,3); e=v[28955:30495].mean(0); h=v[:N]-e; h0=h.copy(); x,y,z=h0.T; ax=np.abs(x); sx=np.sign(x)
g=lambda a,m,s:np.exp(-((a-m)/s)**2/2); st=lambda a,lo,hi:np.clip((a-lo)/(hi-lo),0,1); f=st(y,-1.5,1.0)
P=json.load(open(sys.argv[0].replace('refine.py','lm_ref.json'))) if os.path.exists(sys.argv[0].replace('refine.py','lm_ref.json')) else {}
bz=k.get('bz',2.6); mz=k.get('mz',-6.9); mx=k.get('mx',2.6)
br=g(z,bz,.7)*st(z,bz-1.2,bz-.5)*st(ax,.2,.9)*st(-ax,-6.2,-5.0)*f
h[:,2]-=K('brow')*br+K('browin')*br*g(ax,1.4,.9)
h[:,2]+=K('lid')*g(ax,4.5,.7)*g(z,.05,.5)*f
co=g(ax,mx,.75)*g(z,mz,.7)*f; h[:,2]+=K('corner')*co; h[:,0]+=sx*.3*K('corner')*co
ch=g(ax,3.6,1.0)*g(z,mz+2.2,1.1)*f; h[:,2]+=.35*K('corner')*ch; h[:,1]+=.3*K('corner')*ch
no=st(ax,.35,1.4)*st(-ax,-2.4,-1.7)*g(z,-3.9,.9)*st(y,.8,1.6); h[:,0]-=sx*K('nosew')*no
lp=g(x,0,mx*.75)*st(y,.5,1.8); h[:,2]-=K('lipt')*lp*(z-mz)*g(z,mz,.8)
h[:,2]-=K('chin')*st(-z,8.0,10.2)*st(y,-4,0)*st(z,-14,-11.5)
hc=g(ax,4.7,1.2)*g(z,-4.9,1.4)*f; h[:,0]-=sx*K('cheek')*hc; h[:,1]-=.5*K('cheek')*hc
h[:,0]-=sx*K('jaw')*st(ax,2.5,5.0)*g(z,-8.6,2.0)*st(y,-7,-3)
if K('neck'):
    s=h.copy(); t=cKDTree(h0); d,q=t.query(h0,k=160,workers=4); w=np.exp(-(d/1.1)**2/2); s=(w[...,None]*h[q]).sum(1)/w.sum(1)[:,None]
    base=z.min(); m=st(-z,11.5,13.5)*st(z,base+.4,base+1.6)*st(-ax,-8,-6)*st(z,-22,-20)*K('neck'); h+=m[:,None]*(s-h)
q=np.linalg.norm(h-h0,axis=1); print(o,'max move %.2f cm at'%q.max(),h0[q.argmax()].round(1),'z range',z.min().round(1),z.max().round(1))
v[:N]=h+e; json.dump([round(float(a),5) for a in v.ravel()],open(C%o,'w'))
