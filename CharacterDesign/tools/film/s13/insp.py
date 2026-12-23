import bpy,numpy as np,sys
for f,ns in((sys.argv[-2],('Trousers',)),(sys.argv[-1],('Maria_Cardigan','Maria_Blouse','FitBody'))):
    bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); O=bpy.data.objects
    print('Q',[ (o.name,len(o.data.vertices)) for o in O if o.type=='MESH'])
    for o in O:
        if o.type!='MESH' or not any(n in o.name for n in ns): continue
        me=o.data; V=np.array([(o.matrix_world@v.co)[:] for v in me.vertices])*100; print('Q',o.name,V.min(0).round(1),V.max(0).round(1),[a.name for a in me.attributes][:12],[u.name for u in me.uv_layers],[(m.name if m else None) for m in me.materials],[m.type for m in o.modifiers], 'cust',me.has_custom_normals)
        L=[(V[e.vertices[0]]-V[e.vertices[1]]) for e in me.edges]; print('Q edge len median',np.median(np.linalg.norm(L,axis=1)).round(2))
        for i,m in enumerate(me.materials):
            q=np.unique([v for p in me.polygons if p.material_index==i for v in p.vertices]); 
            if len(q): print('Q  mat',m.name,len(q),V[q].min(0).round(1),V[q].max(0).round(1))
        if 'Trousers' in o.name:
            for z in range(74,112,3):
                q=V[(abs(V[:,2]-z)<1)&(V[:,1]<2)]; print('Q z',z,[(x,round(float(q[abs(q[:,0]-x)<1][:,1].min()),1)) for x in(-12,-8,-4,0,4,8,12) if (abs(q[:,0]-x)<1).any()])
