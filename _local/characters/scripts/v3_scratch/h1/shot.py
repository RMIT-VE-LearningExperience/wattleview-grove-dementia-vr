# H1 proof shots: show-only = actor G_ACTOR Body + Face + every GroomComponent with a groom asset + studio panels.
# Globals: G_VIEWS [(file_name, az_deg, dist, aim_dz, cam_dz, height_cm)]; optional G_ACTOR (default 'R3N'), G_OUTD, G_WARM.
# az 0 = in front of her (+X), 90 = her +Y side, 180 = behind. Aim = Face 'head' socket + aim_dz.
# Calls studio.prepare() first (r.HairStrands.Simulation 0), else the scalp groom can be missing in a capture.
import unreal, sys, traceback, os, math
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3, studio
OUTD = globals().get('G_OUTD', r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/')
WARM = globals().get('G_WARM', 16)
ACT = globals().get('G_ACTOR', 'R3N')
LS = []
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
try:
    studio.prepare()
    a = animtest.actor(ACT)
    sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
    grooms = [g for g in a.get_components_by_class(unreal.GroomComponent) if g.groom_asset]
    LS.append('grooms in list: %s' % [g.get_name() for g in grooms])
    head = sk['Face'].get_socket_location('head')
    v3.ensure_capture()
    cap = animtest.actor('Studio_Capture'); comp = cap.capture_component2d
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
    try:
        comp.clear_show_only_components()
        for c in (sk['Body'], sk['Face']): comp.show_only_component(c)
        for g in grooms: comp.show_only_component(g)
        for p in PANELS:
            pa = animtest.actor(p)
            if pa: comp.show_only_component(pa.static_mesh_component)
        for fn, az, dist, aim_dz, cam_dz, h in G_VIEWS:
            aim = unreal.Vector(head.x, head.y, head.z + aim_dz)
            r = math.radians(az)
            loc = unreal.Vector(aim.x + dist * math.cos(r), aim.y + dist * math.sin(r), aim.z + cam_dz)
            fov = v3.fov_for(h, dist)
            path = os.path.join(OUTD, fn)
            animtest.shoot(path, loc, aim, fov, warm=WARM)
            LS.append('shot %s az %s dist %s fov %.1f' % (fn, az, dist, fov))
    finally:
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
except Exception:
    LS.append(traceback.format_exc())
print('\n'.join(LS)[-1500:])
