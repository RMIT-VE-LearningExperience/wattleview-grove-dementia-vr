# H7 deferred FBX export of the R3N Face skeletal mesh (read-only; no asset change).
# One-shot Slate post-tick callback (as h6/imp.py). Result log -> h7/exp_face.txt. Do not retry on failure.
import unreal, os, traceback, sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
H7 = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/h7'
OUTF = os.path.join(H7, 'exp_face.txt')
DST = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/export/MariaElder_R3N_face.fbx'


def log(s):
    open(OUTF, 'a').write(s + '\n')


open(OUTF, 'w').write('queued\n')


def work():
    face = [c for c in animtest.actor('R3N').get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == 'Face'][0]
    mesh = face.get_editor_property('skeletal_mesh_asset')
    log('mesh %s' % mesh.get_path_name())
    if not os.path.isdir(os.path.dirname(DST)):
        os.makedirs(os.path.dirname(DST))
    opt = unreal.FbxExportOption()
    opt.set_editor_property('ascii', False)
    opt.set_editor_property('export_morph_targets', False)
    opt.set_editor_property('level_of_detail', False)
    opt.set_editor_property('vertex_color', False)
    opt.set_editor_property('collision', False)
    t = unreal.AssetExportTask()
    t.set_editor_property('object', mesh)
    t.set_editor_property('exporter', unreal.SkeletalMeshExporterFBX())
    t.set_editor_property('filename', DST)
    t.set_editor_property('automated', True)
    t.set_editor_property('prompt', False)
    t.set_editor_property('replace_identical', True)
    t.set_editor_property('options', opt)
    ok = unreal.Exporter.run_asset_export_task(t)
    log('result %s errors %s' % (ok, list(t.get_editor_property('errors') or [])))


holder = {}


def tick(dt):
    unreal.unregister_slate_post_tick_callback(holder['h'])
    try:
        work(); log('done')
    except Exception:
        log(traceback.format_exc())


holder['h'] = unreal.register_slate_post_tick_callback(tick)
