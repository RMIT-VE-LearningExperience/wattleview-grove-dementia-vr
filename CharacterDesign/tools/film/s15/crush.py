import numpy as np,sys
npz=sys.argv[1]; sys.path.insert(0,'/path/to/CharacterDesign/garments'); sys.argv=['x']
from posedrape import *
def border(F):
    e=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); return np.unique(u[c==1])
D=np.load(ROOT+'Saved/star15/drape/david.npz',allow_pickle=True); N=np.load(npz,allow_pickle=True)
sk=Skel('david',KEYS['david'],165,quiet=True); po=Part(D,'David_Polo',sk); tr=Part(D,'David_Trousers',sk); P=N['David_Polo.P']*MY
m=big(po); ids=np.nonzero(m)[0]; inv=-np.ones(len(po.V),int); inv[ids]=np.arange(len(ids)); F=inv[po.F[m[po.F].all(1)]]
E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); A=lap(len(ids),E); X=P[ids]; b=np.isin(np.arange(len(ids)),border(F)); L=np.linalg.norm(A@X-X,axis=1); L0=np.linalg.norm(A@po.V[ids]-po.V[ids],axis=1); L[b]=0
k=np.argsort(-L)[:30]; print('posed x y z | rest x y z | lap mm | rest lap'); print(np.c_[X[k],po.V[ids][k],L[k]*1000,L0[k]*1000].round(3)); print('points > 3 mm:',(L>.003).sum())
T=N['David_Trousers.P']*MY; mt=big(tr); Ft=tr.F[mt[tr.F].all(1)]; bp=np.unique(tr.F[np.isin(tr.Fm,[i for i,q in enumerate(tr.mat) if 'belt' in q])]); a=nearest(T[bp],T,Ft,rad=.03); print('belt points',len(bp),'height over the trousers mm pct 0,1,5,50',(np.percentile(a[4][a[2]>=0],[0,1,5,50])*1000).round(2)); r=nearest(tr.V[bp],tr.V,Ft,rad=.03); print('rest',(np.percentile(r[4][r[2]>=0],[0,1,5,50])*1000).round(2)); print('belt z rest',tr.V[bp][:,2].min().round(3),tr.V[bp][:,2].max().round(3),'islands belt',len(np.unique(tr.isl[bp])), 'biggest includes belt',mt[bp].sum())
