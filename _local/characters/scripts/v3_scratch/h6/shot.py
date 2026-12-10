# H6 copy of h5/shot.py (garment actors H4_* now carry v12 meshes).
# H5 proof shots = H4 shot.py with an explicit omit set (no persistent hide globals).
# Globals: G_VIEWS [(file, az, dist, aim_dz, cam_dz, height_cm[, body_socket])]; G_OMIT (set of 'Body' / garment labels
# left out of the show-only list for this call only; default empty). G_FOV_FIXED (optional HFOV deg instead of height fit).
import unreal, sys, traceback, os, math
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3, studio
OUTD = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/'
WARM = globals().get('G_WARM', 16)
OMIT = set(globals().get('G_OMIT', ()))
GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan')
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
LS = ['omit %s' % sorted(OMIT)]
try:
    studio.prepare()
    a = animtest.actor('R3N')
    sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
    grooms = [g for g in a.get_components_by_class(unreal.GroomComponent) if g.groom_asset]
    head = sk['Face'].get_socket_location('head')
    v3.ensure_capture()
    comp = animtest.actor('Studio_Capture').capture_component2d
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
    try:
        comp.clear_show_only_components()
        if 'Body' not in OMIT: comp.show_only_component(sk['Body'])
        if 'Face' not in OMIT: comp.show_only_component(sk['Face'])
        for g in grooms: comp.show_only_component(g)
        for lab in GAR:
            if lab in OMIT: continue
            comp.show_only_component(animtest.actor(lab).skeletal_mesh_component)
        for p in PANELS:
            pa = animtest.actor(p)
            if pa: comp.show_only_component(pa.static_mesh_component)
        for v in G_VIEWS:
            fn, az, dist, aim_dz, cam_dz, h = v[:6]
            base = sk['Body'].get_socket_location(v[6]) if len(v) > 6 else head
            aim = unreal.Vector(base.x, base.y, base.z + aim_dz)
            r = math.radians(az)
            loc = unreal.Vector(aim.x + dist * math.cos(r), aim.y + dist * math.sin(r), aim.z + cam_dz)
            fov = globals().get('G_FOV_FIXED') or v3.fov_for(h, dist)
            animtest.shoot(os.path.join(OUTD, fn), loc, aim, fov, warm=WARM)
            LS.append('shot %s az %s dist %s fov %.1f' % (fn, az, dist, fov))
    finally:
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
except Exception:
    LS.append(traceback.format_exc())
print('\n'.join(LS)[-1500:])
