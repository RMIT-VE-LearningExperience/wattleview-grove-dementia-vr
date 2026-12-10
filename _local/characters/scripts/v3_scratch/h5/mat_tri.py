# H5 triplanar cloth master /Game/_Local/Garments/v11/Mat/M_H5_ClothTri (does NOT use mesh UVs).
# Projection from PreSkinnedPosition / PreSkinnedNormal (local reference pose, cm) -> pattern does not swim with the pose.
# Shading model Cloth: Fuzz Color = MP_SUBSURFACE_COLOR (param Fuzz); the Cloth amount pin (CustomData0) is not in the
# Python API and stays unconnected (engine default 1.0 = full cloth lobe; the amount is set by the Fuzz colour).
# Params: Color, Tile (repeats per metre), NormalStrength, Roughness, Spec, ColorVar, Fuzz, Sheen (extra Fresnel add, 0 = off),
# NormalTex, HeightTex (texture objects), Sharp (triplanar blend sharpness).
import unreal
MEL = unreal.MaterialEditingLibrary
D = '/Game/_Local/Garments/v11/Mat'
MN = globals().get('G_MNAME', 'M_H5_ClothTri')
P = D + '/' + MN
TX = '/Game/MetaHumans/Common/Optional/Clothing/Common/Materials/Textures/Clothing/Micros/'
L = []

HCODE = r'''
float3 w = pow(abs(N), Sharp); w /= max(w.x + w.y + w.z, 1e-4);
float t = Tile / 100.0;
float h = Texture2DSample(Tex, TexSampler, P.yz * float2(1, -1) * t).r * w.x
        + Texture2DSample(Tex, TexSampler, P.xz * float2(1, -1) * t).r * w.y
        + Texture2DSample(Tex, TexSampler, P.xy * t).r * w.z;
return h;
'''
NCODE = r'''
float3 w = pow(abs(N), Sharp); w /= max(w.x + w.y + w.z, 1e-4);
float t = Tile / 100.0;
float2 a = Texture2DSample(Tex, TexSampler, P.yz * float2(1, -1) * t).rg * 2 - 1;
float2 b = Texture2DSample(Tex, TexSampler, P.xz * float2(1, -1) * t).rg * 2 - 1;
float2 c = Texture2DSample(Tex, TexSampler, P.xy * t).rg * 2 - 1;
float2 xy = (a * w.x + b * w.y + c * w.z) * S;
return normalize(float3(xy, 1.0));
'''


def custom(m, code, names, otype, x, y):
    e = MEL.create_material_expression(m, unreal.MaterialExpressionCustom, x, y)
    e.set_editor_property('code', code)
    e.set_editor_property('output_type', otype)
    ins = []
    for n in names:
        ci = unreal.CustomInput(); ci.set_editor_property('input_name', n); ins.append(ci)
    e.set_editor_property('inputs', ins)
    return e


def build(m):
    m.set_editor_property('two_sided', True)
    m.set_editor_property('shading_model', unreal.MaterialShadingModel.MSM_CLOTH)

    def sp(name, val, x, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', val); return e

    def vp(name, col, x, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('default_value', unreal.LinearColor(*col)); return e

    def tp(name, path, x, y):
        e = MEL.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, x, y)
        e.set_editor_property('parameter_name', name); e.set_editor_property('texture', unreal.load_asset(path)); return e

    pos0 = MEL.create_material_expression(m, unreal.MaterialExpressionPreSkinnedPosition, -1900, 0)
    nrm0 = MEL.create_material_expression(m, unreal.MaterialExpressionPreSkinnedNormal, -1900, 100)
    if globals().get('G_VI', True):  # pre-skinned data computed in the vertex shader, interpolated to the pixel shader
        pos = MEL.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, -1750, 0)
        MEL.connect_material_expressions(pos0, '', pos, '')
        nrm = MEL.create_material_expression(m, unreal.MaterialExpressionVertexInterpolator, -1750, 100)
        MEL.connect_material_expressions(nrm0, '', nrm, '')
    else:
        pos, nrm = pos0, nrm0
    tile = sp('Tile', 35.0, -1600, 200)
    sharp = sp('Sharp', 4.0, -1600, 300)
    ns = sp('NormalStrength', 0.6, -1600, 400)
    ntex = tp('NormalTex', TX + 'micro_knit_front_N', -1600, 500)
    htex = tp('HeightTex', TX + 'micro_knit_front_H', -1600, -200)
    ch = custom(m, HCODE, ['Tex', 'P', 'N', 'Tile', 'Sharp'], unreal.CustomMaterialOutputType.CMOT_FLOAT1, -1100, -200)
    for src, pin in ((htex, 'Tex'), (pos, 'P'), (nrm, 'N'), (tile, 'Tile'), (sharp, 'Sharp')):
        MEL.connect_material_expressions(src, '', ch, pin)
    cn = custom(m, NCODE, ['Tex', 'P', 'N', 'Tile', 'Sharp', 'S'], unreal.CustomMaterialOutputType.CMOT_FLOAT3, -1100, 300)
    for src, pin in ((ntex, 'Tex'), (pos, 'P'), (nrm, 'N'), (tile, 'Tile'), (sharp, 'Sharp'), (ns, 'S')):
        MEL.connect_material_expressions(src, '', cn, pin)
    MEL.connect_material_property(cn, '', unreal.MaterialProperty.MP_NORMAL)
    col = vp('Color', (0.42, 0.19, 0.2, 1), -800, -500)
    cv = sp('ColorVar', 0.3, -800, -100)
    one = MEL.create_material_expression(m, unreal.MaterialExpressionConstant, -800, -300)
    one.set_editor_property('r', 1.0)
    lc = MEL.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -600, -250)
    MEL.connect_material_expressions(one, '', lc, 'A'); MEL.connect_material_expressions(ch, '', lc, 'B'); MEL.connect_material_expressions(cv, '', lc, 'Alpha')
    mul = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, -400)
    MEL.connect_material_expressions(col, '', mul, 'A'); MEL.connect_material_expressions(lc, '', mul, 'B')
    fr = MEL.create_material_expression(m, unreal.MaterialExpressionFresnel, -600, -700)
    fr.set_editor_property('exponent', 3.0)
    fz = vp('Fuzz', (0.5, 0.35, 0.37, 1), -600, -850)
    sh = sp('Sheen', 0.0, -600, -950)
    f1 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -400, -750)
    MEL.connect_material_expressions(fr, '', f1, 'A'); MEL.connect_material_expressions(fz, '', f1, 'B')
    f2 = MEL.create_material_expression(m, unreal.MaterialExpressionMultiply, -300, -750)
    MEL.connect_material_expressions(f1, '', f2, 'A'); MEL.connect_material_expressions(sh, '', f2, 'B')
    add = MEL.create_material_expression(m, unreal.MaterialExpressionAdd, -150, -450)
    MEL.connect_material_expressions(mul, '', add, 'A'); MEL.connect_material_expressions(f2, '', add, 'B')
    MEL.connect_material_property(add, '', unreal.MaterialProperty.MP_BASE_COLOR)
    MEL.connect_material_property(fz, '', unreal.MaterialProperty.MP_SUBSURFACE_COLOR)
    MEL.connect_material_property(sp('Roughness', 0.9, -400, 300), '', unreal.MaterialProperty.MP_ROUGHNESS)
    MEL.connect_material_property(sp('Spec', 0.3, -400, 400), '', unreal.MaterialProperty.MP_SPECULAR)
    MEL.recompile_material(m)


if unreal.EditorAssetLibrary.does_asset_exist(P):
    m = unreal.load_asset(P)
    if globals().get('G_REBUILD'):
        MEL.delete_all_material_expressions(m); build(m); L.append('rebuilt')
    else:
        L.append('exists')
else:
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(MN, D, unreal.Material, unreal.MaterialFactoryNew())
    build(m); L.append('created')
print('\n'.join(L))
