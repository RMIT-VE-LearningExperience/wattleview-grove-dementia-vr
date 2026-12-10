# E20 copy of e18/e18.py: A15_OUT = clips/e20_proofs, plus vneck and collar keys at the end.
# E16 stills: p16.py (A15 method) with output to clips/e18_proofs, plus close views.
# exec this file; then p16_frame(f) (5 lit views, same cameras as P16/A15), e16_close(f, key), p16_nape(f,'e16'), p16_restore().
import unreal, os, math, builtins
exec(open(r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/p16/p16.py').read())
A15_OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/e20_proofs'

# key: (az deg, ortho width cm, centre bone or None, centre offset (x,y,z) world, fixed centre if no bone)
E16_CLOSE = {
    'pitL': (-90.0, 45.0, 'upperarm_l', (0.0, 0.0, -9.0)),
    'pitLb': (-140.0, 45.0, 'upperarm_l', (0.0, 0.0, -9.0)),
    'pitR': (90.0, 45.0, 'upperarm_r', (0.0, 0.0, -9.0)),
    'pitRb': (140.0, 45.0, 'upperarm_r', (0.0, 0.0, -9.0)),
    'upback': (180.0, 70.0, 'spine_05', (0.0, 0.0, -8.0)),
    'upbackL': (-150.0, 70.0, 'spine_05', (0.0, 0.0, -8.0)),
    'underbust': (-35.0, 55.0, 'spine_03', (0.0, 0.0, 6.0)),
    'legsL': (-90.0, 120.0, None, (0.0, 0.0, 55.0)),
    'legsB': (180.0, 120.0, None, (0.0, 0.0, 55.0)),
}


def e16_ortho_at(name, az, ow, ctr, dist=200.0, warm=16):  # 200: the backdrop is behind her at -x
    c, cc = a15_cap()
    a15_show(True, True)
    cc.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
    cc.set_editor_property('ortho_width', ow)
    r = math.radians(az)
    loc = unreal.Vector(ctr.x + dist * math.cos(r), ctr.y + dist * math.sin(r), ctr.z)
    animtest.shoot(os.path.join(A15_OUT, name + '.png'), loc, ctr, 19.0, warm=warm)
    return name


def e16_settex(png):
    # transient hide mask on the Body MID (per actor, no asset); png None -> original flat white
    b = animtest.actor('R3N'); body = {c.get_name(): c for c in b.get_components_by_class(unreal.SkeletalMeshComponent)}['Body']
    mid = body.get_materials()[0]
    if png:
        t = unreal.RenderingLibrary.import_file_as_texture2d(animtest.world(), png); builtins.E16_PITTEX = t
    else:
        t = unreal.load_asset('/MetaHumanCharacter/Lookdev_UHM/Common/Textures/Placeholders/T_Flat_White_C')
    mid.set_texture_parameter_value('HideMaskTexture', t)
    return t.get_path_name()


def e16_close_only(f, key, keep, tag='only'):
    # same framing as e16_close, show-only subset of body/blouse/card
    p16_pose(f)
    az, ow, bone, off = E16_CLOSE[key]
    body, face, gr = a15_parts(); v = body.get_socket_location(bone)
    ctr = unreal.Vector(v.x + off[0], v.y + off[1], v.z + off[2])
    c, cc = a15_cap(); a15_show(True, True); cc.clear_show_only_components()
    m = {'body': body, 'blouse': animtest.actor('H4_Blouse').skeletal_mesh_component,
         'card': animtest.actor('H4_Cardigan').skeletal_mesh_component}
    for k in keep: cc.show_only_component(m[k])
    cc.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC); cc.set_editor_property('ortho_width', ow)
    r = math.radians(az); loc = unreal.Vector(ctr.x + 400 * math.cos(r), ctr.y + 400 * math.sin(r), ctr.z)
    name = '%s_%s_%s_f%d' % (tag, '+'.join(keep), key, f)
    animtest.shoot(os.path.join(A15_OUT, name + '.png'), loc, ctr, 19.0, warm=16)
    return name


def e16_close(f, key, tag='e16'):
    p16_pose(f)
    az, ow, bone, off = E16_CLOSE[key]
    if bone:
        body, face, gr = a15_parts(); v = body.get_socket_location(bone)
        ctr = unreal.Vector(v.x + off[0], v.y + off[1], v.z + off[2])
    else:
        ctr = unreal.Vector(off[0], off[1], off[2])
    return e16_ortho_at('%s_%s_f%d' % (tag, key, f), az, ow, ctr)

# E20 additions: E18 vneck key and collar close views at f240 (her left = negative az).
E16_CLOSE['vneck'] = (0.0, 45.0, 'spine_05', (0.0, 0.0, -14.0))
E16_CLOSE['col_front'] = (0.0, 30.0, 'neck_01', (0.0, 0.0, -3.0))
E16_CLOSE['col_q3l'] = (-45.0, 30.0, 'neck_01', (0.0, 0.0, -3.0))
E16_CLOSE['col_q3r'] = (45.0, 30.0, 'neck_01', (0.0, 0.0, -3.0))
E16_CLOSE['col_back'] = (180.0, 30.0, 'neck_01', (0.0, 0.0, -3.0))
