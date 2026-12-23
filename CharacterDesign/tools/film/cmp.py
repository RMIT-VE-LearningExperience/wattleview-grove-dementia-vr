import sys,os; sys.argv=sys.argv[:1]; R=os.getcwd()+'/'; sys.path[:0]=[R+'garments',R+'motion']
import numpy as np, posedrape as pd; from truth import T; from scipy.spatial import cKDTree; from tailor import nearest; from scipy.sparse import csr_matrix
D=np.load(R+'Saved/star15/drape/maria.npz',allow_pickle=True); S=np.load(R+'Saved/star17/pm13.npz',allow_pickle=True); N='Maria_Cardigan'
sk=pd.Skel('maria','Maria82_R2_skel',30,quiet=True); p=pd.Part(D,N,sk); ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N))); p.V=S[N+'.V']*pd.MY
b=pd.Part(D,'Body',sk); h=pd.Part(D,'FaceHead',sk); pd.neck(h,b,sk)
for f in (30,150,210,300):
    M=pd.Skel('maria','Maria82_R2_skel',f,quiet=True).mats(1.); d='/tmp/s17/true'
    for n,q in (('Body',b),('FaceHead',h)):
        V,F=T(d,n,f); X=q.pose(M)
        if f==30: print(n,len(V),len(X),'bbox',V.min(0).round(3),V.max(0).round(3),'|',X.min(0).round(3),X.max(0).round(3))
        ids=X[:,2]>1.15; e,j=cKDTree(V).query(X); print(f,n,'match mm median %.1f p95 %.1f max %.1f'%tuple(1000*np.array([np.median(e[ids]),np.percentile(e[ids],95),e[ids].max()])))
    C=p.pose(M); B,BF=T(d,'Body',f); H,HF=T(d,'FaceHead',f); top=C[:,2]>1.15
    for nm,(A,AF) in dict(body=(B,BF),face=(H,HF)).items():
        pt,nn,ff,bc,sd=nearest(C[top],A,AF,rad=.05); ok=ff>=0; bad=ok&(sd<0); print('   true cardigan below',nm,bad.sum(),'worst mm',(1000*sd[ok].min()).round(1) if ok.any() else '', C[top][bad].mean(0).round(3) if bad.any() else '')
