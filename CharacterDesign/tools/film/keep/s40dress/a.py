import bpy,numpy as np
bpy.ops.wm.open_mainfile(filepath='/path/to/CharacterDesign/garments/cardigan/s40.blend',load_ui=False)
O=bpy.data.objects; F=O['FitBody']; P=np.array([v.co[:] for v in F.data.vertices]); g={x.index:x.name for x in F.vertex_groups}
arm=np.array([sum(x.weight for x in v.groups if any(k in g[x.group] for k in('upperarm','lowerarm','hand','thumb','index','middle','ring','pinky'))) for v in F.data.vertices])
print('Q evaluated same', np.abs(np.array([v.co[:] for v in F.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])-P).max(), F.parent and F.parent.name)
for z in np.arange(.60,1.44,.025):
    m=(abs(P[:,2]-z)<.008)&(arm<.5); q=P[m]
    if len(q): 
        c=q[abs(q[:,0])<.03]
        print('Q %.3f x %.3f  y %.3f %.3f  centre y %.3f %.3f'%(z,q[:,0].max(),q[:,1].min(),q[:,1].max(),c[:,1].min() if len(c) else 0,c[:,1].max() if len(c) else 0))
for k in ('Body','FaceHead'):
    print('Q',k,[ (m.name, len([1 for p in O[k].data.polygons if p.material_index==i])) for i,m in enumerate(O[k].data.materials)])
