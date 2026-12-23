"""export.py: Blender -b --factory-startup -P export.py -- WHO.blend OUTDIR ; one FBX for each garment, armature named root, centimetres (same way as ../cardigan/export.py)"""
import bpy,sys,os
from mathutils import Matrix
A=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.open_mainfile(filepath=A[0],load_ui=False); O=bpy.data.objects; os.makedirs(A[1],exist_ok=True)
K=[o for o in O if o.type=='MESH' and o.name.startswith(('David_','Enzo_'))]; NM=[o.name for o in K]; arm=K[0].find_armature()
S_=Matrix.Scale(100,4); bpy.context.scene.unit_settings.scale_length=.01
for o in K: M=o.matrix_world.copy(); o.parent=None; o.data.transform(S_@M); o.matrix_world=Matrix()
M=arm.matrix_world.copy(); arm.parent=None; arm.data.transform(S_@M); arm.matrix_world=Matrix(); arm.name='root'; bpy.context.view_layer.update()
for o in K: o.parent=arm; o.matrix_parent_inverse=Matrix()
import importlib.util as iu; sp=iu.spec_from_file_location('smooth','/path/to/CharacterDesign/garments/smooth.py'); sm=iu.module_from_spec(sp); sp.loader.exec_module(sm)
for n in NM:
    if n in ('David_Polo','Enzo_Shirt'): sm.go(O[n])
    o=O[n]; print('Q',n,'arm',arm.name,'obj scale',o.scale[:],'mats',len(o.data.materials),'maxinf',max(len(v.groups) for v in o.data.vertices),'bones',len(arm.data.bones),'dims cm',[round(x,1) for x in o.dimensions])
    for x in O: x.select_set(False)
    for x in(o,arm): x.hide_set(False); x.hide_viewport=False; x.select_set(True)
    bpy.context.view_layer.objects.active=arm
    bpy.ops.export_scene.fbx(filepath=os.path.join(A[1],n+'.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},apply_unit_scale=True,apply_scale_options='FBX_SCALE_NONE',global_scale=1.0,add_leaf_bones=False,bake_anim=False,use_armature_deform_only=False,mesh_smooth_type='FACE',use_tspace=True,path_mode='STRIP',embed_textures=False,primary_bone_axis='Y',secondary_bone_axis='X',axis_forward='-Z',axis_up='Y')
