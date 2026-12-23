import bpy,sys,mathutils
f,o,z=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=f); O=bpy.data.objects; c=O['Maria_Cardigan']; z=float(z)
for x in list(O):
    if x is not c: x.hide_render=True
print('Q mods',[m.type for m in c.modifiers],'sharp',sum(e.use_edge_sharp for e in c.data.edges),'flat',sum(not p.use_smooth for p in c.data.polygons)); c.hide_render=False
for m in c.modifiers: m.show_render=False
s=bpy.context.scene; cam=bpy.data.objects.new('cc',bpy.data.cameras.new('cc')); s.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=.22; cam.location=(.02,-1.5,z); cam.rotation_euler=(1.5708,0,0); s.camera=cam
s.render.engine='BLENDER_WORKBENCH'; s.display.shading.light='STUDIO'; s.display.shading.show_cavity=True; s.render.resolution_x=s.render.resolution_y=1000; s.render.filepath=o; bpy.ops.render.render(write_still=True)
