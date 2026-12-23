"""motion82.py: Blender -b --factory-startup -P motion82.py -- IN.blend OUT.blend REF.json STAND.json : the upper part of the cardigan and the blouse takes the weights of the skin directly under it (with the corrective joints). The shape in the approved stand pose does not change.
REF and STAND: motion/dump.py skeleton() of the placed person at rest and in the stand pose."""
import bpy,sys,json,numpy as np
from mathutils.kdtree import KDTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; arm=O['Maria_Cardigan'].find_armature()
R,P=[json.load(open(p))['now'] for p in A[2:4]]; K=sorted(R); ix={n:i for i,n in enumerate(K)}; S=np.diag([1,-1,1.])
def rot(q): x,y,z,w=np.array(q)/np.linalg.norm(q); return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
D=np.zeros((len(K),3,4)); e=[]
for n,i in ix.items():
    r=S@rot(P[n][3:])@rot(R[n][3:]).T@S; a=S@np.array(R[n][:3])/100; b=S@np.array(P[n][:3])/100; D[i,:,:3]=r; D[i,:,3]=b-r@a
    if n in arm.data.bones: e.append((np.linalg.norm(np.array((arm.matrix_world@arm.data.bones[n].head_local)[:])-a)*100,n))
print('Q joints of the source and of the placed person, cm max',max(e))
def get(o):
    V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g=[ix.get(x.name,-1) for x in o.vertex_groups]; W=np.zeros((len(V),len(K)))
    for i,v in enumerate(o.data.vertices):
        for x in v.groups:
            if g[x.group]>=0: W[i,g[x.group]]+=x.weight
    return V,W/np.maximum(W.sum(1,keepdims=True),1e-9)
def mat(W): return np.einsum('vk,kij->vij',W,D)
def skin(V,W): M=mat(W); return np.einsum('vij,vj->vi',M[:,:,:3],V)+M[:,:,3]
def unskin(X,W): M=mat(W); return np.linalg.solve(M[:,:,:3],(X-M[:,:,3])[...,None])[...,0]
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
BV,BW=get(O['FitBody']); BX=skin(BV,BW); kd=KDTree(len(BX)); [kd.insert(p,i) for i,p in enumerate(BX)]; kd.balance()
sh={k:S@np.array(P['upperarm_'+k][:3])/100 for k in 'lr'}; print('Q shoulder',sh)
def topn(W,n=8): W=W.copy(); np.put_along_axis(W,np.argsort(-W,1)[:,n:],0,1); W[W<.004]=0; return W/W.sum(1,keepdims=True)
for nm in('Maria_Cardigan','Maria_Blouse'):
    o=O[nm]; V,W=get(o); X=skin(V,W); key=np.round(X*2e4).astype(int); _,u,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); U=X[u]
    N=np.zeros((len(U),len(K))); dd=np.zeros(len(U))
    for i,p in enumerate(U):
        L=kd.find_n(p,6); w=np.array([1/(d+.004)**2 for _,_,d in L]); w/=w.sum(); N[i]=w@BW[[j for _,j,_ in L]]; dd[i]=L[0][2]
    z=sh['l'][2]; f=sm(U[:,2],z-.20,z-.09); hw=abs(sh['l'][0]); f=f*(1-sm(abs(U[:,0]),hw-.005,hw+.05)*(U[:,2]<z+.2)); f=f[:,None]
    E=np.array([ed.vertices[:] for ed in o.data.edges]); E=inv[E]; E=E[E[:,0]!=E[:,1]]; n=len(u); deg=np.bincount(E.ravel(),minlength=n).clip(1)[:,None]
    def av(M): s=np.zeros_like(M); np.add.at(s,E[:,0],M[E[:,1]]); np.add.at(s,E[:,1],M[E[:,0]]); return s/deg
    M=W[u]*(1-f)+N*f
    for _ in range(5): M=M*(1-.5*f)+.5*f*av(M)
    Wn=topn(M)[inv]; keep=f[inv][:,0]<1e-6; Wn[keep]=W[keep]
    # buttons stay rigid
    mats=[m.name for m in o.data.materials]; bt={v for p in o.data.polygons if 'btn' in mats[p.material_index] for v in p.vertices}
    if bt:
        par=np.arange(len(V)); nb={}
        for p in o.data.polygons:
            if 'btn' in mats[p.material_index]:
                for a in p.vertices: nb.setdefault(a,set()).update(p.vertices)
        seen=set()
        for a in bt:
            if a in seen: continue
            st=[a]; c=set()
            while st:
                q=st.pop()
                if q in c: continue
                c.add(q); st+=list(nb[q]-c)
            seen|=c; c=list(c)
            if (~keep[c]).any() and len(c)<900: Wn[c]=topn(Wn[c].mean(0)[None])[0]
    Vn=unskin(X,Wn); er=np.linalg.norm(skin(Vn,Wn)-X,axis=1).max()*1000; I=o.matrix_world.inverted(); g=o.vertex_groups; from mathutils import Vector
    for n_ in K:
        if n_ not in g and Wn[:,ix[n_]].any(): g.new(name=n_)
    for i in np.nonzero(~keep)[0]:
        i=int(i); o.data.vertices[i].co=I@Vector(Vn[i])
        for x in list(o.data.vertices[i].groups): g[x.group].remove([i])
        for k in np.nonzero(Wn[i])[0]: g[K[k]].add([i],float(Wn[i,k]),'REPLACE')
    o.data.update(); print('Q',nm,'changed',int((~keep).sum()),'of',len(V),'posed error mm %.4f'%er,'rest moved mm max %.1f'%(np.linalg.norm(Vn-V,axis=1).max()*1000),'skin gap mm min %.1f'%(dd[f[:,0]>.5].min()*1000))
bpy.ops.wm.save_as_mainfile(filepath=A[1])
