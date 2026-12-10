import unreal, sys, traceback
sys.path.append(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
OUT=r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/g7_spawn2.txt'
L=[]
try:
    import animtest
    body=[c for c in animtest.actor('R3').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]
    lead=body.get_editor_property('leader_pose_component')
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for lab,path in (('TMP_G7_B','/Game/_Local/Garments/Maria_Blouse_skinned_7b'),('TMP_G7_T','/Game/_Local/Garments/Maria_Trousers_skinned_7b')):
        m=unreal.load_asset(path)
        A=eas.spawn_actor_from_class(unreal.SkeletalMeshActor, body.get_world_location(), body.get_world_rotation(), True); A.set_actor_label(lab)
        c=A.skeletal_mesh_component
        c.set_skinned_asset_and_update(m,True)
        c.set_world_location_and_rotation(body.get_world_location(), body.get_world_rotation(), False, False)
        c.set_leader_pose_component(lead,True)
        L.append('%s spawned mats=%s' % (lab, [x and x.get_name() for x in c.get_materials()]))
except Exception:
    L.append(traceback.format_exc())
open(OUT,'w').write('\n'.join(L)+'\n')
