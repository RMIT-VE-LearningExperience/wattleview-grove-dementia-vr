import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False); B=bpy.data.objects['FaceHead']; me=B.data; P=np.array([(B.matrix_world@v.co)[:] for v in me.vertices]); L=me.uv_layers; print('Q layers',[l.name for l in L],'mats',[m.name for m in me.materials])
u=np.array([x.uv[:] for x in L[0].data]); v=np.array([l.vertex_index for l in me.loops]); z=P[v,2]; mi=np.repeat([p.material_index for p in me.polygons],[p.loop_total for p in me.polygons])
for i,m in enumerate(me.materials):
    k=mi==i
    if k.any(): print('Q',m.name,k.sum(),'u',u[k].min(0).round(3),u[k].max(0).round(3),'z',z[k].min().round(3),z[k].max().round(3))
k=(z<z.min()+.03)&(mi==[m.name for m in me.materials].index([m.name for m in me.materials if 'Head_UI_LOD0' in m.name][0])); print('Q low 3 cm: uv',u[k].min(0).round(3),u[k].max(0).round(3),'n',k.sum(),'neg v',(u[k][:,1]<0).sum())
