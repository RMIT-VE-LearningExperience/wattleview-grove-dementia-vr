import bpy
for f in ('s40','m40_base'):
    bpy.ops.wm.open_mainfile(filepath='/path/to/CharacterDesign/garments/cardigan/%s.blend'%f)
    print('FILE',f)
    for o in bpy.data.objects:
        if o.type=='MESH': b=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]; print(' ',o.name,len(o.data.vertices),[round(min(p[i] for p in b),3) for i in range(3)],[round(max(p[i] for p in b),3) for i in range(3)],[m.name if m else None for m in o.data.materials],[m.type for m in o.modifiers],len(o.vertex_groups))
