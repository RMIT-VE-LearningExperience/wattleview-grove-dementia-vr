# P16 editor stills (copy of P15 p15.py) = A15 method (a15.py functions), output to clips/p16_pose, pose from LS_Clip24_v3n (or G_P16_LS).
# exec(open(r'.../p15/p15.py').read()); then p16_frame(f, part) with part 'lit' or 'mask'; p16_restore() at the end.
import unreal, builtins, json, os
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/a15/a15.py').read())
A15_OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/p16_pose'
P16_LS = globals().get('G_P16_LS', '/Game/_Local/Clip/LS_Clip24_v3n')
if not hasattr(builtins, 'P16_CAP0'):
    _c, _cc = a15_cap()
    builtins.P16_CAP0 = dict(loc=_c.get_actor_location(), rot=_c.get_actor_rotation(), fov=_cc.fov_angle,
                             proj=_cc.projection_type, ow=_cc.ortho_width, prm=_cc.primitive_render_mode,
                             sf=list(_cc.get_editor_property('show_flag_settings')), src=_cc.capture_source,
                             tt=_cc.texture_target, auto=_cc.get_editor_property('auto_calculate_ortho_planes'),
                             cef=_cc.get_editor_property('capture_every_frame'), com=_cc.get_editor_property('capture_on_movement'),
                             aprs=_cc.get_editor_property('always_persist_rendering_state'))


def p16_pose(f, ls_path=None):
    ls = unreal.load_asset(ls_path or P16_LS)
    lsl = unreal.LevelSequenceEditorBlueprintLibrary
    cur = lsl.get_current_level_sequence()
    if not cur or cur.get_path_name() != ls.get_path_name():
        lsl.open_level_sequence(ls)
    lsl.set_current_time(int(f)); lsl.refresh_current_level_sequence()
    return lsl.get_current_level_sequence().get_name()


def p16_frame(f, part='lit', pre='a'):
    p16_pose(f)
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


def p16_restore():
    builtins.A15_CAP0 = builtins.P16_CAP0
    a15_restore_cap()
    c, cc = a15_cap(); o = builtins.P16_CAP0
    cc.set_editor_property('capture_every_frame', o['cef']); cc.set_editor_property('capture_on_movement', o['com'])
    cc.set_editor_property('always_persist_rendering_state', o['aprs'])


def p16_nape(f, tag='n', cz=128.0, ow=60.0, az=-90.0):
    # close left-profile nape still (ortho width ow cm, centre z cz)
    global A15_OW, A15_CZ
    p16_pose(f); o1, o2 = A15_OW, A15_CZ
    A15_OW, A15_CZ = ow, cz
    try:
        m = a15_ortho('nape_%s_f%d' % (tag, f), az, dist=400.0)
    finally:
        A15_OW, A15_CZ = o1, o2
    return m['name']


def p16_only(name, keep):
    # armpit show-only test, left ortho view; keep = subset of body/blouse/card
    c, cc = a15_cap(); body, face, gr = a15_parts()
    a15_show(True, True)
    cc.clear_show_only_components()
    m = {'body': body, 'blouse': animtest.actor('H4_Blouse').skeletal_mesh_component,
         'card': animtest.actor('H4_Cardigan').skeletal_mesh_component}
    for k in keep: cc.show_only_component(m[k])
    for p in A15_PANELS:
        pa = animtest.actor(p)
        if pa: cc.show_only_component(pa.static_mesh_component)
    cc.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC); cc.set_editor_property('ortho_width', A15_OW)
    p = os.path.join(A15_OUT, name + '.png')
    animtest.shoot(p, unreal.Vector(0.0, -400.0, A15_CZ), unreal.Vector(0.0, 0.0, A15_CZ), 19.0, warm=16)
    return name
