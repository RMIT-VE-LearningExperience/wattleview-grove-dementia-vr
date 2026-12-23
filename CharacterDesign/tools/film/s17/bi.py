import sys; sys.path[:0]=['garments','motion']
import numpy as np, posedrape as pd; from tailor import nearest
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); sk=pd.Skel('david','David_R2_skel',30); b=pd.Part(D,'David_Badge',sk); p=pd.Part(D,'David_Polo',sk)
print(b.mat,p.mat); u=np.unique(b.isl)
for i in u:
    m=b.isl==i; f=m[b.F].all(1); print(i,m.sum(),[b.mat[k] for k in np.unique(b.Fm[f])],b.V[m].min(0).round(3),b.V[m].max(0).round(3))
S=np.load('Saved/star17/pd33.npz',allow_pickle=True); g=np.array(b.g if hasattr(b,'g') else D['David_Badge.g']); print(g)
mk=p.isl==np.unique(p.isl,return_counts=True)[0][np.unique(p.isl,return_counts=True)[1].argmax()]; FB=p.F[mk[p.F].all(1)]
rib=np.unique(p.F[p.Fm==p.mat.index('M_polo_rib')]); 
P=S['David_Polo.P']*pd.MY; Q=S['David_Badge.P']*pd.MY
print('polo P range',P.min(0),P.max(0),'V vs P badge moved',np.abs(S['David_Badge.V']*pd.MY-b.V).max())
s=np.nonzero(np.isin(b.isl,[i for i in u if (b.isl==i).sum()>200]))[0]; pt,n,f,bc,sd=nearest(Q,P,FB,rad=.05)
for z0 in np.arange(1.0,1.6,.04):
    for sgn in(-1,1):
        q=(b.V[:,2]>=z0)&(b.V[:,2]<z0+.04)&(b.V[:,0]*sgn>0)&(f>=0)
        if q.any(): print('z%.2f'%z0,sgn,q.sum(),'x',b.V[q,0].min().round(3),b.V[q,0].max().round(3),'y',b.V[q,1].mean().round(3),'sd mm',(np.percentile(sd[q],[0,25,50,75,100])*1000).round(1))
