import bpy,sys,numpy as np; from mathutils import Vector
f,o,k,cx,cz,w=sys.argv[sys.argv.index('--')+1:]; D=np.load(f,allow_pickle=True); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
C={'mark':(1,1,1,1),'polo':(.10,.16,.36,1),'rib':(.16,.24,.52,1),'stitch':(.5,.6,.9,1),'button':(.9,.9,.9,1),'mark':(1,1,1,1),'lanyard':(.95,.95,.95,1),'Skin':(.8,.55,.42,1)}
for n in('Body','FaceHead','David_Polo','David_Badge'):
    V=D[f'{n}.{k}']; F=D[n+'.F']; me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],F.tolist()); 
    for m in D[n+'.m']:
        M=bpy.data.materials.new(str(m)); M.diffuse_color=next((c for q,c in C.items() if q in str(m)),(.5,.5,.5,1)); me.materials.append(M)
    me.polygons.foreach_set('material_index',D[n+'.Fm'].astype(int)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); s.collection.objects.link(bpy.data.objects.new(n,me))
P=D[f'David_Polo.{k}']; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=float(w); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; t=Vector((float(cx),P[:,1].mean(),float(cz))); co.location=t+Vector((-.45,-2,.12)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='BLENDER_WORKBENCH'; h=s.display.shading; h.light='STUDIO'; h.color_type='MATERIAL'; h.show_cavity=True; h.show_shadows=True; s.render.resolution_x=s.render.resolution_y=900; s.render.filepath=o; bpy.ops.render.render(write_still=True)
