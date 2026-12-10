# E14: spawn H4_Footwear like H4_Trousers (body transform, leader = Body's leader, ch 0+1, same comp settings). Do not save the level.
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
M = '/Game/_Local/Garments/v14/Mat/'
L = []
try:
    body = [c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
    lead = body.get_editor_property('leader_pose_component')
    tr = animtest.actor('H4_Trousers').skeletal_mesh_component
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    A = animtest.actor('H4_Footwear')
    if A is None:
        A = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, body.get_world_location(), body.get_world_rotation())
        A.set_actor_label('H4_Footwear')
    c = A.skeletal_mesh_component
    c.set_skinned_asset_and_update(unreal.load_asset('/Game/_Local/Garments/v14/SKM_Maria_Footwear_v14'), True)
    c.set_world_location_and_rotation(body.get_world_location(), body.get_world_rotation(), False, False)
    for i, n in enumerate(['MI_V14_Slipper', 'MI_V14_Sole', 'MI_V14_Sock']): c.set_material(i, unreal.load_asset(M + n))
    for p in ('cast_shadow', 'bounds_scale', 'visibility_based_anim_tick_option', 'b_cast_dynamic_shadow', 'update_when_not_rendered' if False else 'cast_shadow'):
        try: c.set_editor_property(p, tr.get_editor_property(p))
        except Exception as e: L.append('prop %s err %r' % (p, e))
    c.set_leader_pose_component(lead, True)
    c.set_lighting_channels(True, True, False)
    lc = c.get_editor_property('lighting_channels')
    L.append('H4_Footwear mesh=%s mats=%s lead=%s ch=%d%d%d loc=%s rot=%s shadow=%s bounds=%s | trousers loc=%s rot=%s' % (
        c.get_skinned_asset().get_name(), [x and x.get_name() for x in c.get_materials()], lead.get_owner().get_actor_label(),
        int(lc.channel0), int(lc.channel1), int(lc.channel2), c.get_world_location(), c.get_world_rotation(),
        c.get_editor_property('cast_shadow'), c.get_editor_property('bounds_scale'), tr.get_world_location(), tr.get_world_rotation()))
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
