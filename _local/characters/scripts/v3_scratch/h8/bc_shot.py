# H8 step A3: one clip-camera shot with the capture source set to another buffer (default base colour), then restore.
# Needs the clip pose already set in a former call (LS_Clip24 set_current_time(F) + refresh).
# Globals: G_BC_F (clip frame, for the camera), G_BC_SRC (SceneCaptureSource name), G_BC_FILE (out path).
import unreal, sys, os, math, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, studio
CAM = {'start': dict(az=-38.0, dist=212.0, aim_dz=-4.5, cam_dz=-4.0, side=2.0),
       'end': dict(az=-8.0, dist=180.0, aim_dz=-3.0, cam_dz=-3.0, side=0.0), 'hfov': 19.0, 'n_clip': 312}
GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan')
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
F = int(globals().get('G_BC_F', 140))
SRC = getattr(unreal.SceneCaptureSource, globals().get('G_BC_SRC', 'SCS_BASE_COLOR'))
OUT = globals().get('G_BC_FILE')
L = []


def camera(i, eye):
    u = min(max(i / float(CAM['n_clip'] - 1), 0.0), 1.0); s = u * u * (3 - 2 * u)
    k = {key: CAM['start'][key] + (CAM['end'][key] - CAM['start'][key]) * s for key in CAM['start']}
    r = math.radians(k['az']); sd = k['side']
    fx, fy = -math.cos(r), -math.sin(r); ox, oy = sd * fy, -sd * fx
    aim = unreal.Vector(eye.x + ox, eye.y + oy, eye.z + k['aim_dz'])
    loc = unreal.Vector(aim.x + k['dist'] * math.cos(r), aim.y + k['dist'] * math.sin(r), eye.z + k['cam_dz'])
    return loc, aim


a = animtest.actor('R3N')
sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
face = sk['Face']
comp = animtest.actor('Studio_Capture').capture_component2d
orig = comp.get_editor_property('capture_source')
L.append('orig source %s' % orig)
try:
    studio.prepare()
    ps = [face.get_socket_location(b) for b in ('FACIAL_L_Eye', 'FACIAL_R_Eye')]
    eye = unreal.Vector((ps[0].x + ps[1].x) / 2, (ps[0].y + ps[1].y) / 2, (ps[0].z + ps[1].z) / 2)
    L.append('eye %.3f %.3f %.3f' % (eye.x, eye.y, eye.z))
    loc, aim = camera(F, eye)
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.clear_show_only_components()
    for c in (sk['Body'], sk['Face']): comp.show_only_component(c)
    for g in a.get_components_by_class(unreal.GroomComponent):
        if g.groom_asset: comp.show_only_component(g)
    for lab in GAR: comp.show_only_component(animtest.actor(lab).skeletal_mesh_component)
    for p in PANELS:
        pa = animtest.actor(p)
        if pa: comp.show_only_component(pa.static_mesh_component)
    # animtest.shoot forces FINAL_COLOR_LDR; do the same steps here with SRC
    animtest.shoot(OUT + '.tmp.png', loc, aim, CAM['hfov'], warm=1)  # sets rt, fov, transform
    os.remove(OUT + '.tmp.png')
    comp.set_editor_property('capture_source', SRC)
    for _ in range(16): comp.capture_scene()
    d, f = os.path.split(OUT)
    if os.path.exists(OUT): os.remove(OUT)
    unreal.RenderingLibrary.export_render_target(animtest.world(), animtest._rt['rt'], d, f)
    L.append('shot %s src %s' % (OUT, SRC))
except Exception:
    L.append(traceback.format_exc())
finally:
    comp.set_editor_property('capture_source', orig)
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
    comp.clear_show_only_components()
    L.append('restored source %s' % comp.get_editor_property('capture_source'))
print('\n'.join(L))
