import bpy,sys,math
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); S=bpy.context.scene
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
for o in bpy.data.objects: o.hide_render=o.name in('FitBody','FaceRef','Cardigan')
S.render.engine='BLENDER_WORKBENCH'; S.display.shading.light='STUDIO'; S.display.shading.color_type='OBJECT'; S.display.shading.show_cavity=True
for n,c in dict(Body=(.8,.5,.4,1),Trousers=(.12,.12,.16,1),Maria_Shoes=(.45,.3,.28,1)).items():
    if n in bpy.data.objects: bpy.data.objects[n].color=c
S.render.resolution_x=S.render.resolution_y=700
for k,(a,h) in enumerate(((0,.25),(90,.1),(35,.5),(180,.2))):
    cd=bpy.data.cameras.new('c'); cd.lens=70; co=bpy.data.objects.new('c',cd); S.collection.objects.link(co); d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),h))*1.25; co.location=Vector((0,0,.13))+d; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); S.camera=co; S.render.filepath=A[1]+'%d.png'%k; bpy.ops.render.render(write_still=True)
