"""collar_low.py: Blender -b --factory-startup -P collar_low.py -- IN.blend OUT.blend FACEMASK.png [LOW cm] [OPEN cm] [FLAT cm]
Lower the collar and the neck side of the shoulder line of Enzo_Shirt, open the front V, make the collar less high, hold it on neck_01 (not neck_02). Then a new face mask from the geometry: skin that the shirt covers (from 1 cm below the edge) is hidden."""
import bpy,sys,numpy as np
from mathutils import Vector; from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; LOW,OPEN,FLAT=[float(v)/100 for v in (A[3:6]+['2.0','.8','.6'][len(A[3:6]):])]
MARG=float(A[6])/100 if len(A)>6 else .010
bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; s=O['Enzo_Shirt']
def get(o):
    V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); M=np.array(o.matrix_world); return V.reshape(-1,3)@M[:3,:3].T+M[:3,3],M
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
W,M=get(s); x,y,z=W.T; u=np.hypot(x,y-.015)
near=1-st(u,.095,.185); w=st(z,1.43,1.54)*near
N=W.copy(); N[:,2]-=LOW*w+FLAT*st(z,1.60,1.655)*near+FLAT*.6*st(z,1.545,1.60)*(y<0)*near*st(-y,0,.05)
N[:,0]+=OPEN*x/(abs(x)+.008)*st(z,1.495,1.56)*st(-y,-.01,.06)*(1-st(u,.12,.17))
# the shirt stays outside of the skin: smooth push along the skin normal
def tree(o,F,keep):
    o.data.calc_loop_triangles(); return BVHTree.FromPolygons([Vector(p) for p in F],[t.vertices[:] for t in o.data.loop_triangles if keep(t)])
f=O['FaceHead']; F,_=get(f); SK=[i for i,m in enumerate(f.data.materials) if 'Skin_Head_UI_LOD0' in m.name]; KS=[tree(f,F,lambda t:t.material_index in SK)]; b_=O['Body']; KS.append(tree(b_,get(b_)[0],lambda t:True))
R=np.nonzero((z>1.42)&(u<.18))[0]; GAP=.004; FADE=(1-st(u,.115,.175))[R]*np.where(y[R]>.02,st(z[R],1.50,1.56),1)
for it in range(4):
    D=np.zeros((len(R),3)); a_=np.zeros(len(R))
    for j,i in enumerate(R):
        for T_ in KS:
            q,nn,_,d=T_.find_nearest(Vector(N[i]),.03)
            if q is None: continue
            sd=(Vector(N[i])-q).dot(nn)
            if FADE[j]<=0: continue
            if d<.03 and sd<GAP and GAP-sd>a_[j]: a_[j]=GAP-sd; D[j]=np.array(nn)*(GAP-sd)
    if a_.max()<.0008: break
    P=N[R]; Dn=np.zeros_like(D); hot=np.nonzero(a_>.0005)[0]
    for j in range(len(R)):   # the largest push in the neighbourhood, with a soft fall-off, moves all layers together
        r=np.linalg.norm(P[hot]-P[j],axis=1); g=np.exp(-(r/.012)**2); k_=np.argmax(g*a_[hot]); Dn[j]=D[hot[k_]]*g[k_]
    N[R]+=Dn*FADE[:,None]; print('PUSH',it,'points',len(hot),'max mm %.1f'%(a_.max()*1000))
# the free edge of the collar stands off the shirt (LIFT), so that it reads as a collar from far
LIFT=.0055; E=np.array([e.vertices[:] for e in s.data.edges]); L=np.arange(len(N))
while True:
    m_=np.minimum(L[E[:,0]],L[E[:,1]]); L2=L.copy(); np.minimum.at(L2,E[:,0],m_); np.minimum.at(L2,E[:,1],m_)
    if (L2==L).all(): break
    L=L2
ids,ct=np.unique(L,return_counts=True); main_=ids[np.argmax(ct)]; nm=lambda k:(L==k); fall=[k for k,n_ in zip(ids,ct) if n_ in(1677,112)]; print('COLLAR parts',len(fall))
s.data.calc_loop_triangles(); MT=BVHTree.FromPolygons([Vector(p) for p in N],[t.vertices[:] for t in s.data.loop_triangles if L[t.vertices[0]]==main_]); ang=np.arctan2(N[:,1]-.015,N[:,0]); c0=nm(fall[0])|nm(fall[-1]); top=lambda a:N[c0&(abs(np.angle(np.exp(1j*(ang-a))))<.12)][:,2].max()
I_=np.nonzero(c0)[0]; D=np.zeros((len(I_),3))
for j,i in enumerate(I_):
    q,nn,_,d=MT.find_nearest(Vector(N[i]),.05)
    if q is not None: D[j]=np.array(nn)*float(st(np.array((top(ang[i])-N[i,2])/.045),.1,1))*float(st(np.array(-N[i,1]),-.005,.045))
P=N[I_]; G=np.array([(lambda g:(g[:,None]*D).sum(0)/g.sum())(np.exp(-(np.linalg.norm(P-p,axis=1)/.018)**2)) for p in P]); N[I_]+=LIFT*G   # smooth: the edge stays straight
V=(N-M[:3,3])@np.linalg.inv(M[:3,:3]).T; s.data.vertices.foreach_set('co',V.ravel()); s.data.update()
a,b=s.vertex_groups['neck_01'].index,s.vertex_groups['neck_02'].index; k=0
for v in s.data.vertices:
    g={q.group:q.weight for q in v.groups}
    if g.get(b,0)>0: s.vertex_groups[a].add([v.index],g[b]+g.get(a,0),'REPLACE'); s.vertex_groups[b].remove([v.index]); k+=1
print('COLLAR lowest move %.2f cm, neck_02 weights moved: %d'%((N-W)[:,2].min()*100,k)); bpy.ops.wm.save_as_mainfile(filepath=A[1])
# face mask
s.data.calc_loop_triangles(); T=BVHTree.FromPolygons([Vector(p) for p in N],[t.vertices[:] for t in s.data.loop_triangles]); me=f.data; me.calc_loop_triangles(); uv=me.uv_layers[0].data
FN=np.array([v.normal[:] for v in me.vertices])
def cov(p,n):
    if T.ray_cast(Vector(p-n*.025),Vector(n),.06)[0] is not None and p[2]<1.62 and n[2]>.3: return True
    d=np.array([p[0],p[1]-.015,0]); r=np.linalg.norm(d); d/=max(r,1e-6); o=np.array([0,.015,p[2]])+d*max(r-.03,.005); h=T.ray_cast(Vector(o),Vector(d),.10); return h[0] is not None
c=np.zeros(len(F),bool); low=np.nonzero(F[:,2]<1.70)[0]
for i in low: c[i]=cov(F[i],FN[i]) and cov(F[i]+[0,0,MARG],FN[i])
S=1024; I=np.zeros((S,S),np.uint8); n=0; skin=[i for i,m in enumerate(me.materials) if 'Skin_Head' in m.name]
Z=np.full((S,S),9.)
for t in me.loop_triangles:
    if t.material_index not in skin: continue
    P=np.array([uv[l].uv[:] for l in t.loops])*[S,-S]+[0,S]; lo=np.floor(P.min(0)).astype(int); hi=np.ceil(P.max(0)).astype(int)+1
    if lo.min()<0 or hi.max()>S or (hi-lo).max()>200: continue
    X,Y=np.meshgrid(np.arange(lo[0],hi[0])+.5,np.arange(lo[1],hi[1])+.5); D=(P[1,1]-P[2,1])*(P[0,0]-P[2,0])+(P[2,0]-P[1,0])*(P[0,1]-P[2,1])
    if abs(D)<1e-9: continue
    l0=((P[1,1]-P[2,1])*(X-P[2,0])+(P[2,0]-P[1,0])*(Y-P[2,1]))/D; l1=((P[2,1]-P[0,1])*(X-P[2,0])+(P[0,0]-P[2,0])*(Y-P[2,1]))/D; l2=1-l0-l1; e=-.02; m=(l0>=e)&(l1>=e)&(l2>=e); q=c[list(t.vertices)].astype(float); val=l0*q[0]+l1*q[1]+l2*q[2]
    I[lo[1]:hi[1],lo[0]:hi[0]][m]=np.where(val[m]>.5,255,120)
np.save(A[2]+'.npy',I); print('MASK covered points',int(c.sum()),'of',len(low))
