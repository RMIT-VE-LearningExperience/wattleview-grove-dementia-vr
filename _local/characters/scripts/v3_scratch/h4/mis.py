# H4 material instances of M_H4_Cloth2 under /Game/_Local/Garments/v11/Mat, set on the H4_* garment components.
# G_MI = {name: {param: value}} overrides; saves each MI. Slot map in SLOTS.
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MEL = unreal.MaterialEditingLibrary
D = '/Game/_Local/Garments/v11/Mat'
PAR = unreal.load_asset(D + '/M_H4_Cloth2')
TX = '/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/'
KN, KH = TX + 'micro_knit_front_N', TX + 'micro_knit_front_H'
WN, WH = TX + 'micro_weave_plain_normal', TX + 'micro_weave_plain'
DN, DH = TX + 'micro_weave_denim_N', TX + 'micro_weave_denim_diffuse'
BASE = {
    'MI_H4_Cardigan': dict(Color=(0.50, 0.27, 0.28, 1), Fuzz=(0.75, 0.55, 0.56, 1), Sheen=0.30, Roughness=0.92, Spec=0.3, Tile=30.0, NormalStrength=1.0, ColorVar=0.35, NormalTex=KN, HeightTex=KH),
    'MI_H4_CardiganRib': dict(Color=(0.47, 0.25, 0.26, 1), Fuzz=(0.75, 0.55, 0.56, 1), Sheen=0.30, Roughness=0.92, Spec=0.3, Tile=40.0, NormalStrength=1.0, ColorVar=0.45, NormalTex=KN, HeightTex=KH),
    'MI_H4_Blouse': dict(Color=(0.80, 0.73, 0.60, 1), Fuzz=(0.9, 0.85, 0.75, 1), Sheen=0.10, Roughness=0.75, Spec=0.4, Tile=200.0, NormalStrength=0.6, ColorVar=0.10, NormalTex=WN, HeightTex=WH),
    'MI_H4_Trousers': dict(Color=(0.035, 0.035, 0.04, 1), Fuzz=(0.2, 0.2, 0.22, 1), Sheen=0.15, Roughness=0.85, Spec=0.35, Tile=120.0, NormalStrength=0.7, ColorVar=0.15, NormalTex=DN, HeightTex=DH),
    'MI_H4_Button': dict(Color=(0.30, 0.16, 0.17, 1), Fuzz=(0, 0, 0, 1), Sheen=0.0, Roughness=0.28, Spec=0.5, Tile=1.0, NormalStrength=0.0, ColorVar=0.0, NormalTex=KN, HeightTex=KH),
}
SLOTS = {'H4_Trousers': ['MI_H4_Trousers', 'MI_H4_Trousers'], 'H4_Blouse': ['MI_H4_Blouse', 'MI_H4_Blouse'],
         'H4_Cardigan': ['MI_H4_Cardigan', 'MI_H4_CardiganRib', 'MI_H4_Button']}
L = []
for n, prm in BASE.items():
    prm = dict(prm, **globals().get('G_MI', {}).get(n, {}))
    p = D + '/' + n
    mi = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    MEL.set_material_instance_parent(mi, PAR)
    for k, v in prm.items():
        if isinstance(v, tuple): MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
        elif isinstance(v, str): MEL.set_material_instance_texture_parameter_value(mi, k, unreal.load_asset(v))
        else: MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
    MEL.update_material_instance(mi)
    L.append('%s save %s' % (n, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)))
for lab, ms in SLOTS.items():
    c = animtest.actor(lab).skeletal_mesh_component
    for i, n in enumerate(ms): c.set_material(i, unreal.load_asset(D + '/' + n))
    L.append('%s %s' % (lab, [x and x.get_name() for x in c.get_materials()]))
print('\n'.join(L))
