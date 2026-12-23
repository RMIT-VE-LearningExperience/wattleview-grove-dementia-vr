import bpy,sys,numpy as np
a,o=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=a,load_ui=False); D={}
for n in('Body','FaceHead'):
    me=bpy.data.objects[n].data; me.calc_loop_triangles(); uu=np.zeros(len(me.loops)*2); me.uv_layers[0].data.foreach_get('uv',uu); uu=uu.reshape(-1,2); T=np.array([t.loops[:] for t in me.loop_triangles]); D[n+'.T']=np.array([t.vertices[:] for t in me.loop_triangles]); D[n+'.UV']=uu[T]; D[n+'.Fm']=np.array([t.material_index for t in me.loop_triangles])
np.savez(o,**D); print('Q',{k:v.shape for k,v in D.items()},D['Body.UV'].min((0,1)),D['Body.UV'].max((0,1)))
