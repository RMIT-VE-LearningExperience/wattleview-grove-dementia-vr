"""fitshoes.py: Blender -b --factory-startup -P fitshoes.py -- OUTFIT.blend OUT.blend [name] : bring our slip-on shoes and socks (footwear_v14) to the feet of the body in OUTFIT. Both bodies have the same point order."""
import bpy,sys,math,numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
SRC='/path/to/main-project/_local/characters/garments/v14/footwear/footwear_v14.blend'
B=O['Body']; arm=O['Maria_Cardigan'].find_armature()
with bpy.data.libraries.load(SRC) as (s,d): d.objects=['Footwear','Body']
F,Bs=d.objects
for o in(F,Bs): bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
def W(o): 
    M=np.array(o.matrix_world); v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); return v@M[:3,:3].T+M[:3,3]
P,N=W(Bs),W(B); ix=[i for i in range(len(P)) if P[i][2]<P[:,2].min()+.24]; print('Q foot points',len(ix),'z',P[:,2].min().round(3),N[:,2].min().round(3)); D=N-P
FV=W(F); R=np.zeros_like(FV)
for sg in(1,-1):   # each foot on its own: scale and turn as one piece, then a soft local rest
    a=[i for i in ix if P[i][0]*sg>0]; p,n=P[a],N[a]; pc,nc=p.mean(0),n.mean(0); U,S,Vt=np.linalg.svd((p-pc).T@(n-nc)); Rm=(U@np.diag([1,1,np.sign(np.linalg.det(U@Vt))])@Vt).T; k=S.sum()/((p-pc)**2).sum(); f=np.nonzero(FV[:,0]*sg>0)[0]; X=(FV[f]-pc)@Rm.T*k+nc; q=(p-pc)@Rm.T*k+nc; e=n-q; print('Q side',sg,'scale %.3f'%k,'rest mm max %.1f'%(np.linalg.norm(e,axis=1).max()*1000))
    kd=KDTree(len(q)); [kd.insert(v,i) for i,v in enumerate(q)]; kd.balance()
    for i,x in zip(f,X):
        L=kd.find_n(x,900); s=.05; w=np.array([math.exp(-(d_/s)**2/2) for _,_,d_ in L])+1e-9; R[i]=x+(w[:,None]*e[[j for _,j,_ in L]]).sum(0)/w.sum()
sole={v for p in F.data.polygons if F.data.materials[p.material_index].name=='M_sole' for v in p.vertices}
for sg in(1,-1):   # take the slope of the sole out: the bottom lies flat
    f=np.nonzero(FV[:,0]*sg>0)[0]; b=np.array([i for i in f if i in sole]); y=R[b,1]; bins=np.linspace(y.min(),y.max(),14); lo=[(np.mean([l,h]),R[b[(y>=l)&(y<=h)],2].min()) for l,h in zip(bins[1:-2],bins[2:-1]) if ((y>=l)&(y<=h)).any()]; g=np.polyfit(*zip(*lo),1); print('Q sole slope',g[0].round(3)); R[f,2]-=g[0]*(R[f,1]-y.mean())
zmin=[R[R[:,0]*s>0][:,2].min() for s in(1,-1)]; print('Q sole under the bare foot cm',[(N[N[:,0]*s>0][:,2].min()-z)*100 for s,z in zip((1,-1),zmin)])
for m in list(F.modifiers): F.modifiers.remove(m)
F.parent=None; F.matrix_world=arm.matrix_world.copy() if 0 else __import__('mathutils').Matrix()
for v,x in zip(F.data.vertices,R): v.co=x
F.data.update(); O.remove(Bs)
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def nbr(me):
    nb=defaultdict(set)
    for e in me.edges: a_,b_=e.vertices; nb[a_].add(b_); nb[b_].add(a_)
    return nb
# smooth the toe cap: no print of the toes
nb=nbr(F.data); mt=[m.name for m in F.data.materials]; up={v for p in F.data.polygons if mt[p.material_index]=='M_slipper' for v in p.vertices}-sole; C=np.array([v.co[:] for v in F.data.vertices]); ln=np.ptp(C[:,1]); toe=np.clip(((C[:,1].min()+.34*ln)-C[:,1])/(.10*ln),0,1)
for _ in range(24):   # fill the dents only, never pull the cap in
    for v,x in zip(F.data.vertices,C): v.co=x
    F.data.update(); Nn=np.array([v.normal[:] for v in F.data.vertices]); C2=C.copy()
    for i in up:
        if toe[i]>0:
            n=Nn[i]; C2[i]=C[i]+n*max(0,(C[list(nb[i])].mean(0)-C[i])@n)*.8*toe[i]
    C=C2
for v,x in zip(F.data.vertices,C): v.co=x
F.data.update()
# the trouser leg lies on the shoe
T=O['Trousers']; M=T.matrix_world; I=M.inverted(); sh=BVHTree.FromPolygons([Vector(c) for c in C],[tuple(p.vertices) for p in F.data.polygons if mt[p.material_index]!='M_sock']); nt=nbr(T.data); Z=np.array([(M@v.co)[:] for v in T.data.vertices]); zt=.30; q=Z[:,2]<zt; hz=Z[:,2].min(); Z[q,2]+=float(A[2] if len(A)>2 else .022)*(zt-Z[q,2])/(zt-hz); low=[i for i in range(len(Z)) if Z[i,2]<.24]; ec=defaultdict(int); [ec.__setitem__(k,ec[k]+1) for p in T.data.polygons for k in p.edge_keys]; eb=defaultdict(list); [(eb[k[0]].append(k[1]),eb[k[1]].append(k[0])) for k,n in ec.items() if n==1]
hz=Z[:,2].min(); zr=hz+.105   # straight hem: the cloth simulation left a flare there; the last 10 cm go on straight from the leg above
for sg in(1,-1):
    a_=[i for i in low if Z[i,0]*sg>0]; X=Z[a_]; r1=X[np.abs(X[:,2]-zr)<.008]; r2=X[np.abs(X[:,2]-zr-.05)<.008]; c1,c2=[(r.min(0)+r.max(0))/2 for r in(r1,r2)]; sl=np.clip((c1-c2)[:2]/(c2[2]-c1[2]),-.12,.12)
    def rad(r,c,th): t=np.arctan2(r[:,1]-c[1],r[:,0]-c[0]); q=np.hypot(r[:,0]-c[0],r[:,1]-c[1]); w=np.exp(-((np.angle(np.exp(1j*(t[None]-th[:,None]))))/.12)**2); return (w*q[None]).sum(1)/w.sum(1)
    b_=[i for i in a_ if Z[i,2]<zr]; X=Z[b_]; dn=(zr-X[:,2]); cc=c1[:2]+sl*dn[:,None]; cr=np.array([X[np.abs(X[:,2]-z)<.012][:,:2].mean(0) for z in X[:,2]]); th=np.arctan2(X[:,1]-cr[:,1],X[:,0]-cr[:,0]); q=rad(r1,c1,th); new=cc+np.stack([np.cos(th),np.sin(th)],1)*q[:,None]; k=np.clip(dn/.03,0,1); k=(k*k*(3-2*k))[:,None]; Z[b_,:2]=X[:,:2]*(1-k)+new*k
    g_=[i for i in a_ if Z[i,2]<zr+.03]; kw=np.array([min(1,(zr+.03-Z[i,2])/.03) for i in g_])[:,None]; nn=[eb[i] if i in eb else list(nt[i]) for i in g_]   # even it out; the edge only along the edge
    for t_ in range(80): M_=np.array([Z[q].mean(0) for q in nn]); Z[g_]+=(M_-Z[g_])*kw*(.5 if t_%2==0 else -.52)*np.array([1,1,.6])
low=[i for i in range(len(Z)) if Z[i,2]<.24]; mid={s:Z[[i for i in low if Z[i,0]*s>0]].mean(0) for s in(1,-1)}; mx=0; need=np.zeros(len(Z))
import collections
dirv=np.zeros((len(Z),3))
for i in low:
    c=mid[1 if Z[i,0]>0 else -1]; d=Z[i]-c; d[2]=0; r=np.linalg.norm(d); d/=r; dirv[i]=d; h=sh.ray_cast(Vector((*(c[:2]+d[:2]*.22),Z[i,2])),Vector(-d),.22)
    if h[0] is not None: need[i]=max(0,(np.array(h[0])[:2]-c[:2])@d[:2]+.005-r)
need=np.minimum(need,.06); print('Q trouser hem points in the shoe',(need>0).sum(),'max mm',(need.max()*1000).round(1)); g=need.copy()
for _ in range(60):
    g2=g.copy()
    for i in low: g2[i]=max(need[i],np.mean(g[list(nt[i])]))
    g=g2
Z+=dirv*g[:,None]
for v,x in zip(T.data.vertices,Z): v.co=I@Vector(x)
T.data.update()
F.modifiers.new('Armature','ARMATURE').object=arm; F.parent=arm; F.matrix_parent_inverse=arm.matrix_world.inverted(); F.name='Maria_Shoes'; F.data.name='Maria_Shoes'; F.hide_render=False
bn={b.name for b in arm.data.bones}; print('Q groups not in the skeleton',[g.name for g in F.vertex_groups if g.name not in bn],'maxinf',max(len(v.groups) for v in F.data.vertices),'mats',[m.name for m in F.data.materials])
bpy.ops.wm.save_as_mainfile(filepath=A[1],copy=True)
