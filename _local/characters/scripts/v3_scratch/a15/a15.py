# A15 posture/proportion audit helpers (read-only audit; no asset save).
# exec(open(r'.../v3_scratch/a15/a15.py').read()) defines functions; nothing runs at import except A15_CAP0 capture.
# Pose path = clip v4 path: LS_Clip24 (24 fps, RT_AS_RelaxedIdle_R3_v3k, section 0-312) at frame f.
import unreal, sys, os, math, json, builtins
S = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts'
sys.path.insert(0, S)
import animtest
A15_OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/a15_audit'
A15_GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan', 'H4_Footwear')
A15_PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
A15_OW = 320.0          # ortho width cm -> 1920 px: 0.16667 cm/px; frame height 180 cm
A15_CZ = 88.0           # ortho camera centre z
A15_BONES = ('root', 'pelvis', 'spine_01', 'spine_03', 'spine_05', 'neck_01', 'neck_02', 'head',
             'clavicle_l', 'clavicle_r', 'upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r',
             'thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r', 'ball_l', 'ball_r')
for s_ in ('l', 'r'):
    A15_BONES += tuple('%s_%s' % (b, s_) for b in ('index_metacarpal', 'index_01', 'index_02', 'index_03',
                                                     'middle_metacarpal', 'middle_01', 'middle_02', 'middle_03',
                                                     'pinky_metacarpal', 'pinky_01', 'thumb_01'))
A15_FACE = ('head', 'FACIAL_L_Ear', 'FACIAL_R_Ear', 'FACIAL_C_UnderChin', 'FACIAL_C_Jaw', 'FACIAL_L_Eye', 'FACIAL_R_Eye')


def a15_cap():
    c = animtest.actor('Studio_Capture'); return c, c.capture_component2d


if not hasattr(builtins, 'A15_CAP0'):
    _c, _cc = a15_cap()
    builtins.A15_CAP0 = dict(loc=_c.get_actor_location(), rot=_c.get_actor_rotation(), fov=_cc.fov_angle,
                             proj=_cc.projection_type, ow=_cc.ortho_width, prm=_cc.primitive_render_mode,
                             sf=list(_cc.get_editor_property('show_flag_settings')), src=_cc.capture_source,
                             tt=_cc.texture_target, auto=_cc.get_editor_property('auto_calculate_ortho_planes'))


def a15_parts():
    a = animtest.actor('R3N')
    sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
    gr = [g for g in a.get_components_by_class(unreal.GroomComponent) if g.groom_asset]
    return sk['Body'], sk['Face'], gr


def a15_pose(f):
    ls = unreal.load_asset('/Game/_Local/Clip/LS_Clip24')
    lsl = unreal.LevelSequenceEditorBlueprintLibrary
    cur = lsl.get_current_level_sequence()
    if not cur or cur.get_path_name() != ls.get_path_name():
        lsl.open_level_sequence(ls)
    lsl.set_current_time(int(f)); lsl.refresh_current_level_sequence()
    return lsl.get_current_level_sequence().get_name()


def a15_show(cardigan=True, lit=True):
    c, cc = a15_cap()
    body, face, gr = a15_parts()
    cc.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    cc.clear_show_only_components()
    cc.show_only_component(body); cc.show_only_component(face)
    if lit:
        for g in gr: cc.show_only_component(g)
        for p in A15_PANELS:
            pa = animtest.actor(p)
            if pa: cc.show_only_component(pa.static_mesh_component)
    for l in A15_GAR:
        if l == 'H4_Cardigan' and not cardigan: continue
        cc.show_only_component(animtest.actor(l).skeletal_mesh_component)
    sf = [] if lit else [unreal.EngineShowFlagsSetting(show_flag_name=n, enabled=False)
                         for n in ('Lighting', 'Fog', 'AmbientOcclusion', 'Bloom', 'EyeAdaptation')]
    cc.set_editor_property('show_flag_settings', sf)


def a15_ortho(name, az, cardigan=True, lit=True, dist=400.0, warm=16):
    c, cc = a15_cap()
    a15_show(cardigan, lit)
    cc.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
    cc.set_editor_property('ortho_width', A15_OW)
    r = math.radians(az)
    loc = unreal.Vector(dist * math.cos(r), dist * math.sin(r), A15_CZ)
    aim = unreal.Vector(0.0, 0.0, A15_CZ)
    p = os.path.join(A15_OUT, name + '.png')
    if lit:
        animtest.shoot(p, loc, aim, 19.0, warm=warm)
    else:  # mask pass: world normal buffer, background black
        animtest.shoot(p, loc, aim, 19.0, warm=0)
        cc.set_editor_property('capture_source', globals().get('A15_MSRC', unreal.SceneCaptureSource.SCS_BASE_COLOR))
        for _ in range(warm): cc.capture_scene()
        if os.path.exists(p): os.remove(p)
        unreal.RenderingLibrary.export_render_target(animtest.world(), cc.texture_target, A15_OUT, name + '.png')
        cc.set_editor_property('capture_source', unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    rv = c.get_actor_right_vector(); uv = c.get_actor_up_vector()
    return dict(name=name, kind='ortho', az=az, ow=A15_OW, cmpx=A15_OW / 1920.0, cam=[loc.x, loc.y, loc.z],
                right=[rv.x, rv.y, rv.z], up=[uv.x, uv.y, uv.z], cardigan=cardigan, lit=lit)


def a15_persp(name, cardigan=True, lit=True, warm=16):
    # clip v4 shot 1 start key (f0): az -25, dist 625, aim_z 83, cam_z 100, side 10, hfov 30
    c, cc = a15_cap()
    a15_show(cardigan, lit)
    cc.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
    az, dist, az_, cz, sd, hfov = -25.0, 625.0, 83.0, 100.0, 10.0, 30.0
    r = math.radians(az); fx, fy = -math.cos(r), -math.sin(r); ox, oy = sd * fy, -sd * fx
    aim = unreal.Vector(ox, oy, az_)
    loc = unreal.Vector(aim.x + dist * math.cos(r), aim.y + dist * math.sin(r), cz)
    p = os.path.join(A15_OUT, name + '.png')
    animtest.shoot(p, loc, aim, hfov, warm=warm)
    return dict(name=name, kind='persp', hfov=hfov, cam=[loc.x, loc.y, loc.z], aim=[aim.x, aim.y, aim.z])


def a15_bones(f):
    body, face, gr = a15_parts()
    d = {}
    for b in A15_BONES:
        if body.does_socket_exist(b):
            v = body.get_socket_location(b); d[b] = [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
    fd = {}
    for b in A15_FACE:
        if face.does_socket_exist(b):
            v = face.get_socket_location(b); fd[b] = [round(v.x, 3), round(v.y, 3), round(v.z, 3)]
    hq = body.get_socket_transform('head', unreal.RelativeTransformSpace.RTS_WORLD)
    ax = {k: [round(x, 4) for x in (v.x, v.y, v.z)] for k, v in (
        ('head_x', hq.rotation.get_axis_x()), ('head_y', hq.rotation.get_axis_y()), ('head_z', hq.rotation.get_axis_z()))}
    return dict(f=f, body=d, face=fd, head_axes=ax)


def a15_restore_cap():
    c, cc = a15_cap(); o = builtins.A15_CAP0
    cc.clear_show_only_components()
    cc.set_editor_property('primitive_render_mode', o['prm'])
    cc.set_editor_property('show_flag_settings', o['sf'])
    cc.set_editor_property('projection_type', o['proj'])
    cc.set_editor_property('ortho_width', o['ow'])
    cc.set_editor_property('fov_angle', o['fov'])
    cc.set_editor_property('capture_source', o['src'])
    cc.set_editor_property('texture_target', o['tt'])
    cc.set_editor_property('auto_calculate_ortho_planes', o['auto'])
    c.set_actor_location_and_rotation(o['loc'], o['rot'], False, False)
