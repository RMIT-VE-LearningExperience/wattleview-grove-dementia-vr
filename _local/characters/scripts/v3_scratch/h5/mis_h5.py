# H5 MIs of M_H5_ClothTri under /Game/_Local/Garments/v11/Mat, set on the H4_* garment components; saves each MI.
# G_MI = {name: {param: value}} overrides on top of BASE. G_SAVE (default True).
import unreal, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
MEL = unreal.MaterialEditingLibrary
D = '/Game/_Local/Garments/v11/Mat'
PAR = unreal.load_asset(D + '/M_H5_ClothTri')
TX = '/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/'
KN, KH = TX + 'micro_knit_front_N', TX + 'micro_knit_front_H'
WN, WH = TX + 'micro_weave_plain_normal', TX + 'micro_weave_plain'
DN, DH = TX + 'micro_weave_denim_N', TX + 'micro_weave_denim_diffuse'
BASE = {
    'MI_H5_Cardigan': dict(Color=(0.30, 0.13, 0.14, 1), Fuzz=(0.30, 0.18, 0.19, 1), Sheen=0.0, Roughness=0.9, Spec=0.3, Tile=30.0, NormalStrength=0.8, ColorVar=0.35, Sharp=4.0, NormalTex=KN, HeightTex=KH),
    'MI_H5_CardiganRib': dict(Color=(0.25, 0.105, 0.115, 1), Fuzz=(0.26, 0.15, 0.16, 1), Sheen=0.0, Roughness=0.9, Spec=0.3, Tile=30.0, NormalStrength=1.0, ColorVar=0.45, Sharp=4.0, NormalTex=KN, HeightTex=KH),
    'MI_H5_Button': dict(Color=(0.27, 0.12, 0.13, 1), Fuzz=(0.0, 0.0, 0.0, 1), Sheen=0.0, Roughness=0.3, Spec=0.5, Tile=1.0, NormalStrength=0.0, ColorVar=0.0, Sharp=4.0, NormalTex=KN, HeightTex=KH),
    'MI_H5_Blouse': dict(Color=(0.70, 0.64, 0.52, 1), Fuzz=(0.12, 0.11, 0.09, 1), Sheen=0.0, Roughness=0.8, Spec=0.35, Tile=120.0, NormalStrength=0.5, ColorVar=0.10, Sharp=4.0, NormalTex=WN, HeightTex=WH),
    'MI_H5_Trousers': dict(Color=(0.030, 0.030, 0.033, 1), Fuzz=(0.05, 0.05, 0.055, 1), Sheen=0.0, Roughness=0.85, Spec=0.3, Tile=120.0, NormalStrength=0.6, ColorVar=0.15, Sharp=4.0, NormalTex=DN, HeightTex=DH),
}
SLOTS = {'H4_Trousers': ['MI_H5_Trousers', 'MI_H5_Trousers'], 'H4_Blouse': ['MI_H5_Blouse', 'MI_H5_Blouse'],
         'H4_Cardigan': ['MI_H5_Cardigan', 'MI_H5_CardiganRib', 'MI_H5_Button']}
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
    if globals().get('G_SAVE', True):
        L.append('%s save %s' % (n, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)))
for lab, ms in SLOTS.items():
    c = animtest.actor(lab).skeletal_mesh_component
    for i, n in enumerate(ms): c.set_material(i, unreal.load_asset(D + '/' + n))
    L.append('%s %s' % (lab, [x and x.get_name() for x in c.get_materials()]))
print('\n'.join(L))
