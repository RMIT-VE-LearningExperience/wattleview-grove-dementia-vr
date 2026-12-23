import numpy as np,sys; sys.path[:0]=['garments','garments/men2_c','motion']
from posedrape import *
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); O=np.load('/tmp/s15/pd1.npz',allow_pickle=True)
V=O['Body.P']*MY; F=O['Body.F']; m=D['David_Trousers.isl']; u,c=np.unique(m,return_counts=True); print(sorted(c)[-8:])
P=O['David_Trousers.P']*MY; R=D['David_Trousers.V']*MY; q=m==u[c.argmax()]
for nm,X,BV in (('rest',R,D['Body.V']*MY),('posed',P,V)):
    pt,n,f,bc,sd=nearest(X[q],BV,F,rad=.15); z=X[q][:,2]
    for a in np.arange(.04,.30,.04): k=(z>a)&(z<a+.04)&(f>=0); print(nm,'z %.2f'%a,k.sum(),'inside',(sd[k]<0).sum(),'min %.1f mm'%(sd[k].min()*1000 if k.any() else 0))
