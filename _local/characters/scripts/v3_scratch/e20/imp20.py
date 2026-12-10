# E20 copy of e18/imp17.py (paths only): v20b blouse FBX -> /Game/_Local/Garments/v20b/SKM_Maria_Blouse_v20
# E16 copy of e14/imp14.py for v16 garments (paths only). G_KIND Blouse|Cardigan|Trousers.
# Imports MariaElder_<kind>_v13.fbx on the R3N Body skeleton to /Game/_Local/Garments/v12/SKM_Maria_<kind>_v12.
# Runs in a one-shot Slate post-tick callback (a direct import in the MCP handler crashes). Result -> h4/imp_<kind>.txt
import unreal, os, traceback
H4 = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/e20'
SRC_DIR = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/export/garments/v20b'
KIND = G_KIND
DST = '/Game/_Local/Garments/v20b'
NAME = 'SKM_Maria_%s_v20' % KIND
OUTF = os.path.join(H4, 'imp20_%s.txt' % KIND)
SKEL = unreal.load_asset('/Game/_Local/N4/SKM_R3N_Body_SeamFixW').get_editor_property('skeleton')


def log(s):
    open(OUTF, 'a').write(s + '\n')


open(OUTF, 'w').write('queued skel=%s\n' % SKEL.get_path_name())


def work():
    if unreal.EditorAssetLibrary.does_asset_exist(DST + '/' + NAME):
        log('exists, no import'); return
    ui = unreal.FbxImportUI()
    ui.set_editor_property('import_mesh', True)
    ui.set_editor_property('import_as_skeletal', True)
    ui.set_editor_property('mesh_type_to_import', unreal.FBXImportType.FBXIT_SKELETAL_MESH)
    ui.set_editor_property('skeleton', SKEL)
    ui.set_editor_property('import_animations', False)
    ui.set_editor_property('create_physics_asset', False)
    ui.set_editor_property('import_materials', False)
    ui.set_editor_property('import_textures', False)
    sk = ui.skeletal_mesh_import_data
    sk.set_editor_property('import_uniform_scale', 1.0)
    sk.set_editor_property('convert_scene', True)
    sk.set_editor_property('force_front_x_axis', False)
    sk.set_editor_property('import_morph_targets', False)
    if KIND == 'Footwear':
        sk.set_editor_property('normal_import_method', unreal.FBXNormalImportMethod.FBXNIM_COMPUTE_NORMALS)
        sk.set_editor_property('normal_generation_method', unreal.FBXNormalGenerationMethod.MIKK_T_SPACE)
    t = unreal.AssetImportTask()
    t.set_editor_property('filename', os.path.join(SRC_DIR, 'MariaElder_%s_v20.fbx' % KIND))
    t.set_editor_property('destination_path', DST)
    t.set_editor_property('destination_name', NAME)
    t.set_editor_property('automated', True)
    t.set_editor_property('replace_existing', False)
    t.set_editor_property('save', False)
    t.set_editor_property('options', ui)
    t.set_editor_property('factory', unreal.FbxFactory())
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    log('imported %s' % list(t.get_editor_property('imported_object_paths')))


holder = {}


def tick(dt):
    unreal.unregister_slate_post_tick_callback(holder['h'])
    try:
        work(); log('done')
    except Exception:
        log(traceback.format_exc())


holder['h'] = unreal.register_slate_post_tick_callback(tick)
