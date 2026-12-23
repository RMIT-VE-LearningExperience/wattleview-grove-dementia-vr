"""throatfix.py david|garden IN.npz OUT.npz TRUEDIR SKEL : shirt opening and collar stay above the TRUE neck skin (dumpskin.py) in all poses. All layers near the neck (cloth, rib, buttons, stitches) move together, so their order stays. env GAP .0025, SIG .012, ZL lower limit, HALF half width"""
import sys,os,glob; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path[:0]=[R+'garments',R+'motion']
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix; from scipy.spatial import cKDTree; from tailor import nearest; from truth import T
E_=lambda k,d:float(os.environ.get(k,d)); who=A[0]; N={'david':'David_Polo','garden':'Enzo_Shirt'}[who]; D=np.load(R+'Saved/star15/drape/%s.npz'%who,allow_pickle=True); S=dict(np.load(A[1],allow_pickle=True)); SK=A[4]; dr=A[3]
fr=sorted(int(x[-7:-4]) for x in glob.glob(dr+'/Body_*.f32')); f0=int(E_('F0',30)); sk=pd.Skel(who,SK,f0); M0=sk.mats(1.); p=pd.Part(D,N,sk)
if N+'.w8' in S: ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N)))
G=p.V.copy(); V=S[N+'.V']*pd.MY; P=p.pose(M0,V); Ms=[pd.Skel(who,SK,f,quiet=True).mats(1.) for f in fr]
def true(f): (a,FA),(c,FC)=T(dr,'Body',f),T(dr,'FaceHead',f); k=c[FC].mean(1)[:,2]<c[:,2].min()+.17; return np.concatenate([a,c]),np.concatenate([FA,FC[k]+len(a)])[:,::-1]
X=[true(f) for f in fr]; b=pd.Part(D,'Body',sk); BB=b.pose(Ms[0]); d,_=cKDTree(X[0][0]).query(BB[::40]); print('Q offline body to true skin mm',(np.percentile(d,[50,95])*1000).round(1))
zl,hw=E_('ZL',1.38),E_('HALF',.105); ids=np.nonzero((G[:,2]>zl)&(np.abs(G[:,0])<hw))[0]; T0=cKDTree(P[ids]); nb=T0.query(P[ids],k=min(160,len(ids))); g=np.exp(-.5*(nb[0]/E_('SIG',.012))**2); gap=E_('GAP',.0025); edge=np.clip((G[ids,2]-zl)/.05,0,1)*np.clip((hw-np.abs(G[ids,0]))/.02,0,1)*np.clip((G[ids,1]-E_('YF',-9))/.03,0,1)
print('Q',N,'points',len(ids),'poses',len(fr))
for it in range(int(E_('IT',6))):
    need=np.zeros((len(ids),3)); w=[]; c=[]
    for M,(x,FX) in zip(Ms,X):
        B=p.blend(M)[ids]; q=np.einsum('nij,nj->ni',B[:,:,:3],V[ids])+B[:,:,3]; pt,n,f,bc,sd=nearest(q,x,FX,rad=.05); a=np.where((f>=0)&(sd>-.03),np.maximum(gap-sd,0),0)*edge; w.append(a.max()); c.append(int((a>.001).sum())); v=np.linalg.solve(B[:,:,:3],(n*a[:,None])[...,None])[...,0]; up=np.linalg.norm(v,axis=1)>np.linalg.norm(need,axis=1); need[up]=v[up]
    print('Q pass',it,'worst mm',(np.array(w)*1000).round(1),'points',c); a=np.linalg.norm(need,axis=1); am=(a[nb[1]]*(g>.6)).max(1); am=(am[nb[1]]*g).sum(1)/g.sum(1); u=(need[nb[1]]*g[...,None]).sum(1); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; V[ids]+=u*(am*edge)[:,None]
S[N+'.V']=V*pd.MY; S[N+'.P']=p.pose(M0,V)*pd.MY; np.savez(A[2],**S); print('Q moved max mm',(np.linalg.norm(p.pose(M0,V)-P,axis=1).max()*1000).round(1))
