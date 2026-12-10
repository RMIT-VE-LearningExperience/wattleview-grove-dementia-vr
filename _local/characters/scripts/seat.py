"""v3 seated test: write Control Rig keys straight into the CR section channels of LS_MariaAnimTest_Seat.

key('body_ctrl.Location.Z', 60, -30)  -- frame in display frames (30 fps).
"""
import unreal

SEQ = '/Game/_Local/AnimTest/LS_MariaAnimTest_Seat'
TPF = 800  # ticks per display frame (24000 / 30)


def section():
    seq = unreal.load_asset(SEQ)
    b = seq.find_binding_by_name('AnimDriver')
    return [x for t in b.get_tracks() for x in t.get_sections()
            if 'ControlRig' in x.get_class().get_name()][0]


_ch = {}


def chan(name):
    if not _ch:
        for c in section().get_all_channels():
            _ch[str(c.channel_name)] = c
    return _ch[name]


def key(name, frame, value, interp='auto'):
    c = chan(name)
    t = unreal.FrameNumber(int(frame * TPF))
    for k in c.get_keys():
        if k.get_time().frame_number.value == t.value:
            c.remove_key(k)
    k = c.add_key(t, float(value))
    try:
        k.set_interpolation_mode(unreal.RichCurveInterpMode.RCIM_CUBIC)
        k.set_tangent_mode(unreal.RichCurveTangentMode.RCTM_AUTO)
    except Exception:
        pass
    return k


def pose(frame, d):
    """d: {'ctrl': {'LZ': v, 'RX': v, ...}} L=Location R=Rotation, axis letter."""
    for ctrl, vals in d.items():
        for kk, v in vals.items():
            part = {'L': 'Location', 'R': 'Rotation'}[kk[0]]
            key('%s.%s.%s' % (ctrl, part, kk[1]), frame, v)


def clear():
    for c in section().get_all_channels():
        for k in list(c.get_keys()):
            c.remove_key(k)
    _ch.clear()
