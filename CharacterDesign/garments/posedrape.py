"""posedrape.py KEY FRAME OUT.npz : the clothes fall with real cloth physics (cloth.c) on the body IN THE POSE OF THE CLIP; the result goes back to the rest pose through the inverse of the skin weights, so that Unreal shows exactly this drape in that pose.
In: Saved/star15/drape/KEY.npz (drapebody.py), KEY_ref.json + KEY_live.json (joints.sh). Units m, Unreal axes (+x left, +y front). Out: for each garment NAME.V (rest) and NAME.P (posed), Body.P."""
from scipy.sparse import vstack as _vs
import sys,os,json,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE+'/men2_c'); sys.path.insert(0,HERE+'/../motion')
from tailor import *; import tailor; from act import qr,qi,qm,qn,slerp
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=HERE+'/../'; MY=np.array([1,-1,1.]); sm=lambda x,a,b:smooth01(x,a,b); EN=lambda k,d:float(os.environ.get(k,d))
class Mat(np.ndarray): t=1.
class Skel:
    def __init__(s,key,sk,frame,quiet=False):
        O=ROOT+'Saved/star15/drape/'; R=json.load(open(O+key+'_ref.json')); L=json.load(open(O+key+'_live.json')); S=json.load(open(ROOT+f'motion/data/{sk}.json')); par=dict(zip(S['N'],S['par'])); s.N=S['N']; s.ix={n:i for i,n in enumerate(s.N)}; s.par=[s.ix.get(par[n],-1) for n in s.N]; f=str(min(L['D'],key=lambda k:abs(int(k)-frame))); quiet or print('Q frame',f); ld=dict(zip(L['N'],L['D'][f]))
        A=np.array([R[n] for n in s.N]); B=np.array([ld[n] for n in s.N]); s.R=A; s.A=s.loc(A); s.B=s.loc(B)
    def loc(s,X):
        P,Q=X[:,:3]/100,qn(X[:,3:]); p=np.zeros_like(P); q=np.zeros_like(Q)
        for i,j in enumerate(s.par): p[i],q[i]=(P[i],Q[i]) if j<0 else (qr(qi(Q[j]),P[i]-P[j]),qn(qm(qi(Q[j]),Q[i])))
        return p,q
    def mats(s,t):
        """affine matrix rest -> pose t for each joint"""
        p=s.A[0]*(1-t)+s.B[0]*t; q=slerp(s.A[1],s.B[1],np.full(len(s.N),t)); P=np.zeros_like(p); Q=np.zeros_like(q)
        for i,j in enumerate(s.par): P[i],Q[i]=(p[i],q[i]) if j<0 else (P[j]+qr(Q[j],p[i]),qn(qm(Q[j],q[i])))
        q0=qn(s.R[:,3:]); p0=s.R[:,:3]/100; D=qn(qm(Q,qi(q0))); e=np.eye(3); M=np.stack([qr(D,np.broadcast_to(e[k],(len(D),3))) for k in range(3)],2); o=np.concatenate([M,(P-np.einsum('nij,nj->ni',M,p0))[:,:,None]],2).view(Mat); o.t=float(t); return o
class Part:
    def __init__(s,D,n,sk):
        s.n=n; s.V=D[n+'.V']*MY; s.F=D[n+'.F'][:,::-1].copy(); s.isl=D[n+'.isl']; s.mat=[str(x) for x in D[n+'.m']]; s.Fm=D[n+'.Fm']; g=[sk.ix.get(str(b),0) for b in D[n+'.g']]; s.W=csr_matrix((D[n+'.ww'],(D[n+'.wi'].astype(int),np.array(g,int)[D[n+'.wb'].astype(int)] if len(g) else np.zeros(0,int))),shape=(len(s.V),len(sk.N)))
        t=np.asarray(s.W.sum(1)).ravel()<1e-6
        if t.all(): s.W=csr_matrix((np.ones(len(s.V)),(np.arange(len(s.V)),np.full(len(s.V),sk.ix['head']))),shape=s.W.shape)
        elif t.any(): k=np.nonzero(~t)[0]; r=np.arange(len(s.V)); r[t]=k[cKDTree(s.V[k]).query(s.V[t])[1]]; s.W=s.W[r]; print('Q',n,t.sum(),'points without weights')
        s.W=diags(1/np.maximum(np.asarray(s.W.sum(1)).ravel(),1e-9))@s.W
    def blend(s,M): return (s.W@M.reshape(len(M),-1)).reshape(-1,3,4)
    def pose(s,M,V=None): B=s.blend(M); return np.einsum('nij,nj->ni',B[:,:,:3],s.V if V is None else V)+B[:,:,3]
    def unpose(s,M,P): B=s.blend(M); return np.linalg.solve(B[:,:,:3],(P-B[:,:,3])[...,None])[...,0]
def neck(h,b,sk):
    """the head mesh has no weights in the Blender file: near the seam as the body, higher up the head joint"""
    d,k=cKDTree(b.V).query(h.V); u=sm(d,.004,.055); H=csr_matrix((np.ones(len(h.V)),(np.arange(len(h.V)),np.full(len(h.V),sk.ix['head']))),shape=h.W.shape); h.W=(diags(1-u)@b.W[k]+diags(u)@H).tocsr()
def make(V,F,**ph):
    """cloth from a finished 3D shape: the shape of each triangle in the rest pose is its flat pattern; warp = up"""
    C=Cloth.__new__(Cloth); T=len(F); P=V[F]; nr=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])); up=np.array([0,0,1.]); t=up-nr*nr[:,2:]; bad=np.linalg.norm(t,axis=1)<.2; t[bad]=np.array([0,1.,0])-nr[bad]*nr[bad][:,1:2]; t=unit(t); hx=np.cross(t,nr)
    lw,ll=ph.pop('wide',0.),ph.pop('long',0.); c0=P.mean(1); lw=lw(c0)[:,None] if callable(lw) else lw; ll=ll(c0)[:,None] if callable(ll) else ll; uv=np.stack([np.einsum('nij,nj->ni',P-P[:,:1],hx)*(1+lw),np.einsum('nij,nj->ni',P-P[:,:1],t)*(1+ll)],2); C.uv=uv.reshape(-1,2); C.F0=np.arange(3*T).reshape(T,3); C.F=F.copy(); C.n=len(V); C.fp=np.zeros(T,int); C.names=['T']; C.x=V.copy(); C.v=np.zeros_like(V); C.physics(**ph)
    return C
def exclude(C,V,r):
    """points that are already near each other in the rest shape (double cloth, hems) do not push each other"""
    q=cKDTree(V).query_pairs(r,output_type='ndarray'); A=csr_matrix((np.ones(len(C.ex[1])),C.ex[1],C.ex[0]),shape=(C.n,C.n)); B=coo_matrix((np.ones(2*len(q)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,0]])),shape=(C.n,C.n)); A=(A+B).tocsr(); A.sort_indices(); C.ex=(A.indptr,A.indices)
def bind(V,F,q):
    """q (rest) on the surface V,F: triangle, barycentric, offset along the normal and in the plane"""
    pt,n,f,bc,sd=nearest(q,V,F,rad=.08); ok=f>=0; f=np.where(ok,f,0); fr=lambda X:frames(X,F[f]); o=np.einsum('nji,nj->ni',fr(V),q-(V[F[f]]*bc[...,None]).sum(1)); return dict(F=F[f],bc=bc,o=o,ok=ok)
def frames(X,T): a=X[T[:,1]]-X[T[:,0]]; b=X[T[:,2]]-X[T[:,0]]; n=unit(np.cross(a,b)); a=unit(a); return np.stack([a,np.cross(n,a),n],2)
def follow(b,X): return (X[b['F']]*b['bc'][...,None]).sum(1)+np.einsum('nij,nj->ni',frames(X,b['F']),b['o'])
def rigid(A,B):
    a,b=A.mean(0),B.mean(0); U,S,Vt=np.linalg.svd((A-a).T@(B-b)); R=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt); return (A-a)@R+b
def drape(p,sk,cols,main,pin,ph,thick=.003,fr=(45,70),rself=.004,mu=.25,vg=None,fg=None,nsub=16,smooth=1,noise=.01,pre=None,post=None):
    """p Part; cols(k0,k1) -> V0,V1,N,F ; main: mask of the points that are simulated; pin(V)->0..1 how strong a point follows the bones"""
    ids=np.nonzero(main)[0]; inv=-np.ones(len(p.V),int); inv[ids]=np.arange(len(ids)); F=inv[p.F[main[p.F].all(1)]]; V=p.V[ids]; C=make(V if pre is None else pre(V,F),F,**ph); C.x=V.copy(); C.thick[:]=thick; exclude(C,V,rself*1.7) if rself else None; k=pin(V); hard=k>.985; C.w=np.where(hard,0,C.w); T0,T1=fr; ms={}
    def M(j): 
        j=min(j,T0); 
        if j not in ms: ms[j]=sk.mats(float(smooth01(j/T0)))
        return ms[j]
    sub=Part.__new__(Part); sub.V=V; sub.W=p.W[ids]; tg={}
    def target(j):
        j=min(j,T0)
        if j not in tg: tg.clear(); tg[j]=sub.pose(M(j))
        return tg[j]
    soft=np.nonzero((k>.01)&~hard)[0]; C.v=np.random.default_rng(3).normal(size=V.shape)*noise
    if vg is not None: C.vg=np.full(C.n,1) if np.isscalar(vg) else vg[ids]; C.fg=fg
    tot=T0+T1; j=0
    while j<tot:
        t=target(j+1); C.x[hard]=t[hard]; C.pins={int(i):(t[i],float(4+400*k[i]**2)) for i in soft}; C.run(1,lambda _:cols(M(j),M(j+1)),rself=rself,mu=mu,damp=(4. if j<T0 else 2. if j<tot-20 else 9.),nsub=nsub,fps=60,quiet=j!=tot-1); C.v=np.where(hard[:,None],0,C.v); j+=1
    A=lap(C.n,C.E); X=C.x.copy()
    for _ in range(smooth): X=np.where(hard[:,None],X,.5*X+.5*(A@X))
    if post is not None: X=post(X,F)
    P=p.pose(M(T0)); P[ids]=X; oth=np.nonzero(~main&(cKDTree(V).query(p.V)[0]<.08))[0]; P[oth]=carry(p.V[oth],V,X); P[oth]=layers(p.V[oth],P[oth],V,X,F)
    for i in np.unique(p.isl[oth]):   # buttons, labels: stiff
        q=np.nonzero(p.isl==i)[0]
        if np.ptp(p.V[q],axis=0).max()<.035: P[q]=rigid(p.V[q],P[q])
    print('Q',p.n,'moved from the bone pose: median %.1f mm, max %.1f mm'%tuple(np.percentile(np.linalg.norm(X-sub.pose(M(T0)),axis=1)*1000,[50,100]))); return P,M(T0)
def hulls(p,sk,mats,z1=.2):
    """one closed convex obstacle for each shoe (without laces)"""
    from scipy.spatial import ConvexHull; o=[]
    use=np.isin(p.Fm,[i for i,m in enumerate(p.mat) if any(q in m for q in mats)])
    for sg in (1,-1):
        i=np.unique(p.F[use]); i=i[(p.V[i,0]*sg>0)&(p.V[i,2]<z1)]; h=ConvexHull(p.V[i]); u=np.unique(h.simplices); inv={a:b for b,a in enumerate(u)}; q=Part.__new__(Part); q.V=p.V[i[u]]; q.W=p.W[i[u]]; F=np.array([[inv[a] for a in t] for t in h.simplices]); n=np.cross(q.V[F[:,1]]-q.V[F[:,0]],q.V[F[:,2]]-q.V[F[:,0]]); f=(n*h.equations[:,:3]).sum(1)<0; F[f]=F[f][:,::-1]
        for _ in range(3):   # finer, for the nearest-point search
            E=np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,k=np.unique(E,axis=0,return_inverse=True); k=k.ravel()+len(q.V); t=len(F); q.V=np.vstack([q.V,q.V[u].mean(1)]); q.W=_vs([q.W,(q.W[u[:,0]]+q.W[u[:,1]])*.5]).tocsr(); a,b,c=k[:t],k[t:2*t],k[2*t:]; F=np.vstack([np.stack(x,1) for x in ((F[:,0],a,c),(a,F[:,1],b),(c,b,F[:,2]),(a,b,c))])
        q.F=F; o.append(q)
    return o
def cut(p,keep):
    q=Part.__new__(Part); q.__dict__.update(p.__dict__); q.F=p.F[keep(p.V[p.F].mean(1))]; return q
def relax(V,F,w,n=60):
    """takes baked folds out of the pattern where w>0"""
    E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0); A=lap(len(V),E); X=V.copy()
    for _ in range(n): X=X+.5*w[:,None]*(A@X-X)
    return X
def taut(V,W,z0,z1,deg=2,amt=.95):
    """a fitted shirt spans the hollow of the waist: the side profile between chest (z1) and belt (z0) becomes one soft line, no roll above the belt.
    V posed cloth, W 0..1 trunk points. The skin below is masked, so the line may cut a soft roll by some millimetres."""
    z=V[:,2]; X=V.copy(); i=np.nonzero((W>.5)&(z>z0-.03)&(z<z1+.03))[0]; Q=V[i]; A=np.c_[Q[:,2]-1.15,np.ones(len(i))]; c=np.linalg.lstsq(A,Q[:,:2],rcond=None)[0]; d=Q[:,:2]-A@c; r=np.linalg.norm(d,axis=1); a=np.arctan2(d[:,1],d[:,0])
    B=np.arange(-180,180,6); fit=[]
    for b in B:
        w=np.exp(-.5*((np.rad2deg(a)-b+180)%360-180)**2/7**2); k=w>.02; ends=1+3*((Q[k,2]<z0+.02)|(Q[k,2]>z1-.02)); fit.append(np.polyfit(Q[k,2]-1.15,r[k],deg,w=np.sqrt(w[k]*ends)))
    fit=np.array(fit); u=(np.rad2deg(a)+180)/6; j=np.floor(u).astype(int); f=u-j; C=fit[j%60]*(1-f)[:,None]+fit[(j+1)%60]*f[:,None]; zz=Q[:,2]-1.15; R=sum(C[:,n]*zz**(deg-n) for n in range(deg+1))
    side=sm(abs(np.cos(a)),.35,.75); w=amt*side*sm(Q[:,2],z0,z0+.03)*(1-sm(Q[:,2],z1-.05,z1)); g=np.clip(R-r,-.012,.02)*w; X[i,:2]+=d/r[:,None]*g[:,None]; print('Q taut mm in %.1f out %.1f'%(g.min()*1e3,g.max()*1e3)); return X
def folds(V0,X,F,L,k=1.):
    """small tension folds of a snug shirt. L: (side +1 front / -1 back, (x,z) start, (x,z) end, height mm, half width mm) on the rest shape V0; the ridge fades to its end, a soft valley lies on each side"""
    N0=vnormals(V0,F); N=vnormals(X,F); h=np.zeros(len(X))
    for sd,a,b,mm,wd in L:
        a,b=np.array(a),np.array(b); u=b-a; l=np.linalg.norm(u); u=u/l; n=np.array([-u[1],u[0]]); q=V0[:,[0,2]]-a; s_=q@u/l; d=q@n-.10*l*np.sin(np.pi*np.clip(s_,0,1))*(.6 if a[0]>0 else -.6); w=wd/1000*(1+.5*np.clip(s_,0,1)); e=sm(s_,-.08,.12)*(1-sm(s_,.45,1.05)); f=sm(sd*N0[:,1],-.15,.25)
        h+=mm/1000*e*f*(np.exp(-.5*(d/w)**2)-.45*np.exp(-.5*((abs(d)-2.1*w)/w)**2))
    print('Q folds up to %.1f mm down to %.1f mm'%(h.max()*1000*k,h.min()*1000*k)); return X+N*(h*k)[:,None]
def evenweights(p,zmax,sk,r=.05,sig=.018,rows=8):
    """bone weights without steps below zmax (rest height): gaussian mean of the near points, the strongest 8 stay (Unreal keeps 8). The new weights go to the blend through NAME.w8 / .b8"""
    t=cKDTree(p.V); d,j=t.query(p.V,k=160,distance_upper_bound=r); ok=np.isfinite(d); i=np.nonzero(ok); K=csr_matrix((np.exp(-.5*(d[i]/sig)**2),(i[0],j[i])),shape=(len(p.V),)*2); K=diags(1/np.asarray(K.sum(1)).ravel())@K; W=p.W.toarray(); S=np.asarray(K@(K@W)); f=(1-sm(p.V[:,2],zmax-.05,zmax))[:,None]; W=W*(1-f)+S*f
    b=np.argsort(-W,1)[:,:rows]; w=np.take_along_axis(W,b,1); w/=w.sum(1,keepdims=True); N=np.zeros_like(W); np.put_along_axis(N,b,w,1); p.W=csr_matrix(N); p.w8,p.b8=w,b; print('Q even weights',(f>0).sum())
def ease_out(X,F,spots,n=30,push=.002):
    """takes sharp corners and crushed folds out of the posed cloth round the spots [(point, radius)]; a small push along the normal keeps the volume"""
    w=np.zeros(len(X))
    for c,r in spots: w=np.maximum(w,1-sm(np.linalg.norm(X-c,axis=1),.55*r,r))
    Y=relax(X,F,w,n); N=vnormals(Y,F); print('Q ease_out: %d points, max %.1f mm'%((w>.05).sum(),np.linalg.norm(Y-X,axis=1).max()*1000)); return Y+N*(push*w)[:,None]
def hem(p,P,ed,h=.012,h2=.045):
    """the lowest h metres of a free edge (and the button on it) go straight on from the cloth above: no curl, no teeth. ed(V) = height of the edge in the rest shape at each point"""
    z=p.V[:,2]-ed(p.V); i=np.nonzero(z<h)[0]; a=np.nonzero((z>=h)&(z<h2))[0]; w=(1-sm(z[i],.6*h,h))[:,None]; Q=carry(p.V[i],p.V[a],P[a],sig=.02,k=48); P[i]=P[i]*(1-w)+Q*w
    for k in np.unique(p.isl[i]):
        q=np.nonzero(p.isl==k)[0]
        if np.ptp(p.V[q],axis=0).max()<.035: P[q]=rigid(p.V[q],carry(p.V[q],p.V[a],P[a],sig=.02,k=48))
    print('Q hem %d points'%len(i)); return P
def big(p,mats=None):
    u,c=np.unique(p.isl,return_counts=True); return p.isl==u[c.argmax()]
def stitch(p,P,mat,up=.0009,V=None,F=None):
    """embroidery: one smooth map (second order) for all letters together, so that they stay in line"""
    i=np.unique(p.F[np.isin(p.Fm,[k for k,m in enumerate(p.mat) if mat in m])]); 
    if not len(i): return
    c=p.V[i].mean(0); q=(p.V[i]-c)*20; A=np.stack([np.ones(len(i)),*q.T,q[:,0]**2,q[:,0]*q[:,2],q[:,2]**2],1); W=np.ones(len(i))
    for _ in range(8): X=np.linalg.lstsq(A*W[:,None],P[i]*W[:,None],rcond=None)[0]; e=np.linalg.norm(A@X-P[i],axis=1); W=1/(1+(e/.002)**2)
    P[i]=rigid(p.V[i],A@X)
    if V is not None:
        N=vnormals(V,F); c=P[i].mean(0); k=np.nonzero(np.linalg.norm(V-c,axis=1)<.09)[0]; n=unit(N[k[np.linalg.norm(V[k]-c,axis=1)<.045]].mean(0)[None])[0]; ux=unit(np.cross(n,[0,0,1.])[None])[0]; uy=np.cross(n,ux); f=lambda X:np.c_[(X-c)@ux,(X-c)@uy]   # straight on to the cloth along n: the line of the text stays straight
        T=F[np.isin(F,k).any(1)]; T=T[np.einsum('ij,j->i',np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),n)*np.sign(np.einsum('ij,ij->i',np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),N[T[:,0]]).sum())>0]; a2,b2,c2=(f(V[T[:,t]]) for t in range(3)); hv=[(V[T[:,t]]-c)@n for t in range(3)]; cr=lambda u,v:u[...,0]*v[...,1]-u[...,1]*v[...,0]; D=cr(b2-a2,c2-a2); D=np.where(abs(D)<1e-12,1e-12,D)
        def top(q): u=cr(b2-q[:,None],c2-q[:,None])/D; v=cr(c2-q[:,None],a2-q[:,None])/D; w=1-u-v; h=u*hv[0]+v*hv[1]+w*hv[2]; return np.where((u>=-1e-6)&(v>=-1e-6)&(w>=-1e-6),h,-9.).max(1)
        q=f(P[i]); H=np.stack([top(q+np.array(o)*.0012) for o in((0,0),(1,0),(-1,0),(0,1),(0,-1))]).max(0); ok=H>-1; print('Q letters on cloth %d of %d, depth before %.1f..%.1f mm, slant of n %s'%(ok.sum(),len(i),*(np.percentile(((P[i]-c)@n-H)[ok],[2,98])*1000),n.round(2))); H[~ok]=np.median(H[ok])
        P[i]+=n*(H+up-(P[i]-c)@n)[:,None]
    print('Q letters',len(i),'moved %.1f mm (median)'%(np.median(e)*1000))
def mark(p,mat,dx,dz):
    """moves the embroidery on the rest garment (m) and gives it the weights of the cloth below; .like tells drapeback.py which cloth point"""
    i=np.unique(p.F[np.isin(p.Fm,[k for k,m in enumerate(p.mat) if mat in m])]); m=np.nonzero(big(p))[0]; m=np.setdiff1d(m,i); T=cKDTree(p.V[m]); q=p.V[i]; print('Q mark from x %.3f..%.3f z %.3f..%.3f'%(q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max()))
    a=q.copy(); a[:,0]+=dx; a[:,2]+=dz; f=m[p.V[m,1]>.02]; d,j=cKDTree(p.V[f][:,[0,2]]).query(a[:,[0,2]],k=6); w=1/(d+.002)**2; a[:,1]=(p.V[f[j],1]*w).sum(1)/w.sum(1)+.0015; p.V[i]=a; k=f[j[:,0]]; W=p.W.tolil(); W[i]=p.W[k].tolil(); p.W=W.tocsr(); p.like=np.c_[i,k]
def carry(q,A,B,sig=.012,k=32):
    """points q move with the cloth A -> B: a soft rigid fit on the nearest cloth points; keeps the shape of bands, collars, hems"""
    d,j=cKDTree(A).query(q,k=k); w=np.exp(-np.maximum(d**2-d[:,:1]**2,0)/(2*sig**2)); w/=w.sum(1,keepdims=True); a=(A[j]*w[...,None]).sum(1); b=(B[j]*w[...,None]).sum(1); H=np.einsum('nk,nki,nkj->nij',w,A[j]-a[:,None],B[j]-b[:,None]); U,S,Vt=np.linalg.svd(H); D=np.repeat(np.eye(3)[None],len(q),0); D[:,2,2]=np.sign(np.linalg.det(U@Vt)); R=U@D@Vt; return np.einsum('ni,nij->nj',q-a,R)+b
def above(P,V,F,d=.002,r=.012,rad=.04):
    """moves a band that sank into the cloth V,F out again, as a whole (over r)"""
    N=vnormals(V,F); pt,n,f,bc,sd=nearest(P,V,F,rad=rad); sd=np.where(f>=0,sd,1.); Q=cKDTree(P).query_ball_point(P,r); lift=np.array([max(0.,d-sd[q].min()) for q in Q]); lift=np.array([lift[q].mean() for q in Q]); nn=(N[F[f.clip(0)]]*bc[...,None]).sum(1); nn=unit(np.array([nn[q].mean(0) for q in Q])); return P+nn*(lift*(f>=0))[:,None]
def layers(q,Q,V,X,F,top=.002,r=.006):
    """bands, pockets, plackets that lie outside the cloth in the rest shape (q on V) stay outside in the pose (Q on X)"""
    a=nearest(q,V,F,rad=.03); b=nearest(Q,X,F,rad=.03); N=vnormals(X,F); ok=(a[2]>=0)&(b[2]>=0)&(a[4]>-.0004)&(a[4]<.012); need=np.where(ok,np.clip(np.clip(a[4],.0009,top)-b[4],0,.004),0.); T=cKDTree(Q[ok]) if ok.any() else None
    if T is None: return Q
    nn=(N[F[b[2].clip(0)]]*b[3][...,None]).sum(1); L=T.query_ball_point(Q[ok],r); z=need[ok]; z1=np.array([z[l].max() for l in L]); z2=np.array([z1[l].mean() for l in L]); O=Q.copy(); O[ok]+=unit(nn[ok])*np.maximum(z2,z)[:,None]; print('Q layers: %d of %d points lifted, max %.1f mm'%((z2>1e-4).sum(),len(q),z2.max()*1000)); return O
def sleeve(p,P,b,sk,d=.002,x0=.19,x1=.225,zmin=-9):
    """last step: no arm skin through the sleeve"""
    arm=np.array([any(q in n for q in('upperarm','lowerarm')) for n in sk.N]).astype(float); B=b.pose(sk.mats(1.)); w=b.W@arm; FF=b.F[(w[b.F]>.5).all(1)]; a=p.W@arm; i=np.nonzero(a>.35)[0]; k=0; s=(sm(abs(p.V[i,0]),x0,x1)*sm(p.V[i,2],zmin,zmin+.02))[:,None]
    for _ in range(4): Q=above(P[i],B,FF,d,r=.008,rad=.015)-P[i]; l=np.linalg.norm(Q,axis=1,keepdims=True); Q*=s*np.minimum(1,.009/np.maximum(l,1e-9)); k=max(k,np.linalg.norm(Q,axis=1).max()); P[i]+=Q
    print('Q sleeve: %d points, moved max %.1f mm'%(len(i),k*1000))
def attach(p,sk,M,V,F,X,k,r=.05):
    """a thing that lies on the cloth (V,F rest -> X posed): follows it with weight k(V), else the bones"""
    b=bind(V,F,p.V); P=p.pose(M); w=k(p.V)*b['ok']; return P*(1-w[:,None])+follow(b,X)*w[:,None]
def collider(parts,sk,F=None):
    """several parts (Part, or fixed (rest V from posed drape, Part)) in one obstacle"""
    off=np.cumsum([0]+[len(q[0].V) for q in parts]); FF=np.vstack([q[0].F+o for q,o in zip(parts,off)]); cache={}
    def P(M):
        k=id(M)
        if k not in cache:
            if len(cache)>3: cache.clear()
            cache[k]=np.vstack([q[0].pose(M,q[0].V+(q[1]-q[0].V)*float(smooth01(M.t/.6)) if len(q)>1 else None) for q in parts])
        return cache[k]
    def cols(a,b): v0,v1=P(a),P(b); return v0,v1,vnormals(v1,FF),FF
    return cols
def soften(b,sk,gap=.022,deep=.005):
    """soft flesh: where arm and trunk (or the thighs) press on each other in the pose, the obstacle gives way so that the cloth layers have space"""
    M=sk.mats(1.); X=b.pose(M); N=vnormals(X,b.F); c=[]; arm=np.array([any(q in n for q in('arm','hand','wrist','index','middle','ring','pinky','thumb')) for n in sk.N])
    w=b.W@arm.astype(float); L=X[:,0]>X[w<.5,0].mean(); Z=np.zeros(len(X))
    for sd in (L,~L):
        a=np.nonzero(sd&(w>.6))[0]; t=np.nonzero(sd&(w<.4))[0]
        for p,q in((a,t),(t,a)): d,k=cKDTree(X[q]).query(X[p]); f=(N[p]*N[q[k]]).sum(1)<-.2; Z[p]=np.maximum(Z[p],np.where(f,deep*(1-sm(d,.4*gap,gap)),0))
    q=Part.__new__(Part); q.__dict__.update(b.__dict__); E=np.unique(np.sort(np.vstack([b.F[:,[0,1]],b.F[:,[1,2]]]),1),axis=0); A=lap(len(X),E)
    for _ in range(6): Z=.5*Z+.5*(A@Z)
    print('Q soft flesh: %d points, max %.1f mm'%((Z>.0005).sum(),Z.max()*1000)); q.V=b.unpose(M,X-N*Z[:,None]); return q
KEYS=dict(david='David_R2_skel',maria='Maria82_R2_skel',garden='Gardener_skel')
def main(key,frame,out):
    D=np.load(ROOT+f'Saved/star15/drape/{key}.npz',allow_pickle=True); sk=Skel(key,KEYS[key],int(frame)); names=sorted({k.split('.')[0] for k in D.files if k.endswith('.V')}); T={n:Part(D,n,sk) for n in names}; body=T['Body']; neck(T['FaceHead'],body,sk); ref={n:sk.R[i][:3]/100 for n,i in sk.ix.items()}; R={}
    N=vnormals(body.V,body.F); c=body.V.mean(0); print('Q normals out %.2f'%((N*(body.V-[0,0,1.]))[:,:2].sum(1)>0).mean())
    import runpy; G=runpy.run_path(HERE+f'/drape_{key}.py'); M=G['go'](T,sk,ref,R)   # R[name]=(posed)
    for n in names: R.setdefault(n,T[n].pose(M))
    O={}
    for n,P in R.items(): O[n+'.P']=P*MY; O[n+'.F']=T[n].F; O[n+'.Fm']=T[n].Fm; O[n+'.m']=np.array(T[n].mat); O[n+'.V']=T[n].unpose(M,P)*MY; e=np.abs(O[n+'.V']-T[n].V*MY).max(); print('Q',n,'rest shape changes up to %.1f cm'%(e*100))
    for n in R:
        if hasattr(T[n],'w8'): O[n+'.w8']=T[n].w8; O[n+'.b8']=np.array(sk.N)[T[n].b8]
        if hasattr(T[n],'like'): O[n+'.like']=T[n].like
    np.savez(out,**O)
if __name__=='__main__': sys.modules['posedrape']=sys.modules['__main__']; main(*sys.argv[1:4])
