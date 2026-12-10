# P15 editor stills = A15 method (a15.py functions), output to clips/p15_pose, pose from LS_Clip24_v3m (or G_P15_LS).
# exec(open(r'.../p15/p15.py').read()); then p15_frame(f, part) with part 'lit' or 'mask'; p15_restore() at the end.
import unreal, builtins, json, os
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/a15/a15.py').read())
A15_OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/p15_pose'
P15_LS = globals().get('G_P15_LS', '/Game/_Local/Clip/LS_Clip24_v3m')
if not hasattr(builtins, 'P15_CAP0'):
    _c, _cc = a15_cap()
    builtins.P15_CAP0 = dict(loc=_c.get_actor_location(), rot=_c.get_actor_rotation(), fov=_cc.fov_angle,
                             proj=_cc.projection_type, ow=_cc.ortho_width, prm=_cc.primitive_render_mode,
                             sf=list(_cc.get_editor_property('show_flag_settings')), src=_cc.capture_source,
                             tt=_cc.texture_target, auto=_cc.get_editor_property('auto_calculate_ortho_planes'),
                             cef=_cc.get_editor_property('capture_every_frame'), com=_cc.get_editor_property('capture_on_movement'),
                             aprs=_cc.get_editor_property('always_persist_rendering_state'))


def p15_pose(f, ls_path=None):
    ls = unreal.load_asset(ls_path or P15_LS)
    lsl = unreal.LevelSequenceEditorBlueprintLibrary
    cur = lsl.get_current_level_sequence()
    if not cur or cur.get_path_name() != ls.get_path_name():
        lsl.open_level_sequence(ls)
    lsl.set_current_time(int(f)); lsl.refresh_current_level_sequence()
    return lsl.get_current_level_sequence().get_name()


def p15_frame(f, part='lit', pre='a'):
    p15_pose(f)
    jp = os.path.join(A15_OUT, 'f%d.json' % f)
    d = json.load(open(jp)) if os.path.exists(jp) else dict(meta=[])
    d['bones'] = a15_bones(f)
    names = []
    if part == 'lit':
        for v, az, dist in (('front', 0.0, 400.0), ('left', -90.0, 400.0), ('right', 90.0, 400.0), ('back', 180.0, 250.0)):
            names.append(a15_ortho('%s_f%d_%s' % (pre, f, v), az, dist=dist))
        names.append(a15_persp('%s_f%d_q3p' % (pre, f)))
    else:
        for v, az, dist in (('front', 0.0, 400.0), ('left', -90.0, 400.0), ('right', 90.0, 400.0), ('back', 180.0, 250.0)):
            names.append(a15_ortho('m_%s_f%d_%s' % (pre, f, v), az, lit=False, dist=dist))
    keep = {m['name']: m for m in d['meta']}
    for m in names: keep[m['name']] = m
    d['meta'] = list(keep.values())
    json.dump(d, open(jp, 'w'), indent=1)
    return [m['name'] for m in names]


def p15_restore():
    builtins.A15_CAP0 = builtins.P15_CAP0
    a15_restore_cap()
    c, cc = a15_cap(); o = builtins.P15_CAP0
    cc.set_editor_property('capture_every_frame', o['cef']); cc.set_editor_property('capture_on_movement', o['com'])
    cc.set_editor_property('always_persist_rendering_state', o['aprs'])
