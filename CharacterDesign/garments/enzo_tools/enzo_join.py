"""enzo_join.py SHIRT.blend TROUSERS.blend OUT.blend : Enzo's shirt + David's trousers and shoes (renamed Enzo_*), one skeleton"""
import bpy,sys
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; ar=[o for o in O if o.type=='ARMATURE'][0]
for n in('Enzo_Trousers','Enzo_Shoes'): bpy.data.objects.remove(O[n])
for m in list(bpy.data.materials):
    if m.users==0: bpy.data.materials.remove(m)
for m in list(bpy.data.meshes):
    if m.users==0: bpy.data.meshes.remove(m)
for m in list(bpy.data.materials):
    if m.users==0 or m.name in('M_leather_dark','M_trousers_dark'): bpy.data.materials.remove(m)
with bpy.data.libraries.load(A[1]) as (s,d): d.objects=['David_Trousers','David_Shoes']
for o in d.objects:
    bpy.context.scene.collection.objects.link(o); o.name=o.name.replace('David','Enzo'); o.parent=ar
    for m in o.modifiers:
        if m.type=='ARMATURE': m.object=ar
    for m in o.data.materials: m.name=m.name.split('.')[0]
for o in list(O):
    if o.type=='ARMATURE' and o!=ar: bpy.data.objects.remove(o)
bpy.context.view_layer.update()
for o in O:
    if o.type=='MESH': print('Q',o.name,len(o.data.vertices),[m.name for m in o.data.materials if m][:12],[round(x*100,1) for x in o.matrix_world.translation])
bpy.ops.wm.save_as_mainfile(filepath=A[2],copy=True)
