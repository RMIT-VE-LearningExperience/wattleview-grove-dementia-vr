import bpy, sys, mathutils
P="C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/export/"
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ["MariaElder_R3N_body.fbx","MariaElder_R3N_face.fbx"]:
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=P+f)
    for o in set(bpy.data.objects)-before:
        print("OBJ",f,o.name,o.type,tuple(round(x,3) for x in o.scale),o.parent.name if o.parent else None)
        if o.type=='MESH':
            ws=[o.matrix_world@v.co for v in o.data.vertices]
            print("  verts",len(ws),"z",min(v.z for v in ws),max(v.z for v in ws),"x",min(v.x for v in ws),max(v.x for v in ws),"y",min(v.y for v in ws),max(v.y for v in ws))
            print("  vgroups",len(o.vertex_groups),"shapekeys",o.data.shape_keys and len(o.data.shape_keys.key_blocks))
        if o.type=='ARMATURE':
            for b in o.data.bones:
                if any(k in b.name.lower() for k in ["upperarm","lowerarm","hand_","clavicle","thigh","calf","foot","head","spine_05","pelvis","middle_01","middle_03","neck_01"]):
                    h=o.matrix_world@b.head_local; t=o.matrix_world@b.tail_local
                    print("  BONE",b.name,tuple(round(x,3) for x in h),tuple(round(x,3) for x in t))
