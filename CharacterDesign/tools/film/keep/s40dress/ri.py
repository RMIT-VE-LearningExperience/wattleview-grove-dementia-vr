import bpy
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath='/path/to/CharacterDesign/garments/cardigan/s40dress/Maria_Dress.fbx')
for o in bpy.data.objects: print('Q',o.name,o.type,o.dimensions[:],o.scale[:],[m.name for m in o.data.materials] if o.type=='MESH' else len(o.data.bones), len(o.vertex_groups) if o.type=='MESH' else '')
