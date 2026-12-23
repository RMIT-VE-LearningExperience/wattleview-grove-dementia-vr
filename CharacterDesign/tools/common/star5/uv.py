import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False)
for o in bpy.data.objects:
    if o.type!='MESH' or not o.data.uv_layers: continue
    me=o.data; u=np.empty(len(me.loops)*2); me.uv_layers.active.data.foreach_get('uv',u); u=u.reshape(-1,2); me.calc_loop_triangles(); R={}
    for t in me.loop_triangles:
        a,b=[(u[t.loops[i]]-u[t.loops[0]]) for i in(1,2)]; R.setdefault(t.material_index,[]).append((abs(a[0]*b[1]-a[1]*b[0])/2,t.area))
    for k,v in sorted(R.items()): v=np.array(v); print('Q',o.name,me.materials[k].name if me.materials else None,'tris',len(v),'uv units per m: %.2f'%np.sqrt(v[:,0].sum()/max(v[:,1].sum(),1e-12)),'median %.2f'%np.sqrt(np.median(v[:,0]/v[:,1].clip(1e-12))))
