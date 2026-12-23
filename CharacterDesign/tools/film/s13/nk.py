import bpy,sys,numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1],load_ui=False)
for o in bpy.data.objects:
    if o.type=='MESH': print('Q',o.name,len(o.data.vertices),[m.name for m in o.data.materials if m],'hidden' if o.hide_render else '')
