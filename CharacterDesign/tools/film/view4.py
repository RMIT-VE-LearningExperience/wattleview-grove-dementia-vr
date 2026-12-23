import bpy,sys,numpy as np; from mathutils import Vector
f,o,k,cx,cz,w,dx=sys.argv[sys.argv.index('--')+1:]; D=np.load(f,allow_pickle=True); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
G=np.load('/path/to/CharacterDesign/Saved/star15/drape/david.npz',allow_pickle=True)
COL={0:(.12,.2,.45,1),7229:(.2,.5,.3,1),9140:(.9,.2,.2,1),9194:(.95,.7,.1,1),9248:(.5,.6,.9,1),9527:(.8,.2,.8,1)}
for n in('Body','FaceHead','David_Polo','David_Badge'):
    V=D[f'{n}.{k}']; F=D[n+'.F']; me=bpy.data.meshes.new(n); me.from_pydata(V.tolist(),[],F.tolist()); st=np.array(list(COL)); 
    if n=='David_Polo':
        for c in COL.values(): M=bpy.data.materials.new('x'); M.diffuse_color=c; me.materials.append(M)
        a=F[:,0]; e=np.append(st[1:],[9464,9527]); cuts=[0,7229,9140,9194,9248,9464,9527,9611,10**9]; idx=[0,1,2,3,4,4,5,4]; me.polygons.foreach_set('material_index',np.array(idx)[np.searchsorted(cuts,a,'right')-1])
    else: M=bpy.data.materials.new('s'); M.diffuse_color=(.8,.55,.42,1) if n!='David_Badge' else (1,1,1,1); me.materials.append(M)
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); s.collection.objects.link(bpy.data.objects.new(n,me))
P=D[f'David_Polo.{k}']; c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=float(w); co=bpy.data.objects.new('c',c); s.collection.objects.link(co); s.camera=co; t=Vector((float(cx),P[:,1].mean()+.1,float(cz))); co.location=t+Vector((float(dx),-2,1.0)); co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
s.render.engine='BLENDER_WORKBENCH'; h=s.display.shading; h.light='STUDIO'; h.color_type='MATERIAL'; h.show_cavity=False;h.show_specular_highlight=True; h.show_shadows=False; s.render.resolution_x=s.render.resolution_y=900; s.render.filepath=o; bpy.ops.render.render(write_still=True)
