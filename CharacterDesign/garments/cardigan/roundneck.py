"""roundneck.py: a plain round-neck top under the cardigan, in place of the blouse with a collar. Blender -b --factory-startup -P roundneck.py -- IN.blend OUT.blend [key=val]
The neck line is where a tilted plane cuts the neck. The cloth walks from there down over the skin, spans the hollows, and stays under the knit."""
import bpy,sys,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from collections import defaultdict
A=sys.argv[sys.argv.index('--')+1:]; opt=dict(a.split('=') for a in A[2:]); g=lambda k,d: float(opt.get(k,d))
bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; S=bpy.context.scene
old,card,body,head=O['Maria_Blouse'],O['Maria_Cardigan'],O['Body'],O['FaceHead']; arm=old.find_armature()
def data(o,ok=None): return [o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons if ok is None or ok(o.data.materials[p.material_index].name)]
def tree(L):
    V=[];F=[]
    for v,f in L: n=len(V); V+=v; F+=[tuple(i+n for i in q) for q in f]
    return BVHTree.FromPolygons(V,F)
# the old collar hid dents in the knit neckband: make the band an even ring, and take the knit beside it along
def evenband():
    me=card.data; nb=defaultdict(set)
    for e in me.edges: a,b=e.vertices; nb[a].add(b); nb[b].add(a)
    seen=set(); comp=[]
    for v0 in range(len(me.vertices)):
        if v0 in seen: continue
        st=[v0]; seen.add(v0); c=[]
        while st:
            a=st.pop(); c.append(a)
            for b in nb[a]:
                if b not in seen: seen.add(b); st.append(b)
        comp.append(sorted(c))
    M=card.matrix_world; V=np.array([(M@v.co)[:] for v in me.vertices]); band=[c for c in comp if len(c)==1350 and c[-1]-c[0]==1349]; print('Q band parts',len(band),sorted(map(len,comp))[-5:])
    c=np.array(band[0]); B=V[c].reshape(150,9,3); B0=B.copy()
    for _ in range(int(g('nbs',22))): B=.5*B+.25*np.roll(B,1,0)+.25*np.roll(B,-1,0)
    m=B[...,0].mean(); B=.5*(B+(B[(-np.arange(150))%150] if 0 else B)); D=(B-B0).reshape(-1,3); print('Q band moved max mm',(np.linalg.norm(D,axis=1).max()*1000).round(1))
    kd=KDTree(len(c)); [kd.insert(p,i) for i,p in enumerate(V[c])]; kd.balance(); W=V.copy(); W[c]=B.reshape(-1,3)
    for i in sorted(set(range(len(V)))-set(c.tolist())):
        L=kd.find_n(V[i],12); d=L[0][2]
        if d<.05: w=np.array([1/(x[2]+.003)**2 for x in L]); W[i]=V[i]+(w[:,None]*D[[x[1] for x in L]]).sum(0)/w.sum()*(1-d/.05)**.7
    ix=[i for i in range(len(V)) if np.linalg.norm(V[i]-V[c].mean(0))<.28 and V[i][2]>1.12]; ck=KDTree(len(ix)); [ck.insert(W[i],a) for a,i in enumerate(ix)]; ck.balance(); NB=[[x[1] for x in ck.find_n(W[i],10)] for i in ix]
    for rnd in range(4):   # lift the knit off the skin by a smooth amount
        lf=np.zeros((len(ix),3))
        for a,i in enumerate(ix):
            co,n,_,d=Tsk.find_nearest(Vector(W[i]),.05)
            if co is not None:
                n=np.array(n); q=(W[i]-np.array(co))@n
                if q<.0062 and q>-.03: lf[a]=n*(.0062-q)
        if rnd==0: print('Q knit lifted',(np.linalg.norm(lf,axis=1)>0).sum(),'max mm',(np.linalg.norm(lf,axis=1).max()*1000).round(1))
        for _ in range(2): lf=np.where((np.linalg.norm(lf,axis=1)>np.linalg.norm(lf[NB].mean(1),axis=1))[:,None],lf,lf[NB].mean(1))
        W[ix]+=lf
    I=M.inverted()
    for v,p in zip(me.vertices,W): v.co=I@Vector(p)
    me.update()
Tsk=tree([data(body),data(head,lambda n:'Skin_Head_UI_LOD0' in n)]) 
evenband(); Dc=data(card); Tc=BVHTree.FromPolygons(*Dc)
J={b:np.array(arm.matrix_world@arm.data.bones[b].head_local) for b in('neck_01','neck_02','spine_05','clavicle_l')}; print('Q joints',{k:v.round(3).tolist() for k,v in J.items()})
def skin_y(x,z,s):   # s -1 front, +1 back
    h=Tsk.ray_cast(Vector((x,s*.6,z)),Vector((0,-s,0)))[0]; return h.y if h else None
# plane through a front point (under the pit of the neck) and a back point (base of the neck)
zf=J['neck_01'][2]+g('front',-.034); zb=J['neck_01'][2]+g('back',.006); pf=np.array([0,skin_y(0,zf,-1),zf]); pb=np.array([0,skin_y(0,zb,1),zb]); c0=(pf+pb)/2; fw=(pf-pb)/np.linalg.norm(pf-pb); print('Q front',pf.round(3),'back',pb.round(3))
ns=int(g('ns',240)); R=[]
for k in range(ns):
    a=2*math.pi*k/ns; d=-fw*math.cos(a)+np.array([math.sin(a),0,0]); d/=np.linalg.norm(d); h=Tsk.ray_cast(Vector(c0),Vector(d))[0]; R.append(np.linalg.norm(np.array(h)-c0) if h else np.nan)
R=np.array(R); R=.5*(R+np.roll(R[::-1],1)); lim=np.nanpercentile(R,97); R=np.where(np.isnan(R),lim,np.minimum(R,g('rmax',.085)))
al=2*np.pi*np.arange(ns)/ns; X=np.stack([np.cos(q*al) for q in range(4)],1); w=np.ones(ns)
for _ in range(12): cf=np.linalg.lstsq(X*w[:,None],R*w,rcond=None)[0]; e=R-X@cf; w=np.where(e>.0005,3.0,1.0)   # one even curve that touches the high points and spans the hollows
R=X@cf+.0015; print('Q ring off the skin mm',((R-np.where(np.isnan(R),0,R)).min()*1000),'fit',(e.min()*1000).round(1),(e.max()*1000).round(1))
NC=np.array([c0+R[k]*(lambda d:d/np.linalg.norm(d))(-fw*math.cos(2*math.pi*k/ns)+np.array([math.sin(2*math.pi*k/ns),0,0])) for k in range(ns)])
def near(tr,p,r=.08): return tr.find_nearest(Vector(p),r)
def push(p,off):
    co,n,_,_=near(Tsk,p); 
    if co is None: return p
    n=np.array(n); s=(p-np.array(co))@n; return p+n*(off-s) if s<off else p
def onskin(p,off):
    co,n,_,_=near(Tsk,p); return p if co is None else np.array(co)+np.array(n)*off
off=g('off',.0030); NC=np.array([push(p,.0012) for p in NC])
for _ in range(8): NC=.5*NC+.25*np.roll(NC,1,0)+.25*np.roll(NC,-1,0)
print('Q ring width',np.ptp(NC,0).round(3),'length',np.linalg.norm(NC-np.roll(NC,1,0),axis=1).sum().round(3))
st=.005; nr=int(g('rows',46)); G=np.zeros((ns,nr,3)); G[:,0]=NC
dv=NC-c0; dv/=np.linalg.norm(dv,axis=1)[:,None]; D=dv*.8+np.array([0,0,-.6]); D/=np.linalg.norm(D,axis=1)[:,None]
for j in range(1,nr):
    for i in range(ns):
        want=dv[i]*.35+np.array([0,0,-1.0])*(.65 if abs(dv[i][0])<.75 else .30); d=D[i]*.75+want*.25; q=onskin(G[i,j-1]+d/np.linalg.norm(d)*st,off); lf=max(0,1-j/9); q=q*(1-lf)+(G[i,j-1]+d/np.linalg.norm(d)*st)*lf; e=q-G[i,j-1]; L=np.linalg.norm(e); D[i]=e/max(L,1e-9); G[i,j]=G[i,j-1]+D[i]*st
    for _ in range(2): G[:,j]=.5*G[:,j]+.25*np.roll(G[:,j],1,0)+.25*np.roll(G[:,j],-1,0)
def sm(G,n,lo=1):
    for _ in range(n):
        H=.4*G+.3*np.roll(G,1,0)+.3*np.roll(G,-1,0); H[:,1:-1]=.5*H[:,1:-1]+.25*H[:,2:]+.25*H[:,:-2]; H[:,:lo]=G[:,:lo]; G=H
    return G
# the cloth hangs: hollows between the high points are bridged (smooth, then keep it off the skin)
for _ in range(int(g('span',10))):
    G=sm(G,6,2); G=np.array([[push(p,off) if j>1 else p for j,p in enumerate(c)] for c in G])
def normals(G):
    dn=np.roll(G,-1,0)-np.roll(G,1,0); dr=np.gradient(G,axis=1); N=np.cross(dn,dr); N/=np.maximum(np.linalg.norm(N,axis=2),1e-9)[...,None]
    s=np.sign(sum((N[i,3]@(np.array(near(Tsk,G[i,3])[1]))) for i in range(0,ns,6))); return N*s
# below the knit where the knit covers it
bw=int(g('band',4)); C=np.zeros((ns,nr))
for i in range(ns):
    for j in range(bw+1,nr):
        co,n,_,ds=near(Tc,G[i,j],.03)
        if co is None: continue
        s=(G[i,j]-np.array(co))@np.array(n)
        if s>-.0032 and (abs(s)>.6*ds or ds<.004): C[i,j]=s+.0032
print('Q pulled under the knit',(C>0).sum(),'max mm',(C.max()*1000).round(1))
for _ in range(3): Z=np.pad(C,((0,0),(1,1)),mode='edge'); C=np.maximum(C,.25*(np.roll(C,1,0)+np.roll(C,-1,0)+Z[:,2:]+Z[:,:-2]))
C=np.minimum(C,np.maximum(0,(np.arange(nr)-1)*.0011)[None,:]); G=G-normals(G)*np.minimum(C,.012)[...,None]
# hidden part: cut away what is more than 2.5 cm in from the edge of the knit
def cov(p):
    n=np.array(near(Tsk,p)[1] or (0,0,1)); return Tc.ray_cast(Vector(p-n*.004),Vector(n),.05)[0] is not None
K=np.array([[cov(p) for p in c] for c in G]); m=int(g('in',5)); H=K.copy()
for _ in range(m): Z=np.pad(H,((0,0),(1,1)),mode='edge'); H=H&np.roll(H,1,0)&np.roll(H,-1,0)&Z[:,2:]&Z[:,:-2]
H[:,:bw+3]=False
for i in range(ns):   # one clean border for each column
    k=np.argmax(H[i]) if H[i].any() else nr; H[i,k:]=True
N=normals(G); VV=[];FF=[];UU=[];MM=[]
s_=np.r_[0,np.cumsum(np.linalg.norm(np.roll(NC,-1,0)-NC,axis=1))]
def quad(q,u,want,mat):
    p=[np.array(VV[x]) for x in q]; nn=np.cross(p[2]-p[0],p[3]-p[1])
    if nn@want<0: q=q[::-1]; u=u[::-1]
    FF.append(tuple(q)); UU.append(u); MM.append(mat)
# cloth, outer side and a thin inner side
base=len(VV)
for i in range(ns):
    for j in range(nr): VV.append(tuple(G[i,j]))
wl=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2).mean(0))]
for i in range(ns):
    i1=(i+1)%ns
    for j in range(bw-1,nr-1):
        if H[i,j] and H[i1,j] and H[i,j+1] and H[i1,j+1]: continue
        # cloth thread goes straight down: UV from x and the run of the column in front
        P=[G[i,j],G[i1,j],G[i1,j+1],G[i,j+1]]; u=[(p[0]*1.05,p[2]*1.05) for p in P]; quad([base+i*nr+j,base+i1*nr+j,base+i1*nr+j+1,base+i*nr+j+1],u,N[i,j],0)
# neck band: a soft rounded band, 1.7 cm wide, turned in at the top
W=g('bw',.0165); prof=[(.35,-.0012),(.10,-.0010),(0,.0002),(-.02,.0012),(.04,.0022),(.18,.0027),(.5,.0029),(.82,.0026),(.95,.0014),(1.0,-.0020)]; b2=len(VV); m_=len(prof)
def at(i,t):   # point and normal at arc length t along column i
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G[i,:bw+4],axis=0),axis=1))]; f=lambda X:np.array([np.interp(max(t,0),L,X[:,a]) for a in range(3)]); p=f(G[i,:bw+4]); 
    if t<0: e=G[i,0]-G[i,1]; p=p+e/np.linalg.norm(e)*(-t)
    return p,f(N[i,:bw+4])
for i in range(ns):
    for w,l in prof[:-1]: p,n=at(i,w*W); VV.append(tuple(p+n*l))
    VV.append(tuple(G[i,bw-1]))   # the band ends on the edge of the cloth: no slit
aw=np.r_[0,np.cumsum([math.hypot((prof[j+1][0]-prof[j][0])*W,prof[j+1][1]-prof[j][1]) for j in range(m_-1)])]
for i in range(ns):
    i1=(i+1)%ns
    q_=[b2+i*m_+5,b2+i1*m_+5,b2+i1*m_+6,b2+i*m_+6]; p_=[np.array(VV[x]) for x in q_]; fl=np.cross(p_[2]-p_[0],p_[3]-p_[1])@N[i,0]<0   # one direction for the whole band (a test per face turned some faces round: dark dash)
    for j in range(m_-1):
        q_=[b2+i*m_+j,b2+i1*m_+j,b2+i1*m_+j+1,b2+i*m_+j+1]; u_=[(aw[j],s_[i]),(aw[j],s_[i+1]),(aw[j+1],s_[i+1]),(aw[j+1],s_[i])]
        FF.append(tuple(q_[::-1] if fl else q_)); UU.append(u_[::-1] if fl else u_); MM.append(1)
us=sorted({v for q in FF for v in q}); mp={v:i for i,v in enumerate(us)}; VV=[VV[v] for v in us]; FF=[tuple(mp[v] for v in q) for q in FF]
fm=bpy.data.meshes.new('rn'); fm.from_pydata(VV,[],FF); fo=O.new('rn',fm); S.collection.objects.link(fo)
for n in('M_blouse','M_collar'): fm.materials.append(bpy.data.materials[n])
ul=fm.uv_layers.new(name='UVMap').data
for p,u,mm in zip(fm.polygons,UU,MM):
    p.material_index=mm; p.use_smooth=True
    for l,x in zip(p.loop_indices,u): ul[l].uv=x
# weights: from the cardigan where it is near, else from the old top
kds=[]
for o in(card,old):
    V=data(o)[0]; kd=KDTree(len(V)); [kd.insert(v,i) for i,v in enumerate(V)]; kd.balance(); kds.append((o,kd,[x.name for x in o.vertex_groups]))
gs={}
for i,v in enumerate(VV):
    d=defaultdict(float)
    for (o,kd,nm),b in zip(kds,(.6,1.0)):
        for co,k,ds in kd.find_n(Vector(v),8):
            w=b/(ds+.006)**2
            for x in o.data.vertices[k].groups: d[nm[x.group]]+=w*x.weight
    it=sorted(d.items(),key=lambda x:-x[1])[:4]; s=sum(x for _,x in it)
    for k,x in it:
        if k not in gs: gs[k]=fo.vertex_groups.new(name=k)
        gs[k].add([i],x/s,'REPLACE')
fo.modifiers.new('Armature','ARMATURE').object=arm; fo.parent=arm; fo.matrix_parent_inverse=arm.matrix_world.inverted(); O.remove(old); fo.name='Maria_Blouse'; fm.name='Maria_Blouse'
print('Q top verts',len(VV),'tris',sum(len(q)-2 for q in FF)); bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
