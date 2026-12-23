"""hidemask.py: Blender -b --factory-startup -P hidemask.py -- IN.blend OUT.png : black = body skin hidden under the clothes (HideMaskTexture of the body skin)"""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
MESH=A[2] if len(A)>2 else 'Body'; B=O[MESH]; me=B.data; head=MESH!='Body'; good={v for p in me.polygons if not head or 'Skin_Head_UI_LOD0' in me.materials[p.material_index].name for v in p.vertices}; print('Q objs',[(o.name,len(o.data.vertices)) for o in O if o.type=='MESH'],[u.name for u in me.uv_layers])
V=[B.matrix_world@v.co for v in me.vertices]; R=B.matrix_world.to_3x3(); N=[(R@v.normal).normalized() for v in me.vertices]
cl=[o for o in O if o.type=='MESH' and any(k in o.name for k in('Cardigan','Blouse','Trousers','Shoes')) and not o.hide_render]
ZB=min((o.matrix_world@v.co).z for o in cl if 'Shoes' in o.name for v in o.data.vertices)+.035 if any('Shoes' in o.name for o in cl) else -9
ts=[BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons if o.data.materials[p.material_index].name!='M_collar']) for o in cl]; print('Q cloth',[o.name for o in cl])
ZN,YN=next(((a.matrix_world@a.data.bones['neck_01'].head_local).z-.045,(a.matrix_world@a.data.bones['neck_01'].head_local).y+.03) for a in O if a.type=='ARMATURE' and a.name=='root'); hid=np.zeros(len(V),bool)
for i,(p,n) in enumerate(zip(V,N)):
    if i not in good: continue
    if head and p.z>ZN:   # above the old collar line: only where the knit also covers the skin from above
        if p.y>YN-.06 and p.z<ZN+.075: hid[i]=all(any(t.ray_cast(p+Vector((0,0,u))-d*.006,d,.03)[0] is not None for t in ts) for u,d in((0,n),(0,(n+Vector((0,0,.7))).normalized()),(.008,n)))
        continue
    if not head and p.z<ZB: hid[i]=True; continue   # foot inside the shoe
    hid[i]=any(t.ray_cast(p-n*.012,n,.035 if head else .10)[0] is not None for t in ts)
nb=[[] for _ in V]
for e in me.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
# close single holes, then keep a border of visible skin at the edges of the clothes
for _ in range(2): hid=np.array([hid[i] or np.mean(hid[nb[i]])>.5 for i in range(len(V))])
P=np.array([v[:] for v in V])
top=(P[:,2]>1.10)&(np.abs(P[:,0])<.24)&((P[:,1]>YN-.06) if MESH=='FaceHead' else True)   # the collar covers this edge: no border
for _ in range(2): hid=np.array([hid[i] and (top[i] or hid[nb[i]].all()) for i in range(len(V))])
if not head: hid|=(np.abs(P[:,0])<.215)&(P[:,2]>.30)   # the trunk and the thighs are always under the clothes
print('Q hidden',hid.sum(),'of',len(V),'z',P[hid,2].min().round(3),P[hid,2].max().round(3),'x',P[hid,0].min().round(3),P[hid,0].max().round(3))
S=1024; img=np.ones((S,S),np.float32); uv=me.uv_layers[0].data; me.calc_loop_triangles(); uu=np.array([u.uv[:] for u in uv]); print('Q uv',uu.min(0),uu.max(0))
for t in me.loop_triangles:
    if t.vertices[0] not in good: continue
    if not hid[list(t.vertices)].all(): continue
    q=(uu[list(t.loops)]%1.0001)*S; lo=np.floor(q.min(0)).astype(int).clip(0,S-1); hi=np.ceil(q.max(0)).astype(int).clip(0,S-1)
    X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1)+.5,np.arange(lo[1],hi[1]+1)+.5); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9: continue
    w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; m=(w1>-.05)&(w2>-.05)&(w1+w2<1.05); s=img[lo[1]:hi[1]+1,lo[0]:hi[0]+1]; s[m]=0
im=bpy.data.images.new('m',S,S); im.pixels=np.repeat(img[:,:,None],4,2).clip(0,1).ravel().tolist() if 0 else np.dstack([img,img,img,np.ones_like(img)]).ravel(); im.filepath_raw=A[1]; im.file_format='PNG'; im.save()
