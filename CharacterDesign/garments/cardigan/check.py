"""check.py: Blender -b --factory-startup -P check.py -- FILE.blend : where does skin come through the clothes, and where are small dents"""
import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects
def T(o,ok=None):
    V=[o.matrix_world@v.co for v in o.data.vertices]; return V,BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons if ok is None or ok(o.data.materials[p.material_index].name)])
B=O['Body']; H=O['FaceHead']; skin=[B.matrix_world@v.co for v in B.data.vertices]+[H.matrix_world@H.data.vertices[i].co for i in {v for p in H.data.polygons if 'Skin_Head_UI_LOD0' in H.data.materials[p.material_index].name for v in p.vertices}]
VB,tb=T(B)
for n in('Maria_Cardigan','Trousers'):
    V,t=T(O[n]); bad=[]
    for p in skin:
        co,nn,i,d=t.find_nearest(p,.03)
        if co is None: continue
        # skin point outside the cloth: ray away from the body middle meets no cloth, but cloth is near and inward
        c=Vector((0 if abs(p.x)<.2 else p.x,.02,p.z)); dr=(p-c); 
        s=(p-co).dot(nn)
        if s>.0005 and d<.02: bad.append((tuple(round(x,3) for x in p),round(s*1000,1)))
    print('Q',n,'skin outside',len(bad),sorted(bad,key=lambda x:-x[1])[:8])
    me=O[n].data; nb=[[] for _ in me.vertices]
    for e in me.edges: a,b=e.vertices; nb[a].append(b); nb[b].append(a)
    P=np.array([v[:] for v in V]); L=np.array([np.linalg.norm(P[k].mean(0)-p) if len(k)>2 else 0 for k,p in zip(nb,P)]); ok=np.array([me.materials[0].name in('M_cardigan','M_trousers')]*len(P)); m0={v for p in me.polygons if p.material_index==0 for v in p.vertices}
    L=np.array([l if i in m0 else 0 for i,l in enumerate(L)]); q=np.argsort(-L)[:14]; print('Q dents',[(P[i].round(3).tolist(),(L[i]*1000).round(1)) for i in q])
