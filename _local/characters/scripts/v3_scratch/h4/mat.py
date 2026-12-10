# H4 cloth master material /Game/_Local/Garments/v11/Mat/M_H4_Cloth (created once, then only instances).
# Params: Color (vector), Roughness, Tile (UV repeats per UV unit; UV = 100 cm), NormalTex (texture), NormalStrength,
# Fuzz (vector, sheen colour), Sheen (fresnel sheen amount), ColorVar (albedo darkening from the normal texture blue/height), Spec.
# Two-sided, Default Lit.
import unreal
MEL = unreal.MaterialEditingLibrary
D = '/Game/_Local/Garments/v11/Mat'
MN = globals().get('G_MNAME', 'M_H4_Cloth2')  # M_H4_Cloth = failed first try (unsaved, in memory only)
P = D + '/' + MN
L = []
if unreal.EditorAssetLibrary.does_asset_exist(P):
    L.append('exists')
else:
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(MN, D, unreal.Material, unreal.MaterialFactoryNew())
    m.set_editor_property('two_sided', True)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_DEFAULT_LIT)  # MP_CUSTOM_DATA0 (cloth) is not in the Python API: fake sheen = Fresnel * Fuzz * Sheen added to base colour

    def sp(name, val, x, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', val); return e

    def vp(name, col, x, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', unreal.LinearColor(*col)); return e

    tc = MEL.create_material_expression(m, unreal.MaterialExpressionTextureCoordinate, -1400, 0)
    tile = sp('Tile', 40.0, -1400, 120)
    uv = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -1200, 0)
    MEL.connect_material_expressions(tc, '', uv, 'A'); MEL.connect_material_expressions(tile, '', uv, 'B')
    nt = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, 0)
    nt.set_editor_property('parameter_name', 'NormalTex')
    nt.set_editor_property('texture', unreal.load_asset('/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/micro_knit_front_N'))
    nt.set_editor_property('sampler_type', unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL)
    MEL.connect_material_expressions(uv, '', nt, 'UVs')
    flat = MEL.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -800, 200)
    flat.set_editor_property('constant', unreal.LinearColor(0, 0, 1, 1))
    ns = sp('NormalStrength', 1.0, -800, 300)
    ln = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -600, 100)
    MEL.connect_material_expressions(flat, '', ln, 'A'); MEL.connect_material_expressions(nt, 'RGB', ln, 'B'); MEL.connect_material_expressions(ns, '', ln, 'Alpha')
    MEL.connect_material_property(ln, '', unreal.MaterialProperty.MP_NORMAL)
    # albedo: Color * lerp(1, normal.z-based cavity, ColorVar): stitch gaps a little darker
    col = vp('Color', (0.5, 0.3, 0.32, 1), -800, -400)
    ht = MEL.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -1000, -250)
    ht.set_editor_property('parameter_name', 'HeightTex')
    ht.set_editor_property('texture', unreal.load_asset('/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/micro_knit_front_H'))
    MEL.connect_material_expressions(uv, '', ht, 'UVs')
    mask = ht  # use output 'R'
    cv = sp('ColorVar', 0.35, -800, -100)
    one = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -700, -300)
    one.set_editor_property('r', 1.0)
    lc = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -550, -250)
    MEL.connect_material_expressions(one, '', lc, 'A'); MEL.connect_material_expressions(mask, 'R', lc, 'B'); MEL.connect_material_expressions(cv, '', lc, 'Alpha')
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -350)
    MEL.connect_material_expressions(col, '', mul, 'A'); MEL.connect_material_expressions(lc, '', mul, 'B')
    fr = MEL.create_material_expression(m, unreal.MaterialExpressionFresnel, -550, -550)
    fr.set_editor_property('exponent', 3.0)
    fz = vp('Fuzz', (0.6, 0.45, 0.47, 1), -550, -700)
    sh = sp('Sheen', 0.25, -550, -800)
    f1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -650)
    MEL.connect_material_expressions(fr, '', f1, 'A'); MEL.connect_material_expressions(fz, '', f1, 'B')
    f2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -250, -650)
    MEL.connect_material_expressions(f1, '', f2, 'A'); MEL.connect_material_expressions(sh, '', f2, 'B')
    add = MEL.create_material_expression(m, unreal.MaterialExpressionAdd, -150, -400)
    MEL.connect_material_expressions(mul, '', add, 'A'); MEL.connect_material_expressions(f2, '', add, 'B')
    MEL.connect_material_property(add, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(sp('Roughness', 0.9, -400, 300), '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sp('Spec', 0.35, -400, 400), '', unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m)
    L.append('created; save %s' % unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
print('\n'.join(L))
