"""strapgap.py IN.npz OUT.npz : gardener: the apron straps (with buckles and stitches) stay GAP above the shirt in all poses of the take; smooth over SIG, so the layers keep their order."""
import sys,os,json; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path[:0]=[R+'garments',R+'motion']
import numpy as np, posedrape as pd; from scipy.spatial import cKDTree; from scipy.sparse import csr_matrix; from tailor import nearest
E_=lambda k,d:float(os.environ.get(k,d)); SK='Gardener_skel'; D=np.load(R+'Saved/star15/drape/garden.npz',allow_pickle=True); S=dict(np.load(A[0],allow_pickle=True)); fr=[60,100,130,160,200,240,280]; Ms=[pd.Skel('garden',SK,f,quiet=True).mats(1.) for f in fr]; sk=pd.Skel('garden',SK,fr[0],quiet=True)
def part(N):
    p=pd.Part(D,N,sk)
    if N+'.w8' in S: ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N)))
    return p,S[N+'.V']*pd.MY
a,V=part('Enzo_Apron'); s,VS=part('Enzo_Shirt'); u,c=np.unique(s.isl,return_counts=True); body=np.isin(s.isl,u[c>max(c)*.25]); FS=s.F[body[s.F].all(1)]; V0=V.copy(); G=a.V; ids=np.nonzero((G[:,2]>E_('ZL',1.20))&(np.abs(G[:,0])<.22))[0]; print('Q strap points',len(ids),'of',len(G),'shirt islands',len(u))
Q=[s.pose(M,VS) for M in Ms]; T=cKDTree(V[ids]); nb=T.query(V[ids],k=min(100,len(ids))); g=np.exp(-.5*(nb[0]/E_('SIG',.012))**2); gap=E_('GAP',.0025); fade=np.clip((G[ids,2]-E_('ZL',1.20))/.04,0,1)
for it in range(3):
    need=np.zeros((len(ids),3)); mx=np.zeros(len(ids)); C=[]
    for M,q in zip(Ms,Q):
        B=a.blend(M)[ids]; x=np.einsum('nij,nj->ni',B[:,:,:3],V[ids])+B[:,:,3]; pt,n,f,bc,sd=nearest(x,q,FS,rad=.03); e=np.where((f>=0)&(sd>-.012),np.maximum(gap-sd,0),0)*fade; C.append(int((e>gap).sum())); v=np.linalg.solve(B[:,:,:3],(n*e[:,None])[...,None])[...,0]; k=e>mx; mx[k]=e[k]; need[k]=v[k]
    print('Q pass',it,'below the shirt',C,'worst mm',(mx.max()*1000).round(1)); am=(mx[nb[1]]*(g>.6)).max(1); am=(am[nb[1]]*g).sum(1)/g.sum(1); d=(need[nb[1]]*g[...,None]).sum(1); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; V[ids]+=d*am[:,None]
print('Q moved max mm',(np.linalg.norm(V-V0,axis=1).max()*1000).round(1)); S['Enzo_Apron.V']=V*pd.MY; S['Enzo_Apron.P']=a.pose(Ms[0],V)*pd.MY; np.savez(A[1],**S)
