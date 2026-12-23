"""nametext.py: Blender -b --factory-startup -P nametext.py -- NAME OUT.npz : the name in 48 point bold letters (Dementia Australia: name tag with large letters, at least 48 point) as flat triangles, metres, centred"""
import bpy,sys,numpy as np
n,o=sys.argv[sys.argv.index('--')+1:][:2]; c=bpy.data.curves.new('t','FONT'); c.body=n; c.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/Arial Bold.ttf'); c.resolution_u=4; ob=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(ob); bpy.context.view_layer.update()
me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V=np.array([v.co[:2] for v in me.vertices]); F=np.array([t.vertices[:] for t in me.loop_triangles])
# cap height of Arial = .716 em; 48 point = 16.93 mm em
cap=V[:,1].max()-0; em=.01693; k=em*.716/cap; V=V*k; V-=(V.max(0)+V.min(0))/2
a,b,d=V[F[:,0]],V[F[:,1]],V[F[:,2]]; s=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0]); F[s<0]=F[s<0][:,::-1]; np.savez(o,V=V,F=F); print('Q name size mm',(np.ptp(V,axis=0)*1000).round(1),len(F))
