# H6: MI_H6_BlouseButton (child of M_H5_ClothTri, all MI_H5_Blouse parameters copied, Color x G_DARK (0.88)) in
# /Game/_Local/Garments/v12/Mat. Does not save (save in a separate call). MI_H5_Blouse is only read.
import unreal
MEL = unreal.MaterialEditingLibrary
D5 = '/Game/_Local/Garments/v11/Mat'
D = '/Game/_Local/Garments/v12/Mat'
N = 'MI_H6_BlouseButton'
K = float(globals().get('G_DARK', 0.88))
src = unreal.load_asset(D5 + '/MI_H5_Blouse')
par = unreal.load_asset(D5 + '/M_H5_ClothTri')
p = D + '/' + N
mi = unreal.load_asset(p) if unreal.EditorAssetLibrary.does_asset_exist(p) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(N, D, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
MEL.set_material_instance_parent(mi, par)
L = []
for n in MEL.get_scalar_parameter_names(src):
    v = MEL.get_material_instance_scalar_parameter_value(src, n); MEL.set_material_instance_scalar_parameter_value(mi, n, v); L.append('%s=%.3f' % (n, v))
for n in MEL.get_vector_parameter_names(src):
    c = MEL.get_material_instance_vector_parameter_value(src, n)
    if str(n) == 'Color': c = unreal.LinearColor(c.r * K, c.g * K, c.b * K, c.a)
    MEL.set_material_instance_vector_parameter_value(mi, n, c); L.append('%s=(%.3f,%.3f,%.3f)' % (n, c.r, c.g, c.b))
for n in MEL.get_texture_parameter_names(src):
    t = MEL.get_material_instance_texture_parameter_value(src, n); MEL.set_material_instance_texture_parameter_value(mi, n, t); L.append('%s=%s' % (n, t and t.get_name()))
MEL.update_material_instance(mi)
print(p, ' '.join(L))
