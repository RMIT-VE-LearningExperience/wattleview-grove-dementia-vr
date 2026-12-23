"""stripfix.py IN.npz OUT.npz [FRAME] : David's polo after posedrape.py: the button strip with its stitches, buttons and under-strip gets the shape of the approved rest garment again (a rigid copy, fitted on its lower half) and lies on the posed shirt at the rest height. Shirt and collar stay. The parts take the bone weights of the shirt below.
Then: the bend of the strip goes away by ST (.35), along the slope SL of the neck edge; the open ends of the collar are sewn (two layers become one edge), the edge cords lie on that edge, and the under-strip goes below the shirt.
env STR = share of the correction (.8), SIG = size of the shirt patch for the height in m (.012), LO = lower share of the strip for the fit (.5)"""
import sys,os; A=sys.argv[1:]; sys.argv=sys.argv[:1]; R=os.path.dirname(os.path.abspath(__file__))+'/../'; sys.path.insert(0,R+'garments')
import numpy as np, posedrape as pd; from scipy.sparse import csr_matrix; from scipy.spatial import cKDTree
E_=lambda k,d:float(os.environ.get(k,d)); N='David_Polo'; D=np.load(R+'Saved/star15/drape/david.npz',allow_pickle=True); S=dict(np.load(A[0],allow_pickle=True)); sk=pd.Skel('david','David_R2_skel',int(A[2]) if len(A)>2 else 30); M=sk.mats(1.); p=pd.Part(D,N,sk); G=p.V.copy()
P=p.pose(M,S[N+'.V']*pd.MY); isl=p.isl; u,c=np.unique(isl,return_counts=True); o=np.argsort(-c); body=isl==u[o[0]]; big=set(u[o[:2]])
st=[i for i in u if (isl==i).sum()==216 and abs(G[isl==i,0]).max()<.05][0]; q=np.nonzero(isl==st)[0]; t=cKDTree(G[q]); lo,hi=G[q].min(0),G[q].max(0); grp=[q]
for i in u:
    if i in big or i==st: continue
    j=np.nonzero(isl==i)[0]; g=G[j]
    if (g[:,1]>.03).all() and (g.min(0)[[0,2]]>lo[[0,2]]-.006).all() and (g.max(0)[[0,2]]<hi[[0,2]]+[.006,.004]).all() and np.median(t.query(g)[0])<.007: grp.append(j)
a=np.concatenate(grp); print('Q parts',len(grp),'points',len(a),[(int(isl[g[0]]),len(g),G[g].mean(0).round(3).tolist()) for g in grp[1:]][:24])
z=G[q,2]; low=q[z<z.min()+E_('LO',.5)*np.ptp(z)]; X,Y=G[low],P[low]; x0,y0=X.mean(0),Y.mean(0); U,_,Vt=np.linalg.svd((X-x0).T@(Y-y0)); d=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); Ro=U@d@Vt; rig=(G[a]-x0)@Ro+y0
print('Q lower fit mm',np.linalg.norm((X-x0)@Ro+y0-Y,axis=1).mean().round(4)*1000,'top difference mm',((rig-P[a])[G[a,2]>hi[2]-.01].mean(0)*1000).round(1))
def frame(B,nv,at):  # smooth surface of the shirt: a plane through the patch near each point, height along one direction
    ax=nv/np.linalg.norm(nv); e=np.cross([0,0,1.],ax); e/=np.linalg.norm(e); f=np.cross(ax,e); c=lambda X:np.c_[(X-at)@e,(X-at)@f,(X-at)@ax]; return ax,e,f,c
def height(B,Q,s):
    T=cKDTree(B[:,:2]); dd,j=T.query(Q[:,:2],k=60); w=np.exp(-.5*(dd/s)**2)+1e-6; K=np.concatenate([np.ones((*j.shape,1)),B[j,:2]-Q[:,None,:2]],2); W=(K*w[...,None]).transpose(0,2,1); r=np.linalg.solve(W@K+np.eye(3)*1e-9,W@B[j,2:3]); return r[:,0,0]
def layer(Vs,Qp):
    vn=pd.vnormals(Vs,p.F); b=np.nonzero(body&(np.linalg.norm(Vs-Qp.mean(0),axis=1)<.15))[0]; dd,j=cKDTree(Vs[b]).query(Qp,k=12); nv=vn[b][j].reshape(-1,3).mean(0); nv/=np.linalg.norm(nv); nv*=np.sign(((Qp-Vs[b][j[:,0]])@nv).mean()) or 1; b=b[np.abs(vn[b]@nv)>.3]; ax,e,f,c=frame(Vs[b],nv,Qp.mean(0)); return b,ax,e,f,c
b0,ax0,e0,f0,c0=layer(G,G[a]); g0=c0(G[a]); off=g0[:,2]-height(c0(G[b0]),g0,E_('SIG',.012)); print('Q rest height over the shirt mm',(np.percentile(off,[0,5,50,95,100])*1000).round(1))
tgt=P[a]+(rig-P[a])*E_('STR',.8); b1,ax,e,f,c1=layer(P,tgt); at=tgt.mean(0); y=c1(tgt); nq=len(q); s0=np.sign((f@(P[q[z.argmax()]]-P[q[z.argmin()]]))); y[:,1]*=s0; f=f*s0; c1=lambda X:np.c_[(X-at)@e,(X-at)@f,(X-at)@ax]
# straight: the middle line of the strip, as x over height; the lower part gives the line
up=(z-z.min())/np.ptp(z); lv=np.round(up*12).astype(int); mid=np.array([y[:nq][lv==k].mean(0)[:2] for k in range(13) if (lv==k).any()]); k3=np.poly1d(np.polyfit(mid[:,1],mid[:,0],3)); v0,v1=mid[0,1],mid[-1,1]; vm=v0+(v1-v0)*.45; k1=np.poly1d(np.polyfit(np.linspace(v0,vm,9),k3(np.linspace(v0,vm,9)),1))
bend=lambda v:(k3(np.clip(v,v0,v1))-k1(np.clip(v,v0,v1)))*E_('ST',.35)
ed=np.nonzero(body)[0]; fe=np.sort(np.concatenate([p.F[:,[0,1]],p.F[:,[1,2]],p.F[:,[2,0]]]),1); ue,ce=np.unique(fe,axis=0,return_counts=True); be=np.unique(ue[ce==1]); be=be[body[be]&(G[be,2]>1.5)&(G[be,1]>.05)]; ne=c1(P[be]); ne=ne[np.argsort(ne[:,0])]
d=bend(y[:,1]); y[:,0]-=d; y[:,1]-=np.abs(d)*E_('SL',.47); print('Q bend at the top mm %.1f'%(bend(v1)*1000))
y[:,2]=height(c1(P[b1]),y,E_('SIG',.012))+off; P2=P.copy(); P2[a]=at+y[:,:1]*e+y[:,1:2]*f+y[:,2:]*ax
T=cKDTree(P[b1]); W=p.W.toarray(); dd,j=T.query(P2[a],k=40); w=np.exp(-.5*(dd/.018)**2)+1e-9; w/=w.sum(1,keepdims=True); W[a]=(W[b1[j]]*w[...,None]).sum(1)
for g in grp[1:]:
    if np.ptp(G[g],axis=0).max()<.02: W[g]=W[g].mean(0)
# under-strip and top button: below / on the shirt
us=np.nonzero(isl==9527)[0]; tb=np.nonzero((isl>=9611)&(isl<9717))[0]; o0=c0(G); hs=lambda i:o0[i,2]-height(c0(G[b0]),o0[i],.012)
yy=c1(P[us]); yy[:,2]=height(c1(P[b1]),yy,.012)-.004; yy[:,1]-=.006; P2[us]=at+yy[:,:1]*e+yy[:,1:2]*f+yy[:,2:]*ax
yb=c1(P[tb]); ct=yb.mean(0); inb=c1(P[be]); ctn=ct.copy(); ctn[1]-=.0085; ctn[0]+=np.sign(ct[0]-mid[-1,0])*.004; sh=c1(P[b1]); h3=height(sh,np.array([ctn]*1),.008)[0]; ctn[2]=h3+.0012+(ct[2]-yb[:,2].min()); yb+=ctn-ct; P2[tb]=at+yb[:,:1]*e+yb[:,1:2]*f+yb[:,2:]*ax
dd,j=T.query(P2[tb].mean(0),k=30); w=np.exp(-.5*(dd/.01)**2); W[tb]=(W[b1[j]]*w[:,None]).sum(0)/w.sum()
# collar ends: rows of 40 points, point k and point 40-k are the two layers
for r0,cord in((7229,0),(9100,0)):
    k=np.arange(1,40); A0=r0+k; B0=r0+40-k; m0=(G[A0]+G[B0])/2; m=(P[A0]+P[B0])/2; w=(W[A0]+W[B0])/2; n=20
    e2=m[:n].copy()
    for _ in range(12): g=e2.copy(); g[1:-1]=.5*e2[1:-1]+.25*(e2[:-2]+e2[2:]); keep=np.linalg.norm(m0[:n]-m0[n-1],axis=1)<.03; e2=np.where(keep[:,None],e2,g)
    if r0==7229:  # his left leaf is clean: only its cord goes to the edge of the outer layer
        L=A0 if G[A0[:n],1].mean()>G[B0[:n],1].mean() else B0; m0,e2=G[L[:n]],P[L[:n]]; w=W[L]; full=P[A0]
    else: full=np.concatenate([e2,e2[::-1][1:]])
    dl=full-P[A0]; cl=np.nonzero(isl==7229)[0]; dd,j=cKDTree(P[A0]).query(P[cl],k=6); wk=np.exp(-.5*(dd/.003)**2); fall=np.exp(-.5*(dd[:,:1]/.004)**2); P2[cl]+=(dl[j]*wk[...,None]).sum(1)/(wk.sum(1,keepdims=True)+1e-9)*fall; P2[A0]=full
    if r0!=7229: W[A0]=w
    print('Q collar end: layers apart mm',(np.linalg.norm(P[A0]-P[B0],axis=1).max()*1000).round(1),'moved max',(np.linalg.norm(dl,axis=1).max()*1000).round(1))
    ci=min((9140,9194),key=lambda i:np.linalg.norm(G[isl==i].mean(0)-m0.mean(0))); cd=np.nonzero(isl==ci)[0].reshape(-1,3); fi=np.linspace(0,n-1,200); fr=lambda X:np.stack([np.interp(fi,range(n),X[:n,x]) for x in range(X.shape[1])],1); R0,R1,RW=fr(m0),fr(e2),fr(w)
    for ring in cd: cc=G[ring].mean(0); h=cKDTree(R0).query(cc)[1]; P2[ring]=R1[h]+(P[ring]-P[ring].mean(0))*.35; W[ring]=RW[h]
r=np.argsort(-W,1)[:,:8]; v=np.take_along_axis(W,r,1); v/=v.sum(1,keepdims=True); Z=np.zeros_like(W); np.put_along_axis(Z,r,v,1); p.W=csr_matrix(Z)
S[N+'.V']=p.unpose(M,P2)*pd.MY; S[N+'.P']=P2*pd.MY; S[N+'.w8']=v; S[N+'.b8']=np.array(sk.N)[r]; np.savez(A[1],**S); print('Q moved max mm',(np.linalg.norm(P2-P,axis=1).max()*1000).round(1))
