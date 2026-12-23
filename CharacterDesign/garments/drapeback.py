"""drapeback.py: Blender -b --factory-startup -P drapeback.py -- IN.blend POSED.npz OUT.blend : writes the new rest shapes (NAME.V, m, Blender axes) into the meshes of IN; topology, uv and weights stay"""
import bpy,sys,numpy as np
a,n,o=sys.argv[sys.argv.index('--')+1:]; D=np.load(n,allow_pickle=True); bpy.ops.wm.open_mainfile(filepath=a)
for k in [k[:-2] for k in D.files if k.endswith('.V')]:
    if k in('Body','FaceHead'): continue
    ob=bpy.data.objects[k]; me=ob.data; V=D[k+'.V']; assert len(V)==len(me.vertices),(k,len(V),len(me.vertices)); M=np.array(ob.matrix_world.inverted()); L=V@M[:3,:3].T+M[:3,3]
    if me.shape_keys: ob.shape_key_clear()
    if k+'.like' in D.files:   # embroidery that moved: the weights of the cloth below
        for i,j in D[k+'.like']:
            for g in ob.vertex_groups: g.remove([int(i)])
            for e in me.vertices[int(j)].groups: ob.vertex_groups[e.group].add([int(i)],e.weight,'REPLACE')
    if k+'.w8' in D.files:
        W,B=D[k+'.w8'],D[k+'.b8']; ob.vertex_groups.clear(); G={}
        for b in np.unique(B): G[b]=ob.vertex_groups.new(name=str(b))
        for i in range(len(W)):
            for w,b in zip(W[i],B[i]):
                if w>1e-4: G[b].add([i],float(w),'REPLACE')
    me.vertices.foreach_set('co',L.astype(np.float32).ravel()); me.update()
    print('Q',k,'custom normals',me.has_custom_normals)
    if me.has_custom_normals: bpy.context.view_layer.objects.active=ob; bpy.ops.mesh.customdata_custom_splitnormals_clear()
bpy.ops.wm.save_as_mainfile(filepath=o)
