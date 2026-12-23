"""strapfix.py IN.npz OUT.npz TRUEDIR : David, after throatfix.py. (1) dents of the polo at the shoulder are made smooth (posed surface, frame 30; stitches and word go with the cloth; the cloth stays 3 mm above the true skin). (2) the lanyard takes the weights of the cloth below, lies on it in all poses, and the collar leaf goes over it. env IT (70) smooth steps"""
import sys,os,glob; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path[:0]=[R+'garments',R+'motion']
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix,diags; from scipy.spatial import cKDTree; from tailor import nearest; from truth import T
N,K='David_Polo','David_Badge'; D=np.load(R+'Saved/star15/drape/david.npz',allow_pickle=True); S=dict(np.load(A[0],allow_pickle=True)); SK='David_R2_skel'
fr=sorted(int(x[-7:-4]) for x in glob.glob(A[2]+'/Body_*.f32')); sk=pd.Skel('david',SK,30); M0=sk.mats(1.); Ms=[pd.Skel('david',SK,f,quiet=True).mats(1.) for f in fr]; p=pd.Part(D,N,sk); q=pd.Part(D,K,sk); G=p.V.copy()
def W8(): w=S[N+'.w8']; ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); return csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N)))
p.W=W8(); V=S[N+'.V']*pd.MY; P=p.pose(M0,V); u,c=np.unique(p.isl,return_counts=True); body=p.isl==u[c.argmax()]; FB=p.F[body[p.F].all(1)]
ss=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
# 1 shoulder
ax=np.abs(G[:,0]); mask=ss(ax,.095,.125)*ss(-ax,-.25,-.215)*ss(G[:,2],1.36,1.40)*body
e=np.unique(np.sort(np.concatenate([FB[:,[0,1]],FB[:,[1,2]],FB[:,[2,0]]]),1),axis=0); n=len(P); l=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1); L=csr_matrix((np.r_[1/l,1/l],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)); L=diags(1/np.maximum(np.asarray(L.sum(1)).ravel(),1e-9))@L; bd=np.zeros(n,bool); fe,ct=np.unique(np.sort(np.concatenate([FB[:,[0,1]],FB[:,[1,2]],FB[:,[2,0]]]),1),axis=0,return_counts=True); bd[fe[ct==1]]=True; mask[bd]=0
X=P.copy(); it=int(os.environ.get('IT',150)); nv=np.zeros_like(P); fn=np.cross(P[FB[:,1]]-P[FB[:,0]],P[FB[:,2]]-P[FB[:,0]]); [np.add.at(nv,FB[:,k],fn) for k in range(3)]; nv/=np.linalg.norm(nv,axis=1)[:,None]+1e-12; cen=P[body&(ax<.12)&(G[:,2]>1.2)].mean(0); nv*=np.sign(np.median(((P-cen)*nv).sum(1)[mask>.5])); h=np.zeros(n); lo=np.full(n,9.); jj=np.nonzero(mask>0)[0]
for M,f in zip(Ms,fr): a,FA=T(A[2],'Body',f); pt,nn,ff,bc,sd=nearest(p.pose(M,V)[jj],a,FA[:,::-1],rad=.05); lo[jj]=np.minimum(lo[jj],np.where(ff>=0,sd,9.))
print('Q room above the skin mm',np.percentile(lo[jj],[5,50,95]).round(4)*1000); lo=np.clip(lo-float(os.environ.get('GAP',.0015)),0,float(os.environ.get('INW',0)))
for i in range(it):   # like real cloth: it goes across a hollow, it never goes inward (h = way out, at most 9 mm)
    if it<1: break
    Y=P+nv*h[:,None]; h=np.clip(h+((L@Y-Y)*nv).sum(1)*mask*.6,-lo,.009)
for i in range(4): h=h+(L@h-h)*(mask>0)*.6
X=P+nv*h[:,None]
rp=float(os.environ.get('RP',.04)); rw=float(os.environ.get('RW',.03)); dg=int(os.environ.get('DEG',2))   # the dimple inside the arm seam: one smooth curved patch, fitted to the cloth around it
for sx in(-1,1):
    if rp<=0: break
    c0=np.argmin(np.where(body,np.linalg.norm(G-np.array([sx*.193,.042,1.54]),axis=1),9)); r=np.linalg.norm(X-X[c0],axis=1); near=body&(r<rp+rw)&((nv@nv[c0])>.2); N0=nv[near&(r<rp)].mean(0); N0/=np.linalg.norm(N0); t1=np.cross(N0,[0,0,1.]); t1/=np.linalg.norm(t1); t2=np.cross(N0,t1); q3=X-X[c0]; x,y,z=q3@t1/rp,q3@t2/rp,q3@N0; B=np.stack([x**i*y**j_ for i in range(dg+1) for j_ in range(dg+1-i)],1); ring=near&(r>rp*.8); co=np.linalg.lstsq(B[ring],z[ring],rcond=None)[0]; fit=B@co; w=near*(1-ss(r,rp*.75,rp+rw*.6)); dz=(fit-z)*w; print('Q patch',sx,'ring',ring.sum(),'ring error mm',(np.percentile(np.abs(fit-z)[ring],[50,95])*1000).round(1),'in/out mm',(dz.min()*1000).round(1),(dz.max()*1000).round(1)); X=X+N0*dz[:,None]
d=X-P; j=np.nonzero(body)[0]; o=np.nonzero(~body&(ax>.09)&(G[:,2]>1.34))[0]; k=cKDTree(G[j]).query(G[o],k=6); g=1/(k[0]+1e-4)**2; X[o]+=(d[j][k[1]]*(g/g.sum(1,keepdims=True))[...,None]).sum(1); m=np.linalg.norm(X-P,axis=1)*1000; print('Q shoulder moved mm 50/95/max',np.percentile(m[mask>.5],[50,95,100]).round(1)); V=p.unpose(M0,X); P=X
# 2 lanyard
U=S[K+'.V']*pd.MY; Q=q.pose(M0,U); z=np.nonzero(np.isin(q.isl,[0,160])&(q.V[:,2]>1.42))[0]; pt,nn,f,bc,sd=nearest(Q[z],P,FB,rad=.05); W=q.W.toarray(); t=ss(q.V[z,2],1.42,1.48)[:,None]; PW=p.W.toarray(); W[z]=W[z]*(1-t)+t*(PW[FB[f]]*bc[...,None]).sum(1); q.W=csr_matrix(W); U=q.unpose(M0,Q); nb=cKDTree(Q[z]).query(Q[z],k=min(60,len(z))); g=np.exp(-.5*(nb[0]/.009)**2)*(np.sign(q.V[z,0])[nb[1]]==np.sign(q.V[z,0])[:,None])
for i in range(4):
    need=np.zeros((len(z),3)); w=[]
    for M in Ms:
        B=q.blend(M)[z]; x=np.einsum('nij,nj->ni',B[:,:,:3],U[z])+B[:,:,3]; pt,nn,f,bc,sd=nearest(x,p.pose(M,V),FB,rad=.05); h=np.where(f>=0,np.maximum(.0014-sd,0),0); w.append(h.max()); v=np.linalg.solve(B[:,:,:3],(nn*h[:,None])[...,None])[...,0]; up=np.linalg.norm(v,axis=1)>np.linalg.norm(need,axis=1); need[up]=v[up]
    print('Q lanyard',i,'worst mm',(max(w)*1000).round(2)); h=np.linalg.norm(need,axis=1); am=(h[nb[1]]*(g>.6)).max(1); am=(am[nb[1]]*g).sum(1)/g.sum(1); uu=(need[nb[1]]*g[...,None]).sum(1); uu/=np.linalg.norm(uu,axis=1)[:,None]+1e-9; U[z]+=uu*am[:,None]
rib=np.unique(p.F[p.Fm==p.mat.index('M_polo_rib')]); leaf=np.concatenate([np.nonzero(p.isl==i)[0] for i in np.unique(p.isl[rib]) if abs(G[p.isl==i][:,0]).max()<.17 and G[p.isl==i][:,2].mean()>1.4]); leaf=leaf[G[leaf,1]>-.04]
st=np.nonzero(~body&(G[:,2]>1.42)&(ax<.12)&(G[:,1]>-.04)&~np.isin(np.arange(n),leaf))[0]; print('Q leaf',len(leaf),'other small parts there',len(st),sorted(set(p.mat[i] for i in p.Fm[np.isin(p.F,st).any(1)])))
FQ=q.F[np.isin(q.F,z).all(1)]; nb=cKDTree(P[leaf]).query(P[leaf],k=60); g=np.exp(-.5*(nb[0]/.010)**2); V0=V.copy()
for i in range(5):
    need=np.zeros((len(leaf),3)); w=[]
    for M in Ms:
        B=p.blend(M); x=np.einsum('nij,nj->ni',B[:,:,:3],V)+B[:,:,3]; y=q.pose(M,U); pt,nn,f,bc,sd=nearest(x[leaf],x,FB,rad=.05); r=nearest(y[z],x,FB,rad=.05)[4]; dd,ii=cKDTree(y[z]).query(x[leaf],k=8); top=np.where(dd<.009,r[ii],0).max(1); h=np.where((f>=0)&(sd>-.01)&(top>0),np.maximum(top+.0012-sd,0),0); w.append(h.max()); v=np.linalg.solve(B[leaf][:,:,:3],(nn*h[:,None])[...,None])[...,0]; up=np.linalg.norm(v,axis=1)>np.linalg.norm(need,axis=1); need[up]=v[up]
    print('Q leaf over lanyard',i,'worst mm',(max(w)*1000).round(2),'points',int((np.linalg.norm(need,axis=1)>1e-4).sum())); h=np.linalg.norm(need,axis=1); am=(h[nb[1]]*(g>.6)).max(1); am=(am[nb[1]]*g).sum(1)/g.sum(1); uu=(need[nb[1]]*g[...,None]).sum(1); uu/=np.linalg.norm(uu,axis=1)[:,None]+1e-9; V[leaf]+=uu*am[:,None]
print('Q leaf moved max mm',(np.linalg.norm(V-V0,axis=1).max()*1000).round(1))
# 3 the word goes 15 mm outward, away from the lanyard, with the weights of the cloth there; 4 the collar leaf edge without small teeth
X=p.pose(M0,V); mk=np.unique(p.F[p.Fm==p.mat.index('M_polo_mark')]); c=X[mk].mean(0); ax1=np.linalg.svd(X[mk]-c)[2][0]; ax1*=np.sign(ax1@(X[mk][G[mk,0].argmax()]-c)); pt,nn,f,bc,sd=nearest(X[mk],X,FB,rad=.03); nm=nn.mean(0); nm/=np.linalg.norm(nm); Z=X[mk]+ax1*float(os.environ.get('WORD',.015)); 
for i in range(8): pt,nn,f,bc,sd=nearest(Z,X,FB,rad=.04); Z=Z+nm*((.0014-sd)/np.maximum(nn@nm,.4))[:,None]
PW[mk]=(PW[FB[f]]*bc[...,None]).sum(1); print('Q word height mm',(np.percentile(sd,[0,50,100])*1000).round(1))
E1=np.unique(np.sort(np.concatenate([p.F[:,[0,1]],p.F[:,[1,2]],p.F[:,[2,0]]]),1),axis=0); E1=E1[np.isin(E1,leaf).all(1)]; L1=csr_matrix((np.ones(2*len(E1)),(np.r_[E1[:,0],E1[:,1]],np.r_[E1[:,1],E1[:,0]])),shape=(n,n)); L1=diags(1/np.maximum(np.asarray(L1.sum(1)).ravel(),1e-9))@L1; lw=np.zeros(n); lw[leaf]=ss(G[leaf,1],-.03,.0); Y=X.copy()
for i in range(int(os.environ.get('LEAF',10))):
    for lam in(.5,-.52): Y=Y+(L1@Y-Y)*(lw*lam)[:,None]
print('Q leaf edge moved mm',(np.percentile(np.linalg.norm(Y-X,axis=1)[leaf],[50,95,100])*1000).round(2)); X=Y; X[mk]=Z; p.W=csr_matrix(PW); V=p.unpose(M0,X)
for i in range(3):
    need=np.zeros(len(mk)); 
    for M in Ms: x=p.pose(M,V); sd=nearest(x[mk],x,FB,rad=.03)[4]; need=np.maximum(need,.0011-sd)
    B=p.blend(M0)[mk]; V[mk]+=np.linalg.solve(B[:,:,:3],(nm*np.full(len(mk),max(need.max(),0))[:,None])[...,None])[...,0]; print('Q word under the cloth mm',(need.max()*1000).round(2))
    if need.max()<1e-4: break
r=np.argsort(-PW,1)[:,:8]; v=np.take_along_axis(PW,r,1); v/=v.sum(1,keepdims=True); S[N+'.w8']=v; S[N+'.b8']=np.array(sk.N)[r]
S[N+'.V']=V*pd.MY; S[N+'.P']=p.pose(M0,V)*pd.MY; S[K+'.V']=U*pd.MY; S[K+'.P']=q.pose(M0,U)*pd.MY; r=np.argsort(-W,1)[:,:8]; v=np.take_along_axis(W,r,1); v/=v.sum(1,keepdims=True); S[K+'.w8']=v; S[K+'.b8']=np.array(sk.N)[r]; np.savez(A[1],**S)
