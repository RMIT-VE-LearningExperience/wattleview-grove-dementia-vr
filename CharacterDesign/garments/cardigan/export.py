"""export.py: Blender -b --factory-startup -P export.py -- IN.blend OUTDIR ; one FBX for each garment, armature named root"""
import bpy,sys,os
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; os.makedirs(A[1],exist_ok=True)
# centimetres: scene unit .01 and data x100, else Blender writes a scale of 100 on the root bone and the cloth collapses on her Body in Unreal
from mathutils import Matrix
S_=Matrix.Scale(100,4); bpy.context.scene.unit_settings.scale_length=.01; arm=O['Maria_Cardigan'].find_armature(); NM=[n for n in('Maria_Cardigan','Maria_Blouse','Trousers','Maria_Shoes') if n in O]; K=[O[n] for n in NM]
for o in K:
    M=o.matrix_world.copy(); o.parent=None; o.data.transform(S_@M); o.matrix_world=Matrix()
M=arm.matrix_world.copy(); arm.parent=None; arm.data.transform(S_@M); arm.matrix_world=Matrix(); bpy.context.view_layer.update()
for o in K: o.parent=arm; o.matrix_parent_inverse=Matrix()
import importlib.util as iu; sp=iu.spec_from_file_location('smooth','/path/to/CharacterDesign/garments/smooth.py'); sm=iu.module_from_spec(sp); sp.loader.exec_module(sm)
for n in NM:
    if n in ('Maria_Cardigan',): sm.go(O[n])
    o=O[n]; arm=o.find_armature(); print('Q',n,'arm',arm.name,arm.scale[:],'obj scale',o.scale[:],'unit',bpy.context.scene.unit_settings.scale_length,'mats',[m.name for m in o.data.materials],'uv',[u.name for u in o.data.uv_layers],'maxinf',max(len(v.groups) for v in o.data.vertices),'bones',len(arm.data.bones),'dims',o.dimensions[:])
    for x in O: x.select_set(False)
    for x in(o,arm): x.hide_set(False); x.hide_viewport=False; x.select_set(True)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(A[1],(n if n.startswith('Maria') else 'Maria_'+n)+'.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',global_scale=1.0,add_leaf_bones=False,bake_anim=False,use_armature_deform_only=False,mesh_smooth_type='FACE',use_tspace=True,path_mode='STRIP',embed_textures=False,primary_bone_axis='Y',secondary_bone_axis='X',axis_forward='-Z',axis_up='Y')
