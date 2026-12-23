"""Assemble a rigged MetaHuman Character into a Blueprint actor.
run(path, name): Optimized pipeline, Medium quality (headset).

The build must NOT run directly in the MCP call. The connector runs Python
inside a task-graph task, and the DNA import then crashes the editor
("RecursionGuard == 1", TaskGraph.cpp:689, 2026-12-22). So run() only queues
the build; it starts on the next Slate tick. Read the editor log for the line
"BUILD OK" or "BUILD FAILED".
"""
import unreal, time, traceback


def _build(path, name, pipeline, quality):
    ss = unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem)
    ch = unreal.load_asset(path)
    added = False
    t = time.time()
    try:
        if not ss.is_object_added_for_editing(ch):
            added = ss.try_add_object_to_edit(ch)
        if not ss.can_build_meta_human(ch, True):
            print('BUILD FAILED', name, 'can_build_meta_human is False')
            return
        p = unreal.MetaHumanCharacterEditorBuildParameters()
        P = type(p.get_editor_property('pipeline_type'))
        Q = type(p.get_editor_property('pipeline_quality'))
        for k, v in {'pipeline_type': getattr(P, pipeline),
                     'pipeline_quality': getattr(Q, quality),
                     'absolute_build_path': '/Game/MetaHumans',
                     'name_override': name,
                     'common_folder_path': '/Game/MetaHumans/Common'}.items():
            p.set_editor_property(k, v)
        ss.build_meta_human(ch, p)
        n = len(unreal.EditorAssetLibrary.list_assets('/Game/MetaHumans/' + name, True))
        print('BUILD OK' if n else 'BUILD FAILED', name, n, 'assets', round(time.time() - t, 1), 's')
    except Exception:
        print('BUILD FAILED', name, traceback.format_exc())
    finally:
        if added:
            ss.remove_object_to_edit(ch)


def run(path, name, pipeline='OPTIMIZED', quality='MEDIUM'):
    box = {}

    def tick(_dt):
        unreal.unregister_slate_post_tick_callback(box['h'])
        _build(path, name, pipeline, quality)

    box['h'] = unreal.register_slate_post_tick_callback(tick)
    print('QUEUED', name)
