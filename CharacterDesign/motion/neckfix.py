"""neckfix.py IN.npz OUT.npz [FRAME] : Maria's cardigan after posedrape.py: the rib band at the neck gets smooth, even lines (13 lines x 263 rings) and stays above the skin in all poses of the clip; the cardigan next to it follows. The band takes the weights of spine and shoulders, not of the neck.
env SG = smooth length along the band in rings (5 = 25 mm), GAP = free height over the skin (.003), K0,K1 = first and last ring of the neck part"""
import sys,os; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,R+'garments')
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix,coo_matrix,diags; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mf
from tailor import nearest
E_=lambda k,d:float(os.environ.get(k,d)); N='Maria_Cardigan'; D=np.load(R+'Saved/star15/drape/maria.npz',allow_pickle=True); S=dict(np.load(A[0],allow_pickle=True)); f0=int(A[2]) if len(A)>2 else 30; SK='Maria82_R2_skel'
sk=pd.Skel('maria',SK,f0); M0=sk.mats(1.); p=pd.Part(D,N,sk)
if N+'.w8' in S: ix=np.vectorize(lambda b:sk.ix[str(b)])(S[N+'.b8']); w=S[N+'.w8']; p.W=csr_matrix((w.ravel(),(np.repeat(np.arange(len(w)),w.shape[1]),ix.ravel())),shape=(len(w),len(sk.N)))
p.V=S[N+'.V']*pd.MY; P=p.pose(M0); W=p.W.toarray(); nb=8494; r0=nb; nr,m=263,13; tube=np.arange(r0,r0+nr*m).reshape(nr,m); cap=np.arange(r0+nr*m,11915); body=np.arange(nb)
k=np.arange(nr); k0,k1=E_('K0',62),E_('K1',200); win=np.clip(np.minimum(k-k0,k1-k)/14.,0,1); win=win*win*(3-2*win)
# 1 smooth lines, even section
T=P[tube]; c=T.mean(1); o=T-c[:,None]; s=E_('SG',5.); c2=gf(c,s,axis=0,mode='nearest'); o2=gf(o,s*1.8,axis=0,mode='nearest'); size=np.linalg.norm(o,axis=2).max(1); size2=np.linalg.norm(o2,axis=2).max(1); o2*=(gf(size,16,mode='nearest')/size2)[:,None,None]
T2=T+(c2[:,None]+o2-T)*win[:,None,None]; P2=P.copy(); P2[tube]=T2; print('Q band moved max mm',(np.linalg.norm(T2-T,axis=2).max()*1000).round(1))
# 2 weights
nk=[i for i,n in enumerate(sk.N) if n.startswith('neck') or n=='head' or 'neck' in n.lower() or 'head' in n.lower()]; s5=sk.ix['spine_05']; Wn=W.copy(); 
q=Wn[:,nk].sum(1); print('Q neck weights: band max %.2f, cardigan max %.2f'%(q[tube].max(),q[body].max())); Wn[:,nk]=0; Wn[:,s5]+=q
wr=gf(Wn[tube].mean(1),7,axis=0,mode='nearest'); Wn[tube]=Wn[tube]*(1-win[:,None,None])+wr[:,None]*win[:,None,None]
t=cKDTree(P[tube].reshape(-1,3)); dd,j=t.query(P[body],k=12); g=np.exp(-.5*(dd/.012)**2)+1e-12; mv=((P2-P)[tube].reshape(-1,3)[j]*g[...,None]).sum(1)/g.sum(1)[:,None]; fall=np.exp(-.5*(np.maximum(dd[:,0]-.006,0)/.016)**2)[:,None]; P2[body]+=mv*fall
rk=j[:,0]//m; near=np.exp(-.5*(dd[:,:1]/.03)**2)*win[rk][:,None]; Wn[body]=Wn[body]*(1-near)+wr[rk]*near
p.W=csr_matrix(Wn); V=p.unpose(M0,P2)
# smooth operator on the cardigan
F=p.F; e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); e=e[(e<nb).all(1)]; Ad=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nb,nb)).tocsr(); Ad.data[:]=1; L=diags(1/np.asarray(Ad.sum(1)).ravel().clip(1))@Ad
cen=P[tube[int((k0+k1)/2)]].mean(0); reg=(np.linalg.norm(P[body]-cen,axis=1)<E_('RAD',.24))&(P[body,2]>E_('ZL',1.17)); ri=body[reg]
fr=[0,30,60,90,120,150,165,180,195,210,240,270,300]; sks=[pd.Skel('maria',SK,f,quiet=True) for f in fr]; Ms=[x.mats(1.) for x in sks]; b=pd.Part(D,'Body',sk); h=pd.Part(D,'FaceHead',sk); pd.neck(h,b,sk); HF=h.F[h.Fm==0]; gap=E_('GAP',.003)
def skins(M): X=b.pose(M),h.pose(M); return np.concatenate(X),np.concatenate([b.F,HF+len(X[0])])
SKN=[skins(M) for M in Ms]
if os.environ.get('TRUE'):   # true skin from Unreal (dumpskin.py): the offline neck is up to 12 mm wrong
    import glob; sys.path.insert(0,R+'motion'); from truth import T; d=os.environ['TRUE']; fr=sorted(int(x[-7:-4]) for x in glob.glob(d+'/Body_*.f32')); Ms=[pd.Skel('maria',SK,f,quiet=True).mats(1.) for f in fr]
    def true(f): (a,A),(c,C)=T(d,'Body',f),T(d,'FaceHead',f); k=(C[:,None] if False else c[C].mean(1)[:,2]<c[:,2].min()+.17); return np.concatenate([a,c]),np.concatenate([A,C[k]+len(a)])[:,::-1]
    SKN=[true(f) for f in fr]
ee=np.sort(e,1); ue,ce=np.unique(ee,axis=0,return_counts=True); bd=ue[ce==1]; isb=np.zeros(nb,bool); isb[bd]=True; Bd=coo_matrix((np.ones(2*len(bd)),(np.r_[bd[:,0],bd[:,1]],np.r_[bd[:,1],bd[:,0]])),shape=(nb,nb)).tocsr(); LB=diags(1/np.asarray(Bd.sum(1)).ravel().clip(1))@Bd; LS=(diags((~isb)*1.)@L+diags(isb*1.)@LB).tocsr()
d0=np.linalg.norm(P2[body]-P2[tube].reshape(-1,3)[cKDTree(P2[tube].reshape(-1,3)).query(P2[body])[1]],axis=1); wn=(np.exp(-.5*(np.maximum(d0-.008,0)/.018)**2)*win[rk]*.6)[:,None]
def even(V):
    for _ in range(int(E_('EV',14))): V[body]+=wn*(LS@V[body]-V[body])
even(V)
for it in range(int(E_('IT',5))):
    need=np.zeros((len(V),3)); worst=[]
    for M,(X,FX) in zip(Ms,SKN):
        B=p.blend(M); Q=np.einsum('nij,nj->ni',B[:,:,:3],V)+B[:,:,3]; ids=np.r_[tube[int(k0)-6:int(k1)+6].ravel(),ri]; pt,n,f,bc,sd=nearest(Q[ids],X,FX,rad=.06); ok=f>=0; a=np.where(ok,np.maximum(gap+(ids<nb)*E_('GAPB',.006)*(P[ids,1]>-9)-sd,0),0); worst.append(a.max()); bad=(a>.004); where=P[ids[bad]].round(2)
        d=np.linalg.solve(B[ids][:,:,:3],(n*a[:,None])[...,None])[...,0]; up=np.linalg.norm(d,axis=1)>np.linalg.norm(need[ids],axis=1); need[ids[up]]=d[up]
    print('Q pass',it,'worst depth mm',(np.array(worst)*1000).round(1),'last pose: points',len(where),'mean',where.mean(0).round(2) if len(where) else '','band' if (ids[bad]>=nb).any() else 'cardigan')
    # band: one shift for each ring
    nt=need[tube]; i=np.linalg.norm(nt,axis=2).argmax(1); r=nt[k,i]; a=np.linalg.norm(r,axis=1); di=gf(r,4,axis=0); di/=np.linalg.norm(di,axis=1)[:,None]+1e-9; a2=gf(mf(a,9),4); V[tube]+=(di*a2[:,None])[:,None]
    # cardigan: spread, then smooth
    nbv=need[body]; a=np.linalg.norm(nbv,axis=1); u=nbv.copy()
    for _ in range(6): u=L@u; 
    for _ in range(3): a=np.maximum(a,Ad.multiply(a).max(1).toarray().ravel()*.9)
    for _ in range(8): a=L@a
    for _ in range(20): u=L@u
    V[body]+=u/(np.linalg.norm(u,axis=1)[:,None]+1e-9)*a[:,None]
    dd2,j2=t.query(P[body]); jo=np.exp(-.5*(np.maximum(dd2-.006,0)/.02)**2)[:,None]; V[body]=V[body]+((di*a2[:,None])[j2//m]-u/(np.linalg.norm(u,axis=1)[:,None]+1e-9)*a[:,None])*jo
even(V)
dm=np.linalg.norm(p.pose(M0,V)-P,axis=1); i=dm.argmax(); print('Q max move at',P[i].round(3),'band' if i>=nb else 'cardigan')
r=np.argsort(-Wn,1)[:,:8]; v=np.take_along_axis(Wn,r,1); v/=v.sum(1,keepdims=True); Z=np.zeros_like(Wn); np.put_along_axis(Z,r,v,1); p.W=csr_matrix(Z)
S[N+'.V']=V*pd.MY; S[N+'.P']=p.pose(M0,V)*pd.MY; S[N+'.w8']=v; S[N+'.b8']=np.array(sk.N)[r]; np.savez(A[1],**S); print('Q moved max mm',(np.linalg.norm(p.pose(M0,V)-P,axis=1).max()*1000).round(1))
