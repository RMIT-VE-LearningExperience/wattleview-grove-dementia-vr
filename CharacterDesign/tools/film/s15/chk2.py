import sys; sys.path.insert(0,'garments')
import numpy as np
from posedrape import *
N=np.load('/tmp/s15/g3.npz',allow_pickle=True); D=np.load('Saved/star15/drape/garden.npz',allow_pickle=True)
S=N['Enzo_Shoes.P'];F=N['Enzo_Shoes.F'];Fm=N['Enzo_Shoes.Fm'];print(N['Enzo_Shoes.m'])
for k,m in enumerate(N['Enzo_Shoes.m']):
    v=np.unique(F[Fm==k]); 
    if len(v): print(m,len(v),S[v][:,2].min(),S[v][:,2].max())
tr=N['Enzo_Trousers.P'];TF=N['Enzo_Trousers.F']
for n in('Body','Enzo_Shoes'):
    V=N[n+'.P']; i=np.nonzero((V[:,2]>.1)&(V[:,2]<.17))[0]; print(n,np.round(V[i].min(0),3),np.round(V[i].max(0),3))
    pt,nn,f,bc,sd=nearest(V[i],tr,TF,rad=.03); b=(f>=0)&(abs(sd)<.006); print(' near cloth',b.sum(),'sd',np.round(np.sort(sd[b])[[0,-1]],4) if b.any() else '')
st=N['Enzo_Shirt.P'];
j=np.argsort(-S[:,2])[:5]; print(S[j])
