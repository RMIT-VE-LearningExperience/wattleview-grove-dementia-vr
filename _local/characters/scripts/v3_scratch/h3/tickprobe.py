# Probe: does set_current_time inside a Slate post-tick callback move the pose on later ticks?
import unreal, sys, json, time, builtins, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
L = unreal.LevelSequenceEditorBlueprintLibrary
MODE = globals().get('G_MODE', 'plain')
OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/tickprobe_%s.json' % MODE
drv = animtest.actor('AnimDriver').skeletal_mesh_component
st = {'n': 0, 'log': [], 't0': time.time()}


def setf(f):
    if MODE == 'params':
        p = unreal.MovieSceneSequencePlaybackParams()
        p.set_editor_property('frame', unreal.FrameTime(unreal.FrameNumber(int(f))))
        p.set_editor_property('update_method', unreal.UpdatePositionMethod.SCRUB)
        p.set_editor_property('position_type', unreal.MovieScenePositionType.FRAME)
        L.set_global_position(p)
    else:
        L.set_current_time(int(f))
    if MODE in ('force', 'params'):
        L.refresh_current_level_sequence()
        for m in ('refresh_bone_transforms', 'update_component_to_world'):
            if hasattr(drv, m): getattr(drv, m)()


def tick(dt):
    try:
        n = st['n']; st['n'] += 1
        if n == 0: setf(0)
        if n == 12: setf(276)
        st['log'].append((n, round(time.time() - st['t0'], 3), L.get_current_time(), round(drv.get_socket_location('head').y, 3)))
        if n >= 24:
            unreal.unregister_slate_post_tick_callback(builtins.PROBE_H)
            json.dump(st['log'], open(OUT, 'w'))
    except Exception:
        unreal.unregister_slate_post_tick_callback(builtins.PROBE_H)
        json.dump([traceback.format_exc()], open(OUT, 'w'))


builtins.PROBE_H = unreal.register_slate_post_tick_callback(tick)
print('probe', MODE)
