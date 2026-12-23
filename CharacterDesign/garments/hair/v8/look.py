# look.py HAIR.npz FACE.json OUT.png [frac] : preview of strands n x m x 3
import bpy,sys,json,math,numpy as np
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; P=np.load(a[0]).astype(np.float32); fr=float(a[3]) if len(a)>3 else .5
P=P[np.random.default_rng(0).random(len(P))<fr]; F=np.array(json.load(open(a[1])),float).reshape(-1,3)[:24049]; tri=np.array(json.load(open('/path/to/CharacterDesign/garments/hair/data/face_tris.json')))[:,[0,2,1]]; top=F[:,2].max()
bpy.ops.wm.read_factory_settings(use_empty=True); n,m,_=P.shape
cu=bpy.data.hair_curves.new('H'); cu.add_curves([m]*n); cu.points.foreach_set('position',P.ravel()); cu.points.foreach_set('radius',np.full(n*m,.008,np.float32)); ob=bpy.data.objects.new('H',cu); S=bpy.context.scene; S.collection.objects.link(ob)
me=bpy.data.meshes.new('F'); me.from_pydata([tuple(x) for x in F],[],[tuple(int(i) for i in t) for t in tri]); mo=bpy.data.objects.new('F',me); S.collection.objects.link(mo); [setattr(p,'use_smooth',True) for p in me.polygons]
S.render.engine='BLENDER_WORKBENCH'; S.render.resolution_x=520; S.render.resolution_y=600; S.display.shading.light='STUDIO'; S.display.shading.color_type='OBJECT'; mo.color=(.8,.6,.5,1); ob.color=(.34,.24,.17,1)
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=34; c.clip_end=500; co=bpy.data.objects.new('c',c); S.collection.objects.link(co); S.camera=co
for nme,yw in(('0',0),('1',-45),('2',-90),('3',180)):
    y=math.radians(yw); mid=Vector((0,F[:,1].mean(),top-11)); co.location=mid+Vector((math.sin(y),math.cos(y),0))*150; co.rotation_euler=(mid-co.location).to_track_quat('-Z','Y').to_euler(); S.render.filepath=a[2]+'_%s.png'%nme; bpy.ops.render.render(write_still=True)
