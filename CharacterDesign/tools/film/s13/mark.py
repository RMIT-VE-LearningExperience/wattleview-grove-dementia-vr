import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); o=bpy.data.objects['David_Polo']; me=o.data; V=[v.co*100 for v in me.vertices]
    mi=[i for i,m in enumerate(me.materials) if m.name.startswith('M_polo_mark')][0]
    T=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in me.polygons if me.materials[p.material_index].name in('M_polo','M_polo_rib')])
    I=sorted({i for p in me.polygons if p.material_index==mi for i in p.vertices}); g=[]
    for i in I:
        h=T.find_nearest(V[i]); g.append((V[i]-h[0]).dot(h[1]))
    g=np.array(g); print('MARK',f[-45:],len(I),'gap min %.3f mean %.3f max %.3f'%(g.min(),g.mean(),g.max()),'behind',int((g<0).sum()))
