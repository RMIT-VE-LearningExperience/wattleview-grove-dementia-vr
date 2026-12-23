"""blouse.py: a clean new collar and blouse front for Maria. Blender -b --factory-startup -P blouse.py -- IN.blend OUT.blend [key=val]
The stand height and radius come from the old collar, evened out. The fall is laid down on the cardigan step by step."""
import bpy,sys,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
A=sys.argv[sys.argv.index('--')+1:]; opt=dict(a.split('=') for a in A[2:]); g=lambda k,d: float(opt.get(k,d))
bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
old,card,body,head=O['Blouse'],O['Maria_Cardigan'],O['Body'],O['FaceHead']; arm=old.find_armature()
def data(o,ok=None): 
    return [o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons if ok is None or ok(o.data.materials[p.material_index].name)]
def tree(L):
    V=[];F=[]
    for v,f in L: n=len(V); V+=v; F+=[tuple(i+n for i in q) for q in f]
    return BVHTree.FromPolygons(V,F)
Dsk=[data(body),data(head,lambda n:'Skin_Head_UI_LOD0' in n)]; Tsk=tree(Dsk); Dc=data(card); Tc=tree([Dc]); Tall=tree(Dsk+[Dc])
# old collar: top line by angle round the neck (0 = back)
m=old.data; ci={v for p in m.polygons if m.materials[p.material_index].name=='M_collar' for v in p.vertices}; C=np.array([old.matrix_world@m.vertices[v].co for v in ci])
cen=np.array([np.mean([C[:,0].min(),C[:,0].max()]),C[:,1].mean()]); top=C[C[:,2]>np.percentile(C[:,2],5)]
def ang(p): return math.atan2(p[0]-cen[0],p[1]-cen[1])
nb=48; T=[]; 
for k in range(nb):
    a=-math.pi+2*math.pi*(k+.5)/nb; s=[p for p in C if abs((ang(p)-a+math.pi)%(2*math.pi)-math.pi)<.12]
    if len(s)<4: T.append(None); continue
    s=np.array(s); z=np.percentile(s[:,2],97); q=s[s[:,2]>z-.006]; T.append((a,np.median(np.hypot(q[:,0]-cen[0],q[:,1]-cen[1])),z))
T=np.array([t for t in T if t]); print('Q centre',cen.round(3),'top',[(round(math.degrees(a)),round(r,3),round(z,3)) for a,r,z in T[::3]])
# even curves: r and z as low harmonics of the angle, symmetric left and right
X=np.stack([np.cos(k*T[:,0]) for k in range(4)],1); cr=np.linalg.lstsq(X,T[:,1],rcond=None)[0]; czz=np.linalg.lstsq(X,T[:,2],rcond=None)[0]; f=lambda c,a: sum(c[k]*math.cos(k*a) for k in range(4))
ns=96; ae=math.radians(g('end',172)); cols=[]; sh=g('stand',.024); down=np.array([0,0,-1.0])
def push(p,tr,off):
    co,n,i,d=tr.find_nearest(Vector(p),.06)
    if co is None: return p
    n=np.array(n); s=(p-np.array(co))@n
    return p+n*(off-s) if s<off and s>-.03 else p
for k in range(ns+1):
    s=-1+2*k/ns; a=s*ae; R=f(cr,a)+g('rad',.0); z=f(czz,a)+g('dz',0); rd=np.array([math.sin(a),math.cos(a),0]); c0=np.array([cen[0],cen[1],0]); u=abs(s)
    tp=c0+rd*R; tp[2]=z; 
    # stand must stay off the neck
    q=push(tp,Tsk,.005); tp=np.array([q[0],q[1],z]); bs=tp-rd*.002; bs[2]=z-sh; q=push(bs,Tsk,.004); bs=np.array([q[0],q[1],z-sh])
    col=[bs,bs*.5+tp*.5,tp-np.array([0,0,.003]),tp+rd*.0015+np.array([0,0,.0008]),tp+rd*.0042]
    sm=max(0,min(1,(u-.62)/.38)); sm=sm*sm*(3-2*sm); Ln=g('fall',.046)+g('point',.030)*sm
    ao=a*(1-.10*sm)-np.sign(a)*.10*sm; ro=np.array([math.sin(ao),math.cos(ao),0]); p=col[-1].copy(); st=Ln/14; d=ro*.8+down*.6
    for j in range(14):
        dd=d*.55+(ro*.45+down*.95)*.45; dd/=np.linalg.norm(dd); q=p+dd*st; q=push(q,Tall,g('off',.0042)); d=(q-p); L=np.linalg.norm(d); d/=max(L,1e-9); q=p+d*st; q=push(q,Tall,.0036); p=q; col.append(q)
    cols.append(col)
G=np.array(cols); nr=G.shape[1]
for _ in range(14): G[1:-1,:5]=.5*G[1:-1,:5]+.25*G[2:,:5]+.25*G[:-2,:5]
for e_,n_ in((0,1),(-1,-2)): G[e_,:5]=G[n_,:5]+(G[n_,:5]-G[n_+(1 if e_==0 else -1),:5])
for it in range(26):   # even out, keep ends and stand
    H=G.copy(); H[1:-1,5:]=.5*G[1:-1,5:]+.25*G[2:,5:]+.25*G[:-2,5:]; H2=H.copy(); H2[:,5:-1]=.6*H[:,5:-1]+.2*H[:,6:]+.2*H[:,4:-2]; G=H2
    for i in range(G.shape[0]):
        for j in range(5,nr): G[i,j]=push(G[i,j],Tall,.0034)
# both leaves the same: mean with the mirror image, then clear of skin and knit again
def mirror(G): M=G[::-1].copy(); M[...,0]=2*cen[0]-M[...,0]; return M
if g('sym',1):
    G=.5*(G+mirror(G))
    for it in range(12):
        H=G.copy(); H[1:-1,5:]=.5*G[1:-1,5:]+.25*G[2:,5:]+.25*G[:-2,5:]; H[:,5:-1]=.6*H[:,5:-1]+.2*H[:,6:]+.2*H[:,4:-2]; G=H
        for i in range(G.shape[0]):
            for j in range(5,nr):
                q=push(G[i,j],Tall,.0046); G[i,j,2]=q[2]*.3+G[i,j,2]*.7; G[i,j,0]=q[0]*.3+G[i,j,0]*.7; G[i,j,1]=q[1]
if g('even',1):   # no lumps: smooth the fall strongly, then lift it by a wide smooth field until it is clear
    for it in range(int(g('sm',18))):
        H=G.copy(); H[1:-1,5:]=.4*G[1:-1,5:]+.3*G[2:,5:]+.3*G[:-2,5:]; H[0,5:]=G[0,5:]; H[-1,5:]=G[-1,5:]; H[:,6:-1]=.6*H[:,6:-1]+.2*H[:,7:]+.2*H[:,5:-2]; G=H
    for it in range(5):
        dn=np.gradient(G,axis=0); dr=np.gradient(G,axis=1); N=np.cross(dn,dr); N/=np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]; N=N if N[ns//2,12,2]>0 else -N; L=np.zeros(G.shape[:2])
        for i in range(G.shape[0]):
            for j in range(5,nr):
                co,n,_,d=Tall.find_nearest(Vector(G[i,j]),.06)
                if co is not None:
                    q=(G[i,j]-np.array(co))@np.array(n)
                    if q<.0030 and q>-.03: L[i,j]=.0030-q
        L=np.maximum(L,L[::-1])
        for _ in range(int(g('dil',1))): Z=np.pad(L,1,mode='edge'); L=np.max([Z[1:-1,1:-1],Z[2:,1:-1],Z[:-2,1:-1],Z[1:-1,2:],Z[1:-1,:-2]],0)
        for _ in range(int(g('gs',8))): Z=np.pad(L,1,mode='edge'); L=.4*Z[1:-1,1:-1]+.15*(Z[2:,1:-1]+Z[:-2,1:-1]+Z[1:-1,2:]+Z[1:-1,:-2])
        L[:,:5]=0; L[:,5]*=.4; L[:,6]*=.7; G=G+N*L[...,None]
    G=.5*(G+mirror(G)); print('Q collar lift left max mm',(L.max()*1000).round(2))
print('Q leaf tips',G[0,-1].round(3),G[-1,-1].round(3),'centre x',cen[0].round(4))
VV=[];FF=[];UU=[];MM=[]
def grid(G,mat,flip=False,thick=.0013):
    n,r=G.shape[:2]; dn=np.gradient(G,axis=0); dr=np.gradient(G,axis=1); N=np.cross(dn,dr); N/=np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]; N=-N if flip else N
    b=len(VV); idx=lambda l,i,j: b+l*n*r+i*r+j
    for l in(0,1):
        for i in range(n):
            for j in range(r): VV.append(tuple(G[i,j]+N[i,j]*(thick if l==0 else 0)))
    U=np.zeros((n,r,2)); U[1:,:,0]=np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))[:,None]; U[:,1:,1]=np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),axis=1)
    def add(q,u,want):
        p=[np.array(VV[x]) for x in q]; nn=np.cross(p[2]-p[0],p[3]-p[1])
        if nn@want<0: q=q[::-1]; u=u[::-1]
        FF.append(q); UU.append([tuple(x) for x in u]); MM.append(mat)
    for i in range(n-1):
        for j in range(r-1):
            u=[U[i,j],U[i+1,j],U[i+1,j+1],U[i,j+1]]
            for l,sg in((0,1),(1,-1)): add([idx(l,i,j),idx(l,i+1,j),idx(l,i+1,j+1),idx(l,i,j+1)],u,N[i,j]*sg)
    for i in range(n-1):
        for j,w in((0,-1),(r-1,1)): add([idx(0,i,j),idx(0,i+1,j),idx(1,i+1,j),idx(1,i,j)],[U[i,j],U[i+1,j],U[i+1,j]+(0,.001),U[i,j]+(0,.001)],dr[i,j]*w)
    for j in range(r-1):
        for i,w in((0,-1),(n-1,1)): add([idx(0,i,j),idx(0,i,j+1),idx(1,i,j+1),idx(1,i,j)],[U[i,j],U[i,j+1],U[i,j+1]+(.001,0),U[i,j]+(.001,0)],dn[i,j]*w)
# direction test: the outer side of the fall looks away from the skin
i,j=ns//2,12; dn=G[i+1,j]-G[i-1,j]; dr=G[i,j+1]-G[i,j-1]; n_=np.cross(dn,dr); flip=n_[2]<0; grid(G,1,flip,.0016)
# --- blouse front: two halves from the stand down to z 1.02
def yf(x,z):
    h=Tsk.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0]; return h.y if h else -.03
_cv={}
def yb(x,z):   # cloth spans the hollow: convex line across the bust at each height
    k=round(z/.004)
    if k not in _cv:
        xs=np.linspace(-.12,.12,49); ys=np.array([yf(a,k*.004) for a in xs]); H=[]
        for p in zip(xs,ys):
            while len(H)>1 and (H[-1][0]-H[-2][0])*(p[1]-H[-2][1])-(H[-1][1]-H[-2][1])*(p[0]-H[-2][0])<=0: H.pop()
            H.append(p)
        _cv[k]=np.array(H)
    h=_cv[k]; return min(yf(x,z),float(np.interp(x,h[:,0],h[:,1])))
def tcard(x,z):
    h=Tc.ray_cast(Vector((x,-.6,z)),Vector((0,1,0)))[0]; return h.y if h and h.y<yf(x,z)+.015 else None
nz=44; nx=26; zb=.975; zend=G[0,0,2]; cx=cen[0]*0
def half(sgn,lap,lift):
    B=np.zeros((nx,nz,3)); ks=[(ns-int(round(i*ns*.24/(nx-1)))) if sgn>0 else int(round(i*ns*.24/(nx-1))) for i in range(nx)]
    for i,k in enumerate(ks):
        t0=G[k,0]
        for j in range(nz):
            t=j/(nz-1); z=t0[2]*(1-t)+zb*t; tz=max(0,min(1,(zend-z)/.045)); edge=sgn*.0+ (G[ks[0],0][0])*(1-tz)-sgn*lap*tz
            w=i/(nx-1); x=edge+(t0[0]+sgn*.045*t-edge)*w if i else edge
            B[i,j]=(x,0,z); y=yb(x,z)-.006-lift; B[i,j,1]=t0[1] if j==0 else y
    Y=B[:,:,1]
    for _ in range(30): Y[1:-1,1:-1]=np.minimum(Y[1:-1,1:-1],0)*.4+.15*(Y[2:,1:-1]+Y[:-2,1:-1]+Y[1:-1,2:]+Y[1:-1,:-2]); Y[0,1:-1]=.5*Y[0,1:-1]+.25*(Y[0,2:]+Y[0,:-2]); Y[-1,1:-1]=.5*Y[-1,1:-1]+.25*(Y[-1,2:]+Y[-1,:-2])
    for i in range(nx):
        for j in range(1,nz):
            x,_,z=B[i,j]; Y[i,j]=min(Y[i,j],yb(x,z)-.0035-lift); c=tcard(x,z)
            if c is not None:
                Y[i,j]=max(Y[i,j],c+.0030)   # behind the knit; near the open V it also stays in front of the skin
                if tcard(x-.012,z) is None or tcard(x+.012,z) is None or tcard(x,z+.012) is None: Y[i,j]=min(Y[i,j],yf(x,z)-.0018)
                else: Y[i,j]=max(Y[i,j],c+.0085)
    f0=len(FF); grid(B,0,(np.cross(B[2,20]-B[1,20],B[1,21]-B[1,20])[1]>0),.0010)
    # cut away what stays under the knit, 2 cm in from its edge
    hid={}
    def hidden(v):
        if v not in hid:
            x,_,z=VV[v]; hid[v]=all(tcard(x+a,z+b) is not None for a in(-.02,0,.02) for b in(-.02,0,.02,.05))
        return hid[v]
    keep=[k for k in range(f0,len(FF)) if not all(hidden(v) for v in FF[k])]
    FF[f0:]=[FF[k] for k in keep]; UU[f0:]=[UU[k] for k in keep]; MM[f0:]=[MM[k] for k in keep]
    return B
half(-1,.013,0.0); BL=half(1,.013,.0020)
# yoke: the shoulder part of the blouse, from the stand out under the knit, so that no skin shows below the collar
if g('yoke',1):
    ks=[k for k in range(ns+1) if abs(-1+2*k/ns)<.90]; Y=[]
    for k in ks:
        a=(-1+2*k/ns)*ae; ro=np.array([math.sin(a),math.cos(a),0]); p=G[k,0]+np.array([0,0,.002]); row=[p.copy()]; d=ro*.7+down*.7
        for j in range(12):
            q=p+d*.0055; co,n,_,ds=Tsk.find_nearest(Vector(q),.08); q=np.array(co)+np.array(n)*.0022 if co is not None else q
            d=q-p; L=np.linalg.norm(d); d=d/max(L,1e-9)*.7+ro*.3; d/=np.linalg.norm(d); p=q; row.append(q)
        Y.append(row)
    Y=np.array(Y)
    for _ in range(6): Y[1:-1,1:]=.5*Y[1:-1,1:]+.25*Y[2:,1:]+.25*Y[:-2,1:]
    for i in range(Y.shape[0]):
        for j in range(1,Y.shape[1]):
            Y[i,j]=push(Y[i,j],Tsk,.0020); co,n,_,ds=Tc.find_nearest(Vector(Y[i,j]),.02)
            if co is not None and (Y[i,j]-np.array(co))@np.array(n)>-.0012 and ds<.012: Y[i,j]=np.array(co)-np.array(n)*.0012
    i=len(ks)//2; nn=np.cross(Y[i+1,6]-Y[i-1,6],Y[i,7]-Y[i,5]); grid(Y,0,nn[2]<0,.0008)
# buttons of the blouse
rp=[(0,.0016),(.0028,.0016),(.0040,.0024),(.0050,.0021),(.0054,.0010),(.0050,.0)]; sg=16
for z in np.arange(zend-.055,1.05,-.052):
    x=0.0; d=np.argmin(np.abs(BL[:,:,2]-z)+np.abs(BL[:,:,0]-x)); p=BL.reshape(-1,3)[d]; o_=np.array([0,p[1]-.0012,z]); nn=np.array([0,-.93,.36]); ux=np.array([1.0,0,0]); uy=np.cross(nn,ux); b=len(VV)
    for r,h in rp:
        for a in range(sg): t=2*math.pi*a/sg; VV.append(tuple(o_+ux*r*math.cos(t)+uy*r*math.sin(t)+nn*h))
    for r in range(len(rp)-1):
        for a in range(sg):
            q=[b+r*sg+a,b+(r+1)*sg+a,b+(r+1)*sg+(a+1)%sg,b+r*sg+(a+1)%sg]; P=[np.array(VV[v]) for v in q]; w=np.cross(P[1]-P[0],P[2]-P[1]); q=q if w@nn>=0 else q[::-1]; FF.append(q); UU.append([(.5,.5)]*4); MM.append(2)
us=sorted({v for q in FF for v in q}); mp={v:i for i,v in enumerate(us)}; VV=[VV[v] for v in us]; FF=[tuple(mp[v] for v in q) for q in FF]
fm=bpy.data.meshes.new('Maria_Blouse'); fm.from_pydata(VV,[],FF); fo=O.new('Maria_Blouse',fm); S.collection.objects.link(fo)
for n in('M_blouse','M_collar','M_btn_b'): fm.materials.append(bpy.data.materials[n])
ul=fm.uv_layers.new(name='UVMap').data
for p,u,mm in zip(fm.polygons,UU,MM):
    p.material_index=mm; p.use_smooth=True
    for l,x in zip(p.loop_indices,u): ul[l].uv=x
# weights: from the cardigan where it is near (they move together), else from the old blouse
from mathutils.kdtree import KDTree
src=[(card,data(card)[0]),(old,data(old)[0])]; kds=[]
for o,V in src:
    kd=KDTree(len(V)); [kd.insert(v,i) for i,v in enumerate(V)]; kd.balance(); kds.append((o,kd,[x.name for x in o.vertex_groups]))
W=[]
for v in VV:
    d=defaultdict(float)
    for (o,kd,nm),base in zip(kds,(.6,1.0)):
        for co,i,ds in kd.find_n(Vector(v),6):
            w=base/(ds+.004)**2
            for x in o.data.vertices[i].groups: d[nm[x.group]]+=w*x.weight
    s=sum(d.values()); W.append({k:x/s for k,x in d.items()})
gs={n:fo.vertex_groups.new(name=n) for n in sorted({k for w in W for k in w})}
for i,w in enumerate(W):
    it=sorted(w.items(),key=lambda x:-x[1])[:4]; s=sum(x for _,x in it)
    for k,x in it: gs[k].add([i],x/s,'REPLACE')
fo.modifiers.new('Armature','ARMATURE').object=arm; fo.parent=arm; fo.matrix_parent_inverse=arm.matrix_world.inverted(); O.remove(old)
print('Q blouse verts',len(VV),'tris',sum(len(q)-2 for q in FF)); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
