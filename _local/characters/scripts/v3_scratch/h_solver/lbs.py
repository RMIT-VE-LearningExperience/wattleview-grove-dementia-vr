import numpy as np, sys
sys.path.insert(0,'.')
from fk import qrot,qinv,qmul,fk
from meas import RC
Z=np.load('../b/body_skin.npz'); V=Z['V']; W=Z['W']; BN=list(Z['names'])
def qmat(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def skin(cs):
    out=np.zeros_like(V)
    for i,b in enumerate(BN):
        w=W[:,i]; m=w>0
        if not m.any(): continue
        p0,q0,s0=RC[b]; p1,q1,s1=cs[b]
        x=(V[m]-p0)@qmat(q0)        # R0^T (x-p0)
        x=x*(s1/s0)
        out[m]+=w[m,None]*(x@qmat(q1).T+p1)
    return out
dom=np.array(BN)[W.argmax(1)]
def grp(pref): return np.array([any(d.startswith(p) for p in pref) for d in dom])
