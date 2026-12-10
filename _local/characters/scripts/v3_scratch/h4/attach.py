# H4 attach: one transient SkeletalMeshActor per v11r16 garment (H4_Trousers / H4_Blouse / H4_Cardigan),
# at the R3N Body world transform, leader pose = the Body's leader (AnimDriver component).
# (Python cannot add instance components to the MetaHuman actor; proven method = separate actors.) Do not save the level.
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
L = []
D = '/Game/_Local/Garments/Mat/'
MATS = globals().get('G_MATS', {'Trousers': [D + 'MI_Trousers_Plain'] * 2, 'Blouse': [D + 'MI_Blouse4b_Plain'] * 2,
                                'Cardigan': [D + 'MI_Cardigan_Plain', D + 'MI_Cardigan_Plain', D + 'MI_Cardigan_Button']})
try:
    body = [c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
    lead = body.get_editor_property('leader_pose_component')
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for k in ('Trousers', 'Blouse', 'Cardigan'):
        lab = 'H4_' + k
        m = unreal.load_asset('/Game/_Local/Garments/v11/SKM_Maria_%s_v11r16' % k)
        A = animtest.actor(lab)
        if A is None:
            A = eas.spawn_actor_from_class(unreal.SkeletalMeshActor, body.get_world_location(), body.get_world_rotation())  # NOT transient=True: transient actors vanish from the level list
            A.set_actor_label(lab)
        c = A.skeletal_mesh_component
        c.set_skinned_asset_and_update(m, True)
        c.set_world_location_and_rotation(body.get_world_location(), body.get_world_rotation(), False, False)
        c.set_leader_pose_component(lead, True)
        for i, n in enumerate(MATS[k]): c.set_material(i, unreal.load_asset(n))
        L.append('%s mats=%s' % (lab, [x and x.get_name() for x in c.get_materials()]))
        L.append('%s lead=%s loc=%s rot=%s' % (lab, lead.get_owner().get_actor_label(), c.get_world_location(), c.get_world_rotation()))
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
