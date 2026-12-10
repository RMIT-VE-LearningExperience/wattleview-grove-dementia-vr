# H2 shots: same show-only list as h1/shot.py (Body + Face + grooms with an asset + panels).
# G_VIEWS [(file, az, dist, aim, aim_dz, cam_dz, height_cm)]; aim = 'head' (Face head socket) or 'eyes' (mid of FACIAL_L_Eye / FACIAL_R_Eye).
# Optional G_HIDE: list of component names on G_ACTOR to leave out of the show-only list (e.g. ['Hair']).
import unreal, sys, traceback, os, math
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3, studio
OUTD = globals().get('G_OUTD', r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/')
WARM = globals().get('G_WARM', 16)
ACT = globals().get('G_ACTOR', 'R3N')
HIDE = globals().get('G_HIDE', [])
LS = []
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
try:
    studio.prepare()
    a = animtest.actor(ACT)
    sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
    grooms = [g for g in a.get_components_by_class(unreal.GroomComponent) if g.groom_asset and g.get_name() not in HIDE]
    LS.append('grooms in list: %s' % [g.get_name() for g in grooms])
    F = sk['Face']
    pts = {'head': F.get_socket_location('head')}
    l, r_ = F.get_socket_location('FACIAL_L_Eye'), F.get_socket_location('FACIAL_R_Eye')
    pts['eyes'] = unreal.Vector((l.x + r_.x) / 2, (l.y + r_.y) / 2, (l.z + r_.z) / 2)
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
        for fn, az, dist, aimk, aim_dz, cam_dz, h in G_VIEWS:
            b = pts[aimk]
            aim = unreal.Vector(b.x, b.y, b.z + aim_dz)
            rr = math.radians(az)
            loc = unreal.Vector(aim.x + dist * math.cos(rr), aim.y + dist * math.sin(rr), aim.z + cam_dz)
            fov = v3.fov_for(h, dist)
            animtest.shoot(os.path.join(OUTD, fn), loc, aim, fov, warm=WARM)
            LS.append('shot %s az %s dist %s fov %.1f cam %s' % (fn, az, dist, fov, loc))
    finally:
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
except Exception:
    LS.append(traceback.format_exc())
print('\n'.join(LS)[-1500:])
