import bpy,sys
bpy.ops.wm.open_mainfile(filepath='/tmp/s40dress/d1.blend',load_ui=False);O=bpy.data.objects
for n in('Body','FaceHead','FitBody','Maria_Dress'):print('Q',n,len(O[n].vertex_groups),[(m.type,getattr(m,'object',None) and m.object.name) for m in O[n].modifiers],len(O[n].data.vertices))
import numpy as np
for n in('Body','FaceHead'):
    P=np.array([(O[n].matrix_world@v.co)[:] for v in O[n].data.vertices]);m=(abs(P[:,0])>.07)&(abs(P[:,0])<.16)&(P[:,2]>1.25)&(P[:,2]<1.4);print('Q',n,m.sum(),abs(P[m,0]).max(),P[m,2].max())
