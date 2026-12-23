import sys; sys.path[:0]=['garments','motion']
import numpy as np, posedrape as pd; from tailor import nearest; from scipy.sparse import csr_matrix
D=np.load('Saved/star15/drape/david.npz',allow_pickle=True); S=np.load('Saved/star17/pd33.npz',allow_pickle=True)
u=None
for fr in (30,90,150,270):
    sk=pd.Skel('david','David_R2_skel',fr,quiet=True); M=sk.mats(1.); b=pd.Part(D,'David_Badge',sk); p=pd.Part(D,'David_Polo',sk); N='David_Polo'
    ix=np.vectorize(lambda q:sk.ix[str(q)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),8),ix.ravel())),shape=(len(w),len(sk.N)))
    P=p.pose(M,S[N+'.V']*pd.MY); Q=b.pose(M,S['David_Badge.V']*pd.MY); u,c=np.unique(p.isl,return_counts=True); mk=p.isl==u[c.argmax()]; FB=p.F[mk[p.F].all(1)]
    pt,n,f,bc,sd=nearest(Q,P,FB,rad=.05); print(fr)
    for i in(0,160):
        for z0 in np.arange(1.28,1.6,.04):
            q=(b.isl==i)&(b.V[:,2]>=z0)&(b.V[:,2]<z0+.04)
            if q.any(): print('  %d z%.2f'%(i,z0),q.sum(),'sd',(np.percentile(sd[q],[0,50,100])*1000).round(1),end='')
        print()
