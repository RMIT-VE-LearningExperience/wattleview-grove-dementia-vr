"""tailor.py: shared tools for the garments. Runs in plain Python (numpy, scipy), not in Blender.
Body (pose, skin weights), sewing patterns -> cloth, the solver call, details laid on the cloth in pattern space, mesh container."""
import numpy as np,ctypes,math,os,sys
from scipy.spatial import cKDTree,Delaunay
from scipy.interpolate import PchipInterpolator,CubicSpline
from scipy.sparse import coo_matrix,csr_matrix,diags
HERE=os.path.dirname(os.path.abspath(__file__))
lib=ctypes.CDLL(HERE+'/work/libcloth.dylib'); dp=ctypes.POINTER(ctypes.c_double); ip=ctypes.POINTER(ctypes.c_int)
fd=lambda a:a.ctypes.data_as(dp); fi=lambda a:a.ctypes.data_as(ip); ca=lambda a,t=np.float64:np.ascontiguousarray(a,dtype=t)
unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
cr2=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]
def smooth01(x,a=0,b=1): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def vnormals(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return unit(N)
def nearest(x,V,F,N=None,rad=.05):
    x=ca(x); V=ca(V); F=ca(F,np.int32); N=ca(vnormals(V,F) if N is None else N); n=len(x); pt=np.zeros((n,3)); nn=np.zeros((n,3)); f=np.zeros(n,np.int32); bc=np.zeros((n,3)); sd=np.zeros(n)
    lib.nearest(ctypes.c_int(n),fd(x),fd(V),fd(N),ctypes.c_int(len(V)),fi(F),ctypes.c_int(len(F)),ctypes.c_double(rad),fd(pt),fd(nn),fi(f),fd(bc),fd(sd)); return pt,nn,f,bc,sd
def arcR(a,b):
    a,b=unit(a),unit(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
def axR(ax,deg):
    ax=unit(np.array(ax,float)); t=math.radians(deg); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(t)*K+(1-math.cos(t))*K@K
def frac(R,t):
    c=np.clip((np.trace(R)-1)/2,-1,1); an=math.degrees(math.acos(c))
    if an<1e-6: return np.eye(3)
    ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]); return axR(ax,an*t)
class Body:
    """rest = A-pose. pose(t): t 0 = rest, 1 = arms down (the calm standing pose of stand_calc.py)."""
    def __init__(s,who,abd=9,back=2,flex=14,drop=5,foot=.112,toe=8):
        d=np.load(f'{HERE}/work/{who}.npz'); s.d=d; s.bn=[str(b) for b in d['bones']]; s.ix={b:i for i,b in enumerate(s.bn)}; s.par=d['parent']; s.X=d['head']; s.who=who
        HF=d['HF']; zn=s.X[s.ix['neck_01']][2]; use=np.unique(HF); mp=-np.ones(len(d['HV']),int); mp[use]=np.arange(len(use)); HV=d['HV'][use]; HF=mp[HF]
        CW=d['CW']; q=cKDTree(d['CV']); dd,j=q.query(HV,8); w=1/(dd+.004)**2; w/=w.sum(1,keepdims=True); HW=(CW[j]*w[...,None]).sum(1)
        s.V=np.vstack([d['BV'],HV]); s.F=np.vstack([d['BF'],HF+len(d['BV'])]); s.W=np.vstack([d['BW'],HW]).astype(np.float64); s.nb=len(d['BV']); s.head_use=use
        s.opt=dict(abd=abd,back=back,flex=flex,drop=drop,foot=foot,toe=toe); s.full=s._rots()
    def j(s,n): return s.X[s.ix[n]]
    def _rots(s):
        o=s.opt; fix={}
        for S,sg in(('l',1),('r',-1)):
            cl=axR((0,1,0),sg*o['drop']); fix['clavicle_'+S]=cl; J=lambda n:s.j(n+'_'+S); ua=J('lowerarm')-J('upperarm'); la=J('hand')-J('lowerarm')
            t=math.radians(o['abd']); bk=math.radians(o['back']); du=unit(np.array([sg*math.sin(t),math.sin(bk),-math.cos(t)])); e=math.radians(o['flex']-o['back']); dl=unit(np.array([sg*math.sin(t*.55),-math.sin(e),-math.cos(e)]))
            qu=arcR(ua,du); fix['upperarm_'+S]=qu; fix['lowerarm_'+S]=arcR(qu@la,dl)@qu
            h,f=J('thigh'),J('foot'); v0=f-h; dx=sg*o['foot']-h[0]; v1=np.array([dx,v0[1],-math.sqrt(max(v0@v0-dx*dx-v0[1]**2,1e-6))]); q=arcR(v0,v1); fix['thigh_'+S]=q; fix['calf_'+S]=q
            b=J('ball')-J('foot'); now=math.degrees(math.atan2(b[0]*sg,-b[1])); fix['foot_'+S]=axR((0,0,1),sg*(o['toe']-now)); fix['ball_'+S]=fix['foot_'+S]
        return fix
    def mats(s,t):
        if 'poseR' in s.d: return s.realmats(t)
        n=len(s.bn); R=np.zeros((n,3,3)); W=np.zeros((n,3)); done={}
        order=[]; 
        def visit(i):
            if i in done: return
            p=s.par[i]
            if p>=0: visit(p)
            f=s.full.get(s.bn[i]); R[i]=frac(f,t) if f is not None else (R[p] if p>=0 else np.eye(3)); W[i]=s.X[i] if p<0 else W[p]+R[p]@(s.X[i]-s.X[p]); done[i]=1
        for i in range(n): visit(i)
        return R,W-np.einsum('nij,nj->ni',R,s.X)
    def level(s,bone='spine_05'):
        """turn the whole pose so that this bone has no roll and no yaw at t=1 and stands on x=0: the collar tools mirror left and right in the world"""
        if 'poseR' not in s.d: return
        R=s.d['poseR'][s.ix[bone]]; p=s.d['poseW'][s.ix[bone]].copy(); pit=math.atan2(R[2,1],R[2,2]); c,q=math.cos(pit),math.sin(pit); G=np.array([[1,0,0],[0,c,-q],[0,q,c]])@R.T
        d=dict(s.d); d['poseR']=np.einsum('ij,njk->nik',G,s.d['poseR']); d['poseW']=(s.d['poseW']-p)@G.T+p*np.array([0,1,1]); s.d=d; print('Q level',bone,'turned by deg %.1f'%math.degrees(math.acos(min(1,(np.trace(G)-1)/2))),'side shift mm %.1f'%(p[0]*1000))
    def realmats(s,t):
        """t 0 = rest, 1 = MetaHuman's calm idle pose exactly as in Unreal (work/WHO.npz: poseR, poseW of real.py); between them each joint turns by the part t"""
        n=len(s.bn); PR,PW=s.d['poseR'],s.d['poseW']; R=np.zeros((n,3,3)); W=np.zeros((n,3)); done=set()
        def visit(i):
            if i in done: return
            p=s.par[i]; done.add(i)
            if p<0: R[i]=frac(PR[i],t); W[i]=s.X[i]*(1-t)+PW[i]*t; return
            visit(p); R[i]=R[p]@frac(PR[p].T@PR[i],t); full=PW[p]+PR[p]@(s.X[i]-s.X[p]); W[i]=W[p]+R[p]@((s.X[i]-s.X[p])+t*PR[p].T@(PW[i]-full))
        for i in range(n): visit(i)
        return R,W-np.einsum('nij,nj->ni',R,s.X)
    def skin(s,V,W,t):
        R,T=s.mats(t); M=np.einsum('vb,bij->vij',W,R); return np.einsum('vij,vj->vi',M,V)+W@T
    def unskin(s,V,W,t):
        R,T=s.mats(t); M=np.einsum('vb,bij->vij',W,R); return np.linalg.solve(M,(V-W@T)[...,None])[...,0]
    def posed(s,t): return s.skin(s.V,s.W,t)
    def group(s,keys,not_=()): return np.array([any(k in b for k in keys) and not any(k in b for k in not_) for b in s.bn])
# ---------- main bones only: the corrective and helper bones are driven by the body in Unreal, the cloth must not follow them alone
KEEP=('pelvis','spine_01','spine_02','spine_03','spine_04','spine_05','neck_01','neck_02','head')+tuple(b+x for x in('_l','_r') for b in('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball','upperarm_twist_01','upperarm_twist_02','lowerarm_twist_01','lowerarm_twist_02','calf_twist_01','calf_twist_02','thigh_twist_01','thigh_twist_02'))
def mainW(b,W,twist=False):
    K=[k for k in KEEP if twist or 'twist' not in k]; M=np.zeros((len(b.bn),len(b.bn)))
    for i in range(len(b.bn)):
        j=i
        while j>=0 and b.bn[j] not in K: j=b.par[j]
        M[i,j if j>=0 else b.ix['pelvis']]=1
    return W@M
def edges(F): E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); return np.unique(np.sort(E,1),axis=0)
def lap(n,E,w=None): 
    A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); d=np.asarray(A.sum(1)).ravel(); return diags(1/np.maximum(d,1))@A
def top4(W,k=4):
    W=W.copy(); ix=np.argsort(-W,1)[:,k:]; np.put_along_axis(W,ix,0,1); W[W<.004]=0; return W/W.sum(1,keepdims=True)
def cloth_weights(b,V,t,E=None,it=40,k=24,mask=None,own=None):
    """weights for points V in pose t: from the nearest skin, then made even along the cloth"""
    P=b.posed(t); ok=np.ones(len(P),bool) if mask is None else mask; W0=mainW(b,b.W)[ok]; kd=cKDTree(P[ok]); d,j=kd.query(V,k); w=1/(d+.012)**2; w/=w.sum(1,keepdims=True); W=(W0[j]*w[...,None]).sum(1)
    if E is not None:
        A=lap(len(V),E)
        for _ in range(it): W=.5*W+.5*(A@W)
    return top4(W)
# ---------- patterns
def poly(*pts): return np.array(pts,float)
def curve(pts,n=60):
    p=np.array(pts,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n); return np.stack([CubicSpline(s,p[:,k])(t) for k in range(2)],1) if len(p)>2 else p
def bez(a,b,c,d,n=40): t=np.linspace(0,1,n)[:,None]; a,b,c,d=map(np.array,(a,b,c,d)); return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
def plen(p): return np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
def resample(p,n): s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; t=np.linspace(0,s[-1],n+1); return np.stack([np.interp(t,s,p[:,k]) for k in range(p.shape[1])],1)
def inside(P,q):
    x,y=q[:,0],q[:,1]; r=np.zeros(len(q),bool); a=P; b=np.roll(P,-1,0)
    for (x0,y0),(x1,y1) in zip(a,b):
        if y0==y1: continue
        c=(y0>y)!=(y1>y); r^=c&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
class Panel:
    def __init__(s,name,edges_): s.name=name; s.e=[(k,np.asarray(p,float)) for k,p in edges_]; s.n={}; s.flip=False
    def len(s,k): return plen(dict(s.e)[k])
class Cloth:
    def __init__(s,panels,seams,h=.010):
        """seams: (panelA,edgeA,panelB,edgeB,reverse)"""
        s.p={p.name:p for p in panels}; s.h=h
        for a,ea,b,eb,_ in seams: n=max(2,round(max(s.p[a].len(ea),s.p[b].len(eb))/h)); n=max(n,s.p[a].n.get(ea,0),s.p[b].n.get(eb,0)); s.p[a].n[ea]=n; s.p[b].n[eb]=n
        for a,ea,b,eb,_ in seams: n=max(s.p[a].n[ea],s.p[b].n[eb]); s.p[a].n[ea]=n; s.p[b].n[eb]=n
        UV=[];F=[];PF=[];pid=[];off=0; s.bd={}; s.rng={}
        for pi,p in enumerate(panels):
            pts=[]; 
            for k,c in p.e:
                n=p.n.get(k) or max(1,round(plen(c)/h)); q=resample(c,n); s.bd[p.name,k]=(off+len(pts),n); pts+=list(q[:-1])
            nb=len(pts); B=np.array(pts); 
            for k in list(s.bd):
                if k[0]==p.name: a,n=s.bd[k]; s.bd[k]=np.array([off+(a-off+i)%nb for i in range(n+1)]) if not isinstance(s.bd[k],np.ndarray) else s.bd[k]
            lo,hi=B.min(0),B.max(0); ys=np.arange(lo[1]-h,hi[1]+h,h*.866); G=np.array([(x+(i%2)*h/2,y) for i,y in enumerate(ys) for x in np.arange(-math.ceil(-(lo[0]-h)/h)*h if lo[0]<0 else lo[0]-h,hi[0]+h,h)])
            dense=resample(np.vstack([B,B[:1]]),nb*4); G=G[inside(B,G)]; G=G[cKDTree(dense).query(G)[0]>h*.62]; Q=np.vstack([B,G])
            for _ in range(6): # relax the inner points
                T=Delaunay(Q).simplices; c=Q[T].mean(1); T=T[inside(B,c)]; L=lap(len(Q),edges(T)); Q2=L@Q; Q[nb:]=.5*Q[nb:]+.5*Q2[nb:]
            T=Delaunay(Q).simplices; c=Q[T].mean(1); T=T[inside(B,c)]; ar=cr2(Q[T[:,1]]-Q[T[:,0]],Q[T[:,2]]-Q[T[:,0]]); T[ar<0]=T[ar<0][:,::-1]; T=T[abs(ar)>h*h*.01]; T=T[:,::-1] if p.flip else T
            UV.append(Q);F.append(T+off);PF+= [pi]*len(T);pid+=[pi]*len(Q); s.rng[p.name]=(off,off+len(Q),nb); off+=len(Q)
        s.uv=np.vstack(UV); s.F0=np.vstack(F); s.fp=np.array(PF); s.pid=np.array(pid); s.names=[p.name for p in panels]
        par=np.arange(off)
        def find(i):
            while par[i]!=i: par[i]=par[par[i]]; i=par[i]
            return i
        s.seamv=[]
        for a,ea,b,eb,rev in seams:
            A=s.bd[a,ea]; Bq=s.bd[b,eb]; Bq=Bq[::-1] if rev else Bq
            for i,j in zip(A,Bq): par[find(i)]=find(j)
        r=np.array([find(i) for i in range(off)]); u,s.g=np.unique(r,return_inverse=True); s.n=len(u); s.F=s.g[s.F0]; s.cnt=np.bincount(s.g)
        print('Q cloth',{n:s.rng[n][1]-s.rng[n][0] for n in s.names},'points',s.n,'tris',len(s.F))
    def init(s,f):
        P=np.array([f(s.names[p],u) for p,u in zip(s.pid,s.uv)]); X=np.zeros((s.n,3)); np.add.at(X,s.g,P); s.x=X/s.cnt[:,None]; s.v=np.zeros_like(s.x); return s.x
    def physics(s,rho=.22,kw=260,kf=260,ks=14,B=3e-5,press=.25,seamB=3.0):
        u=s.uv[s.F0]; a=u[:,1]-u[:,0]; b=u[:,2]-u[:,0]; D=np.stack([a,b],2); s.area=np.abs(np.linalg.det(D))/2; s.Di=np.linalg.inv(D).reshape(-1,4); m=np.zeros(s.n)
        for k in range(3): np.add.at(m,s.F[:,k],s.area*rho/3)
        s.m=m; s.w=1/m; s.ks=np.tile(np.array([kf,kw,ks],float),(len(s.F),1)); s.press=press
        # bending: pairs of triangles over each edge, flat in the pattern
        d={}; bi=[];bk=[];bs=[]
        for t,f in enumerate(s.F):
            for k in range(3):
                e=(f[k],f[(k+1)%3]); d.setdefault((min(e),max(e)),[]).append((t,k))
        L=lambda t,i,j:np.linalg.norm(s.uv[s.F0[t][i]]-s.uv[s.F0[t][j]])
        def cots(t,k): # cot at edge ends i,j of the triangle t, edge k->k+1
            i,j,o=k,(k+1)%3,(k+2)%3; P=s.uv[s.F0[t]]; c=lambda a,b_,c_:((P[b_]-P[a])@(P[c_]-P[a]))/(abs(cr2(P[b_]-P[a],P[c_]-P[a]))+1e-12); return c(i,j,o),c(j,i,o),s.F[t][i],s.F[t][j],s.F[t][o]
        for (i,j),q in d.items():
            if len(q)!=2: continue
            c1i,c1j,a,b_,o1=cots(*q[0]); c2i,c2j,a2,b2,o2=cots(*q[1]); 
            if a!=i: c1i,c1j=c1j,c1i
            if a2!=i: c2i,c2j=c2j,c2i
            K=[c1j+c2j,c1i+c2i,-(c1i+c1j),-(c2i+c2j)]; A=s.area[q[0][0]]+s.area[q[1][0]]; sm=s.fp[q[0][0]]!=s.fp[q[1][0]]
            bi.append((i,j,o1,o2)); bk.append(K); bs.append((math.sqrt(3/A),B*(seamB if sm else 1),0))
        r=np.random.default_rng(1).permutation(len(bi)); s.bi=np.array(bi)[r]; s.bk=np.array(bk)[r]; s.bs=np.array(bs)[r]
        s.E=edges(s.F); r=np.random.default_rng(2).permutation(len(s.F)); s.perm=r
        A=coo_matrix((np.ones(len(s.E)*2),(np.r_[s.E[:,0],s.E[:,1]],np.r_[s.E[:,1],s.E[:,0]])),shape=(s.n,s.n)).tocsr(); A3=((A+A@A)@(A+diags(np.ones(s.n)))).tocsr(); A3.sort_indices(); s.ex=(A3.indptr,A3.indices)
        s.pins={}; s.springs=[]; s.thick=np.full(s.n,.003); s.E3=A
    def run(s,frames,cols,rself=.0055,mu=.35,g=9.8,damp=2.,nsub=16,fps=60,quiet=False):
        """cols(k) -> (V0,V1,N,F) of the collider at frame k"""
        r=s.perm
        class P(ctypes.Structure): _fields_=[('n',ctypes.c_int),('x',dp),('v',dp),('w',dp),('m',ctypes.c_int),('tri',ip),('Di',dp),('area',dp),('ks',dp),('nb',ctypes.c_int),('bi',ip),('bk',dp),('bs',dp),('np',ctypes.c_int),('pi',ip),('pt',dp),('pk',dp),('ns',ctypes.c_int),('si',ip),('sr',dp),('sk',dp),('cnv',ctypes.c_int),('cv0',dp),('cv1',dp),('cn',dp),('cnf',ctypes.c_int),('cf',ip),('thick',dp),('mu',ctypes.c_double),('rself',ctypes.c_double),('ex0',ip),('ex1',ip),('grav',ctypes.c_double),('damp',ctypes.c_double),('h',ctypes.c_double),('nsub',ctypes.c_int),('press',ctypes.c_double),('lift',dp),('vg',ip),('fg',ip)]
        x=ca(s.x).copy(); v=ca(s.v).copy(); w=ca(s.w); tri=ca(s.F[r],np.int32); Di=ca(s.Di[r]); ar=ca(s.area[r]); ks=ca(s.ks[r]); bi=ca(s.bi,np.int32); bk=ca(s.bk); bs=ca(s.bs); e0=ca(s.ex[0],np.int32); e1=ca(s.ex[1],np.int32); th=ca(s.thick)
        pi=ca(list(s.pins.keys()) or [0],np.int32); 
        si=ca([q[:2] for q in s.springs] or [(0,0)],np.int32); sr=ca([q[2] for q in s.springs] or [0]); sk=ca([q[3] for q in s.springs] or [0])
        vg,fg=(ca(q,np.int32) if q is not None else None for q in(getattr(s,'vg',None),getattr(s,'fg',None)))
        for k in range(frames):
            pt=ca([(q[0](k) if callable(q[0]) else q[0]) for q in s.pins.values()] or [(0,0,0)]); pk=ca([q[1] for q in s.pins.values()] or [0]); V0,V1,N,F=cols(k); V0,V1,N,F=ca(V0),ca(V1),ca(N),ca(F,np.int32)
            p=P(s.n,fd(x),fd(v),fd(w),len(tri),fi(tri),fd(Di),fd(ar),fd(ks),len(bi),fi(bi),fd(bk),fd(bs),len(s.pins),fi(pi),fd(pt),fd(pk),len(s.springs),fi(si),fd(sr),fd(sk),len(V0),fd(V0),fd(V1),fd(N),len(F),fi(F),fd(th),mu,rself,fi(e0),fi(e1),g(k) if callable(g) else g,damp(k) if callable(damp) else damp,1/fps/nsub,nsub,s.press,None,fi(vg) if vg is not None else None,fi(fg) if fg is not None else None); lib.frame(ctypes.byref(p))
        s.x,s.v=x,v
        if not quiet:
            a=x[s.F]; f=np.stack([a[:,1]-a[:,0],a[:,2]-a[:,0]],2)@s.Di.reshape(-1,2,2); l=np.linalg.norm(f,axis=1); print('Q sim',frames,'speed mm/s %.1f'%(np.median(np.linalg.norm(v,axis=1))*1000),'stretch u %.3f..%.3f v %.3f..%.3f'%(*np.percentile(l[:,0],[2,98]),*np.percentile(l[:,1],[2,98])),'nan',np.isnan(x).sum())
    def ids(s,panel,edge): return s.g[s.bd[panel,edge]]
    # ---- pattern space -> cloth
    def surf(s,x=None,smooth=0):
        x=s.x if x is None else x
        if smooth: A=lap(s.n,s.E); x=x.copy(); [x.__setitem__(slice(None),.5*x+.5*(A@x)) for _ in range(smooth)]
        s.X=x; s.N=vnormals(x,s.F); return x
    def at(s,panel,q,off=0.):
        """points q (pattern metres) of a panel -> 3D, lifted by off along the normal; works a little outside of the edge too"""
        q=np.atleast_2d(np.asarray(q,float)); ft=np.where(s.fp==s.names.index(panel))[0]; T=s.uv[s.F0[ft]]; c=T.mean(1); kd=cKDTree(c); _,j=kd.query(q,14); best=np.full(len(q),-9.); bb=np.zeros((len(q),3)); bf=np.zeros(len(q),int)
        for k in range(j.shape[1]):
            f=ft[j[:,k]]; D=s.Di[f].reshape(-1,2,2); d=q-s.uv[s.F0[f,0]]; l=np.einsum('nij,nj->ni',D,d); b=np.stack([1-l.sum(1),l[:,0],l[:,1]],1); m=b.min(1); u=m>best; best[u]=m[u]; bb[u]=b[u]; bf[u]=f[u]
        G=s.F[bf]; P=(s.X[G]*bb[...,None]).sum(1); cb=np.clip(bb,0,None); cb/=cb.sum(1,keepdims=True); N=unit((s.N[G]*cb[...,None]).sum(1)); return P+N*np.broadcast_to(np.asarray(off,float).reshape(-1,1) if np.ndim(off) else off,(len(q),1)),N
class Mesh:
    def __init__(s): s.V=[];s.F=[];s.U=[];s.M=[];s.mats=[];s.n=0;s.part=[];s.C=[];s.nc=0
    def mat(s,m): 
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,V,F,U,m,part='',sharp=False):
        """V n,3; F list of 3/4 index rows; U one uv for each corner (m,k,2) or for each point (n,2)"""
        V=np.asarray(V,float); F=np.asarray(F,int); U=np.asarray(U,float); 
        if U.ndim==2: U=U[F]
        if F.shape[1]==3: F=np.c_[F,-np.ones(len(F),int)]; U=np.concatenate([U,U[:,:1]*0],1)
        s.V.append(V); s.F.append(np.where(F>=0,F+s.n,-1)); s.U.append(U); s.M+= [s.mat(m)]*len(F); s.C+= [s.nc]*len(F); s.nc+=1; s.part+= [part]*len(V); s.n+=len(V); return s.n-len(V)
    def grid(s,P,U,m,part='',closed=False,flip=False):
        """P (a,b,3) grid, U (a,b,2)"""
        a,b=P.shape[:2]; i=np.arange(a if closed else a-1); j=np.arange(b-1); I,J=np.meshgrid(i,j,indexing='ij'); id=lambda x,y:(x%a)*b+y; F=np.stack([id(I,J),id(I+1,J),id(I+1,J+1),id(I,J+1)],-1).reshape(-1,4); uu=np.asarray(U,float)
        if closed and uu.shape[0]==a: raise ValueError('closed grid needs a+1 uv rows')
        g=lambda x,y:uu[x,y]; Uc=np.stack([g(I,J),g(I+1,J),g(I+1,J+1),g(I,J+1)],-2).reshape(-1,4,2)
        if flip: F=F[:,::-1]; Uc=Uc[:,::-1]
        return s.add(P.reshape(-1,3),F,Uc,m,part)
    def done(s): return dict(V=np.vstack(s.V),F=np.vstack(s.F),U=np.vstack(s.U),M=np.array(s.M),mats=np.array(s.mats),part=np.array(s.part),comp=np.array(s.C))
def tris(F): F=np.asarray(F); q=F[F[:,3]>=0]; return np.vstack([F[:,:3],q[:,[0,2,3]]])
def tube(m,path,r,mat,part='',k=6,close=True,uvs=1.0,flat=1.0,up=None):
    """round cord along a path"""
    p=np.asarray(path,float); n=len(p); r=np.broadcast_to(r,(n,)); T=unit(np.gradient(p,axis=0)); u=np.array(up if up is not None else (0,0,1.)); a=np.zeros((n,3)); a[0]=unit(np.cross(T[0],u if abs(T[0]@unit(u))<.95 else np.array([1.,0,0])))
    for i in range(1,n): q=a[i-1]-T[i]*(a[i-1]@T[i]); a[i]=unit(q)
    b=np.cross(T,a); an=2*np.pi*np.arange(k+1)/k; P=p[:,None]+r[:,None,None]*(np.cos(an)[None,:,None]*a[:,None]+flat*np.sin(an)[None,:,None]*b[:,None]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    U=np.stack(np.broadcast_arrays(s[:,None],an[None]*r.mean()),-1); m.grid(P,U*uvs,mat,part,flip=True)
    if close:
        for e,fl in((0,False),(n-1,True)): c=P[e,:k]; F=[(0,i,i+1) for i in range(1,k-1)]; F=[f[::-1] if fl else f for f in F]; m.add(c,F,np.zeros((k,2)),mat,part)

def orient(d,b,t=None,X=None):
    """turn every patch so that its front looks to the free side (mean free way of short rays to cloth and skin)"""
    X=d['R'] if X is None else X; F=d['F']; P=b.V if t is None else b.posed(t); T=tris(F); rng=np.random.default_rng(3)
    pts=np.vstack([X[T].mean(1),P[b.F].mean(1)]); kd=cKDTree(pts); q=F[:,3]>=0; n=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); n=unit(n); c=np.where(q[:,None],X[np.where(F>=0,F,0)].mean(1),X[F[:,:3]].mean(1)); fl=0; F=F.copy(); U=d['U'].copy()
    for k in range(d['comp'].max()+1):
        f=np.where(d['comp']==k)[0]; s=rng.choice(f,min(len(f),150),False); g=[]
        for sg in(1,-1): dd=[kd.query(c[s]+n[s]*sg*r)[0]/r for r in(.004,.008,.016,.03)]; g.append(np.clip(np.array(dd),0,1.2).mean())
        if g[1]>g[0]*1.02:
            fl+=1; a=f[q[f]]; F[a]=F[a][:,::-1]; U[a]=U[a][:,::-1]; a=f[~q[f]]; F[a,:3]=F[a,:3][:,::-1]; U[a,:3]=U[a,:3][:,::-1]
    print('Q patches turned',fl,'of',d['comp'].max()+1); d['F'],d['U']=F,U; return d
