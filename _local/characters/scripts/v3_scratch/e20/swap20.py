# E20 copy of e14/swap14.py (unchanged). Use G_KINDS=('Blouse',), G_MESH14={'Blouse': '/Game/_Local/Garments/v20b/SKM_Maria_Blouse_v20'}
# E14 copy of h10/swap10.py: explicit mesh per kind. G_KINDS (default Blouse, Cardigan). Materials = the v13 set now on the actors.
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
M5 = '/Game/_Local/Garments/v11/Mat/'
M6 = '/Game/_Local/Garments/v12/Mat/'
G = '/Game/_Local/Garments/'
MESH = globals().get('G_MESH14', {'Trousers': G + 'v13/SKM_Maria_Trousers_v13', 'Blouse': G + 'v14/SKM_Maria_Blouse_v14',
                                    'Cardigan': G + 'v14/SKM_Maria_Cardigan_v14'})
MATS = {'Trousers': [M5 + 'MI_H5_Trousers'] * 2,
        'Blouse': [M6 + 'MI_H10_Blouse_C1', M6 + 'MI_H10_Blouse_C1', M6 + 'MI_H6_BlouseButton'],
        'Cardigan': [M5 + 'MI_H5_Cardigan', M5 + 'MI_H5_CardiganRib', M5 + 'MI_H5_Button']}
L = []
try:
    body = [c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
    lead = body.get_editor_property('leader_pose_component')
    for k in globals().get('G_KINDS', ('Blouse', 'Cardigan')):
        lab = 'H4_' + k
        A = animtest.actor(lab)
        c = A.skeletal_mesh_component
        c.set_skinned_asset_and_update(unreal.load_asset(MESH[k]), True)
        c.set_world_location_and_rotation(body.get_world_location(), body.get_world_rotation(), False, False)
        for i, n in enumerate(MATS[k]): c.set_material(i, unreal.load_asset(n))
        c.set_leader_pose_component(lead, True)
        c.set_lighting_channels(True, True, False)
        lc = c.get_editor_property('lighting_channels')
        L.append('%s mesh=%s mats=%s lead=%s ch=%s%s%s' % (lab, c.get_skinned_asset().get_name(), [x and x.get_name() for x in c.get_materials()],
                 c.get_editor_property('leader_pose_component').get_owner().get_actor_label(),
                 int(lc.channel0), int(lc.channel1), int(lc.channel2)))
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
