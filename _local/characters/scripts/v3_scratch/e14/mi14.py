# E14: one MI of M_H5_ClothTri under /Game/_Local/Garments/v14/Mat per call. G_MIN = name. Parent is NOT changed.
# M_H5_ClothTri is triplanar in world space (Tile = repeats per metre); it does not use the mesh UVs.
import unreal
MEL = unreal.MaterialEditingLibrary
D = '/Game/_Local/Garments/v14/Mat'
PAR = unreal.load_asset('/Game/_Local/Garments/v11/Mat/M_H5_ClothTri')
TX = '/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/'
KN, KH = TX + 'micro_knit_front_N', TX + 'micro_knit_front_H'
WN, WH = TX + 'micro_weave_plain_normal', TX + 'micro_weave_plain'


def lin(r, g, b):
    f = lambda c: (c / 255.0) / 12.92 if c / 255.0 <= 0.04045 else ((c / 255.0 + 0.055) / 1.055) ** 2.4
    return (round(f(r), 4), round(f(g), 4), round(f(b), 4), 1.0)


BASE = {
    'MI_V14_Slipper': dict(Color=lin(104, 82, 82), Fuzz=lin(150, 132, 128), Sheen=0.15, Roughness=0.9, Spec=0.25, Tile=260.0,
                           NormalStrength=0.35, ColorVar=0.12, Sharp=4.0, NormalTex=WN, HeightTex=WH),
    'MI_V14_Sole': dict(Color=lin(60, 48, 46), Fuzz=(0.0, 0.0, 0.0, 1.0), Sheen=0.0, Roughness=0.8, Spec=0.3, Tile=100.0,
                        NormalStrength=0.05, ColorVar=0.0, Sharp=4.0, NormalTex=WN, HeightTex=WH),
    'MI_V14_Sock': dict(Color=lin(222, 214, 198), Fuzz=lin(200, 194, 180), Sheen=0.0, Roughness=0.85, Spec=0.3, Tile=140.0,
                        NormalStrength=0.7, ColorVar=0.08, Sharp=4.0, NormalTex=KN, HeightTex=KH),
}
n = G_MIN
prm = BASE[n]
p = D + '/' + n
mi = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(
    n, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, PAR)
for k, v in prm.items():
    if isinstance(v, tuple): MEL.set_material_instance_vector_parameter_value(mi, k, unreal.LinearColor(*v))
    elif isinstance(v, str): MEL.set_material_instance_texture_parameter_value(mi, k, unreal.load_asset(v))
    else: MEL.set_material_instance_scalar_parameter_value(mi, k, float(v))
MEL.update_material_instance(mi)
print('%s %s save %s' % (n, prm, unreal.EditorAssetLibrary.save_asset(p, only_if_is_dirty=False)))
