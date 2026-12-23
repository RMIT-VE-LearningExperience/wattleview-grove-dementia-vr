import bpy,sys
for f in sys.argv[sys.argv.index('--')+1:]:
    bpy.ops.wm.open_mainfile(filepath=f)
    for o in bpy.data.objects:
        if o.type=='MESH': print('OBJ',f[-30:],o.name,len(o.data.vertices),[m.name if m else None for m in o.data.materials])
