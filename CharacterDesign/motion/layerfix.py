"""layerfix.py IN.npz OUT.npz : David's polo, last step after stripfix.py, for ALL poses of the clip: the embroidery gets the interpolated weights of the cloth below and stays above it; the collar leaves stay above the shirt; the sleeves stay above the arm. Each correction is the largest one of all poses, made smooth."""
import sys,os; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,R+'garments')
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix; from scipy.spatial import cKDTree; from tailor import nearest
N='David_Polo'; D=np.load(R+'Saved/star15/drape/david.npz',allow_pickle=True); S=dict(np.load(A[0],allow_pickle=True)); SK='David_R2_skel'; sk=pd.Skel('david',SK,30); M0=sk.mats(1.); p=pd.Part(D,N,sk); G=p.V.copy(); F=p.F; isl=p.isl
ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N))); p.V=S[N+'.V']*pd.MY; V=p.V; P=p.pose(M0); W=p.W.toarray()
u,c=np.unique(isl,return_counts=True); main=u[c.argmax()]; body=isl==main; FB=F[body[F].all(1)]; fr=[0,15,30,45,60,75,90,105,120,150,180,210,240,270,300,330]; Ms=[pd.Skel('david',SK,f,quiet=True).mats(1.) for f in fr]; b=pd.Part(D,'Body',sk); SKN=[b.pose(M) for M in Ms]
mk=np.unique(F[p.Fm==p.mat.index('M_polo_mark')]); X,Y=G[mk],P[mk]; w1=np.ones(len(mk))
for _ in range(1):   # the word as one stiff piece: the rest letters, best fit
    x0=(X*w1[:,None]).sum(0)/w1.sum(); y0=(Y*w1[:,None]).sum(0)/w1.sum(); U,_s,Vt=np.linalg.svd(((X-x0)*w1[:,None]).T@(Y-y0)); dd=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); Z=(X-x0)@(U@dd@Vt)+y0; w1=1/(1+(np.linalg.norm(Z-Y,axis=1)/.002)**2)
print('Q word fit mm',(np.percentile(np.linalg.norm(Z-Y,axis=1),[50,95])*1000).round(1)); nm=nearest(Z,P,FB,rad=.03)[1].mean(0); nm/=np.linalg.norm(nm); Z0=Z.copy()
for _ in range(6): pt,n,f,bc,sd=nearest(Z,P,FB,rad=.03); Z=Z+nm*((.0014-sd)/np.maximum(n@nm,.4))[:,None]
P0=P.copy(); P0[mk]=Z; P1=P; pt,n,f,bc,sd=nearest(Z,P,FB,rad=.03); print('Q marks',len(mk),'found',(f>=0).sum(),'height mm',(np.percentile(sd,[0,50,100])*1000).round(1)); W[mk]=(W[FB[f]]*bc[...,None]).sum(1); P2=P.copy(); P2[mk]=Z; p.W=csr_matrix(W); V=p.unpose(M0,P2)
rib=np.unique(F[p.Fm==p.mat.index('M_polo_rib')]); print('Q rib islands',[(int(i),int((isl==i).sum()),G[isl==i].mean(0).round(2).tolist()) for i in np.unique(isl[rib])])
leaf=np.concatenate([np.nonzero(isl==i)[0] for i in np.unique(isl[rib]) if abs(G[isl==i][:,0]).max()<.17 and G[isl==i][:,2].mean()>1.4]); st=np.nonzero((G[:,2]>1.45)&(np.abs(G[:,0])<.1)&~body)[0]
leaf=leaf[(G[leaf,1]>-.02)&(G[leaf,0]>.012)]; slv=np.nonzero((np.abs(G[:,0])>.17)&(body|np.isin(np.arange(len(G)),rib)))[0]; print('Q leaf',len(leaf),'sleeve',len(slv))
def fix(name,ids,surf,FS,gap,deep,sig,off,n_it=4):
    global V
    T=cKDTree(P[ids]); nb=T.query(P[ids],k=min(48,len(ids))); 
    for it in range(n_it):
        need=np.zeros((len(ids),3)); wst=[]
        for k,M in enumerate(Ms):
            B=p.blend(M); Q=np.einsum('nij,nj->ni',B[:,:,:3],V)+B[:,:,3]; X=surf(k,Q); pt,n,f,bc,sd=nearest(Q[ids],X,FS,rad=.03); a=np.where((f>=0)&(sd>-deep),np.maximum(gap-sd,0),0); wst.append(a.max()); d=np.linalg.solve(B[ids][:,:,:3],(n*a[:,None])[...,None])[...,0]; up=np.linalg.norm(d,axis=1)>np.linalg.norm(need,axis=1); need[up]=d[up]
        print('Q',name,it,'worst mm',(np.array(wst)*1000).round(1),'points',int((np.linalg.norm(need,axis=1)>1e-4).sum())); a=np.linalg.norm(need,axis=1); g=np.exp(-.5*(nb[0]/sig)**2); am=(a[nb[1]]*g).max(1); am=(am[nb[1]]*g).sum(1)/g.sum(1); u=(need[nb[1]]*g[...,None]).sum(1); u/=np.linalg.norm(u,axis=1)[:,None]+1e-9; V[ids]+=u*am[:,None]*off
ai=[i for i,n in enumerate(sk.N) if 'arm' in n.lower()]; wa=np.asarray(b.W[:,ai].sum(1)).ravel(); FA=b.F[(wa[b.F]>.55).all(1)]; wc=W[:,ai].sum(1); slv=slv[wc[slv]>.6]; print('Q sleeve on the arm',len(slv),'z',G[slv].min(0).round(2),G[slv].max(0).round(2))
fix('letters',mk,lambda k,Q:Q,FB,.0010,.01,.004,1.); fix('leaf',leaf,lambda k,Q:Q,FB,.0022,.010,.007,.9); fix('sleeve',slv,lambda k,Q:SKN[k],FA,.003,.015,.012,.9)
S[N+'.V']=V*pd.MY; S[N+'.P']=p.pose(M0,V)*pd.MY; r=np.argsort(-W,1)[:,:8]; v=np.take_along_axis(W,r,1); v/=v.sum(1,keepdims=True); S[N+'.w8']=v; S[N+'.b8']=np.array(sk.N)[r]; np.savez(A[1],**S); d=np.linalg.norm(p.pose(M0,V)-P,axis=1); print('Q moved max mm: letters %.1f leaf %.1f sleeve %.1f'%tuple(d[i].max()*1000 for i in(mk,leaf,slv)))
