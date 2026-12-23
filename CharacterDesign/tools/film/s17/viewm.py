import bpy,sys,numpy as np; from mathutils import Vector
f,o,k,yaw,w,cz,hide=sys.argv[sys.argv.index('--')+1:]; D=np.load(f,allow_pickle=True); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
C={'M_rib':(.75,.25,.4,1),'M_cardigan':(.45,.15,.25,1),'M_blouse':(.95,.9,.6,1),'M_collar':(.4,.8,.9,1),'Skin':(.8,.55,.42,1)}
for n in('Body','FaceHead','Maria_Cardigan','Maria_Blouse'):
    if n in hide.split(','): continue
    V=D[f'{n}.{k}']; F=D[n+'.F']; me=bpy.data.meshes.new(n); m=[str(x) for x in D[n+'.m']]; K=D[n+'.Fm'].astype(int)
    if n=='FaceHead': q=K==0; F=F[q]; K=K[q]
    me.from_pydata(V.tolist(),[],F.tolist())
    for x in m: M=bpy.data.materials.new(x); M.diffuse_color=next((c for q,c in C.items() if q in x),(.5,.5,.5,1)); me.materials.append(M)
    me.polygons.foreach_set('material_index',K); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); s.collection.objects.link(bpy.data.objects.new(n,me))
B=D[f'Maria_Cardigan.{k}']; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=float(w); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; top=B[B[:,2]>B[:,2].max()-.03]; t=Vector((float(top[:,0].mean()),float(top[:,1].mean()),float(B[:,2].max())+float(cz))); a=np.radians(float(yaw)); co.location=t+Vector((2*np.sin(a),-2*np.cos(a),.45)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='BLENDER_WORKBENCH'; h=s.display.shading; h.light='STUDIO'; h.color_type='MATERIAL'; h.show_cavity=True; s.render.resolution_x=s.render.resolution_y=800; s.render.filepath=o; bpy.ops.render.render(write_still=True)
