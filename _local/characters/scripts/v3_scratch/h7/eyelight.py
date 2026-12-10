# H7 eye light. One small spot light near the clip camera axis, above the lens line, between the START and END camera
# positions, aimed at the eye midpoint. Channel 1 only (Maria + garments are on 0+1; panels on 0 -> the wall gets no light).
# Globals: G_EL_MODE 'make' (spawn/position, intensity 0) | 'set' (G_EL_INT cd, G_EL_DIFF diffuse scale) | 'info'
# Eye points come from clips/v2_frames/frames_meta.json (f0 and f311). Camera math = clip_h6.py camera().
import unreal, json, math, traceback
import sys
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest
META = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/clips/v2_frames/frames_meta.json'
CAM = {'start': dict(az=-38.0, dist=212.0, aim_dz=-4.5, cam_dz=-4.0, side=2.0),
       'end': dict(az=-8.0, dist=180.0, aim_dz=-3.0, cam_dz=-3.0, side=0.0)}
LIFT = globals().get('G_EL_LIFT', 14.0)     # cm above the lens line
LABEL = 'H7_EyeLight'
L = []


def gdiff(lc):
    try:
        return lc.get_editor_property('diffuse_scale')
    except Exception:
        return 'n/a'


def cam(k, eye):
    r = math.radians(k['az']); sd = k['side']
    fx, fy = -math.cos(r), -math.sin(r)
    ox, oy = sd * fy, -sd * fx
    ax, ay = eye[0] + ox, eye[1] + oy
    return (ax + k['dist'] * math.cos(r), ay + k['dist'] * math.sin(r), eye[2] + k['cam_dz'])


try:
    mode = globals().get('G_EL_MODE', 'info')
    a = animtest.actor(LABEL)
    if mode == 'make':
        meta = {m['f']: m for m in json.load(open(META))}
        e0, e1 = meta[0]['eye'], meta[311]['eye']
        c0, c1 = cam(CAM['start'], e0), cam(CAM['end'], e1)
        eye = [(e0[i] + e1[i]) / 2 for i in range(3)]
        loc = unreal.Vector((c0[0] + c1[0]) / 2, (c0[1] + c1[1]) / 2, (c0[2] + c1[2]) / 2 + LIFT)
        tgt = unreal.Vector(*eye)
        rot = unreal.MathLibrary.find_look_at_rotation(loc, tgt)
        if a is None:
            a = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.SpotLight, loc, rot)
            a.set_actor_label(LABEL)
        a.set_actor_location_and_rotation(loc, rot, False, False)
        lc = a.spot_light_component
        lc.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        lc.set_intensity(0.0)
        lc.set_cast_shadows(False)
        lc.set_editor_property('source_radius', 1.0)
        lc.set_editor_property('soft_source_radius', 0.0)
        lc.set_editor_property('source_length', 0.0)
        lc.set_editor_property('outer_cone_angle', 9.0)
        lc.set_editor_property('inner_cone_angle', 4.0)
        lc.set_editor_property('attenuation_radius', 400.0)
        lc.set_light_color(unreal.LinearColor(1.0, 0.97, 0.93, 1.0))
        lc.set_lighting_channels(False, True, False)
        L.append('cams %s %s eye %s' % ([round(x, 2) for x in c0], [round(x, 2) for x in c1], [round(x, 2) for x in eye]))
    elif mode == 'set':
        lc = a.spot_light_component
        lc.set_intensity(float(G_EL_INT))
        if 'G_EL_DIFF' in globals():
            lc.set_editor_property('diffuse_scale', float(G_EL_DIFF))
    if a:
        lc = a.spot_light_component
        t = a.get_actor_transform()
        ch = lc.get_editor_property('lighting_channels')
        L.append('%s loc %s rot %s int %s units %s diff %s spec %s radius %s cone %s/%s shadows %s ch %d%d%d' % (
            LABEL, t.translation, t.rotation.rotator(), lc.intensity, lc.get_editor_property('intensity_units'),
            gdiff(lc),
            lc.get_editor_property('specular_scale'), lc.get_editor_property('source_radius'),
            lc.get_editor_property('inner_cone_angle'), lc.get_editor_property('outer_cone_angle'),
            lc.get_editor_property('cast_shadows'), ch.channel0, ch.channel1, ch.channel2))
    else:
        L.append('no ' + LABEL)
except Exception:
    L.append(traceback.format_exc())
print('\n'.join(L))
