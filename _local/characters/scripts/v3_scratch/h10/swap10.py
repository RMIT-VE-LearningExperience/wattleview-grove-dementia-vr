# H10 copy of h6/swap.py. G_VER 'v13' (v13 meshes + MI_H10_Blouse_C1) | 'v12' (v12 + MI_H8_Blouse_A, the H9 end state) | 'v11'.
# H6 swap: put the v12 meshes on the existing H4_Trousers / H4_Blouse / H4_Cardigan actors (no new actors),
# set per-slot materials, leader pose = the Body leader, lighting channels 0+1. Copy of h4/attach.py, changed.
# G_VER 'v12' (default) or 'v11' (back to SKM_Maria_<K>_v11r16 with the H5 slot list).
import unreal, sys, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
M5 = '/Game/_Local/Garments/v11/Mat/'
M6 = '/Game/_Local/Garments/v12/Mat/'
VER = globals().get('G_VER', 'v13')
if VER in ('v12', 'v13'):
    MESH = '/Game/_Local/Garments/%s/SKM_Maria_%%s_%s' % (VER, VER)
    BL = M6 + ('MI_H10_Blouse_C1' if VER == 'v13' else 'MI_H8_Blouse_A')
    MATS = {'Trousers': [M5 + 'MI_H5_Trousers'] * 2,
            'Blouse': [BL, BL, M6 + 'MI_H6_BlouseButton'],
            'Cardigan': [M5 + 'MI_H5_Cardigan', M5 + 'MI_H5_CardiganRib', M5 + 'MI_H5_Button']}
else:
    MESH = '/Game/_Local/Garments/v11/SKM_Maria_%s_v11r16'
    MATS = {'Trousers': [M5 + 'MI_H5_Trousers'] * 2, 'Blouse': [M5 + 'MI_H5_Blouse'] * 2,
            'Cardigan': [M5 + 'MI_H5_Cardigan', M5 + 'MI_H5_CardiganRib', M5 + 'MI_H5_Button']}
L = []
try:
    body = [c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Body'][0]
    lead = body.get_editor_property('leader_pose_component')
    for k in globals().get('G_KINDS', ('Trousers', 'Blouse', 'Cardigan')):
        lab = 'H4_' + k
        A = animtest.actor(lab)
        c = A.skeletal_mesh_component
        c.set_skinned_asset_and_update(unreal.load_asset(MESH % k), True)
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
