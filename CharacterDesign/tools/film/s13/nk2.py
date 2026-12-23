import bpy,sys,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False); O=bpy.data.objects
def T(n):
    b=O[n]; return BVHTree.FromPolygons([(b.matrix_world@v.co)*100 for v in b.data.vertices],[tuple(p.vertices) for p in b.data.polygons])
tb=T('FitBody'); bl=T('Maria_Blouse'); c=O['Maria_Cardigan']; W=np.array([(c.matrix_world@v.co)[:] for v in c.data.vertices])*100
mi=np.zeros(len(W),int)
for p in c.data.polygons:
    for v in p.vertices: mi[v]=p.material_index
for nm,t in(('skin',tb),('blouse',bl)):
    r=[]
    for p in W:
        k=t.find_nearest(Vector(p)); r.append((Vector(p)-k[0]).dot(k[1]) if k[0] else 9)
    r=np.array(r); s=(abs(W[:,0])>3.5)&(abs(W[:,0])<12)&(W[:,2]>124)
    for x in range(4,12): 
        q=s&(abs(abs(W[:,0])-x)<.5); print('Q',nm,'x',x,'n',q.sum(),'min gap',r[q].min().round(2) if q.any() else '-','at yz',W[q][r[q].argmin(),1:].round(1) if q.any() else '')
B=O['Maria_Blouse']; V=np.array([(B.matrix_world@v.co)[:] for v in B.data.vertices])*100; print('Q blouse top z',V[:,2].max().round(1),'x at top',abs(V[V[:,2]>V[:,2].max()-2][:,0]).min().round(1),abs(V[V[:,2]>V[:,2].max()-2][:,0]).max().round(1))
