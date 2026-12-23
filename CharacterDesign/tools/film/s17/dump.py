import bpy,sys,numpy as np
f,o=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=f)
for x in bpy.data.objects: print('Q',x.name,x.type,len(x.data.vertices) if x.type=='MESH' else '',[m.name for m in x.data.materials] if x.type=='MESH' else '',[a.name for a in x.data.attributes] if x.type=='MESH' else '')
p=[x for x in bpy.data.objects if x.type=='MESH' and 'Polo' in x.name][0]; m=p.data; V=np.array([p.matrix_world@v.co for v in m.vertices]); F=[list(q.vertices) for q in m.polygons]; mi=np.array([q.material_index for q in m.polygons]); T=[];FI=[]
for i,q in enumerate(F):
    for k in range(1,len(q)-1): T.append([q[0],q[k],q[k+1]]); FI.append(i)
G=[g.name for g in p.vertex_groups]; W=np.zeros((len(V),len(G)),'f4')
for v in m.vertices:
    for g in v.groups: W[v.index,g.group]=g.weight
np.savez(o,V=V,T=np.array(T),mi=mi[FI],G=np.array(G),W=W)
