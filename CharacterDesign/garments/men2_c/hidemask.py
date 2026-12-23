"""hidemask.py: Blender -b --factory-startup -P hidemask.py -- WHO.blend who_body.png who_face.png : black = skin hidden under the clothes. Also prints how much skin is outside the cloth.
The test uses the pose with the arms down (work/WHO_pose.npz), because the man is always shown in it."""
import bpy,sys,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; who=os.path.basename(A[0]).split('.')[0].lower()
Z=np.load(HERE+f'/work/{who}_pose.npz'); bn={str(b):i for i,b in enumerate(Z['bones'])}; Rb,Tb=Z['R'],Z['T']
_a=[o for o in O if o.type=='ARMATURE'][0]; HB={b.name:(_a.matrix_world@b.head_local)[:] for b in _a.data.bones}
def posed(o):
    V=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]); g={v.index:bn[v.name] for v in o.vertex_groups if v.name in bn}; W=np.zeros((len(V),len(bn)))
    for v in o.data.vertices:
        for q in v.groups:
            if q.group in g: W[v.index,g[q.group]]=q.weight
    s=W.sum(1,keepdims=True); out=V.copy(); ok=s[:,0]>1e-6; W[ok]/=s[ok]; out[ok]=np.einsum('vb,bij,vj->vi',W[ok],Rb,V[ok])+W[ok]@Tb; return out
armb=np.array([any(k in b for k in('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky')) for b in bn])
def armw(o):
    g={v.index:bn[v.name] for v in o.vertex_groups if v.name in bn}; return np.array([sum(q.weight for q in v.groups if q.group in g and armb[g[q.group]])/max(1e-9,sum(q.weight for q in v.groups if q.group in g)) for v in o.data.vertices])
cl=[o for o in O if o.type=='MESH' and o.name.startswith(who.capitalize()+'_') and 'Badge' not in o.name]; ts={}; ta={}
for o in cl:
    P=posed(o); ts[o.name]=BVHTree.FromPolygons([Vector(p) for p in P],[tuple(p.vertices) for p in o.data.polygons]); print('Q cloth',o.name,'max influences',max(sum(g.weight>1e-5 for g in v.groups) for v in o.data.vertices),'tris',sum(len(p.vertices)-2 for p in o.data.polygons))
    aw=armw(o); fa=[tuple(p.vertices) for p in o.data.polygons if aw[list(p.vertices)].mean()>.35]
    if fa: ta[o.name]=BVHTree.FromPolygons([Vector(p) for p in P],fa)   # the skin of an arm is covered only by a sleeve, not by the cloth of the trunk beside it
    if 'Shoes' in o.name: ztop=P[:,2].min()+.055
zarm=(lambda b:float(Rb[bn[b]][2]@np.array(HB[b])+Tb[bn[b]][2]))('upperarm_l')-.11
for MESH,OUT in(('Body',A[1]),('FaceHead',A[2])):
    B=O[MESH]; me=B.data; head=MESH!='Body'; good={v for p in me.polygons if not head or 'Skin_Head_UI_LOD0' in me.materials[p.material_index].name for v in p.vertices}
    P=posed(B)
    if head and 'HP' in Z.files: P[Z['hi']]=Z['HP']
    F=[tuple(p.vertices) for p in me.polygons]; N=np.zeros_like(P)
    for f in F:
        q=P[list(f)]; n=np.cross(q[1]-q[0],q[2]-q[0]); N[list(f)]+=n
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; no=np.array([v.normal[:] for v in me.vertices]); N*=np.sign((N*no).sum(1).mean() or 1)
    hid=np.zeros(len(P),bool); proud=np.zeros(len(P)); L=.06 if head else .12; own={}; AW=armw(B)
    for i in good:
        p,n=Vector(P[i]),Vector(N[i]).normalized()
        if not head and p.z<ztop: hid[i]=True; own[i]='Shoes'; continue
        if AW[i]>.6 and p.z<zarm and not any(ta[t].ray_cast(p-n*.004,-n,.17)[0] is not None for t in ta): continue   # a sleeve goes all round the arm
        best=None; T=ta if AW[i]>.6 else ts
        for t in T:
            h=T[t].ray_cast(p-n*.010,n,L+.010)
            if h[0] is not None and (best is None or h[3]<best[0]): best=(h[3],t)
        if best:
            hid[i]=True; own[i]=best[1]; far=max((T[t].ray_cast(p+n*.0002,n,L)[0] is not None) for t in T)
            if not far: proud[i]=.010-best[0]
        if head and hid[i]: # at the collar the skin must be covered as seen from above and from the front too
            hid[i]=all(any(ts[t].ray_cast(p+Vector((0,0,u))-d*.004,d,.05)[0] is not None for t in ts) for u,d in((0,(n+Vector((0,0,.8))).normalized()),(.012,n)))
    nb=[[] for _ in P]
    for e in me.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
    for _ in range(2): hid=np.array([hid[i] or (i in good and np.mean(hid[nb[i]])>.5) for i in range(len(P))])
    raw=hid.copy(); bd=np.zeros(len(P),bool)   # mesh borders (neck seam) are not cloth edges
    for _ in range(2): hid=np.array([hid[i] and hid[nb[i]].all() for i in range(len(P))])
    for i in np.where((proud>.0002)&(proud<.003)&raw)[0]: hid[[j for j in [i]+nb[i] if raw[j]]]=True   # skin a little through the cloth: hide it
    p_=(proud>.0002)&raw; vis=p_&~hid
    print('Q',who,MESH,'points',len(good),'under cloth',raw.sum(),'hidden by mask',hid.sum(),'| skin points outside cloth',p_.sum(),'max mm',round(proud.max()*1000,1),'| still outside after the mask',vis.sum(),[(P[i].round(3).tolist(),round(proud[i]*1000,1)) for i in np.where(vis)[0][:8]])
    S=1024; img=np.ones((S,S),np.float32); uv=me.uv_layers[0].data; me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in uv]); print('Q uv',uu.min(0),uu.max(0))
    for t in me.loop_triangles:
        if not hid[list(t.vertices)].all() or (head and 'Skin_Head_UI_LOD0' not in me.materials[t.material_index].name): continue
        q=(uu[list(t.loops)]%1.0001)*S; lo=np.floor(q.min(0)).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)).astype(int).clip(0,S-1); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.05)&(w2>-.05)&(w1+w2<1.05); img[lo[1]:hi[1]+1,lo[0]:hi[0]+1][m]=0
    im=bpy.data.images.new('m',S,S); im.pixels=np.dstack([img,img,img,np.ones_like(img)]).ravel(); im.filepath_raw=os.path.abspath(OUT); im.file_format='PNG'; im.save()
