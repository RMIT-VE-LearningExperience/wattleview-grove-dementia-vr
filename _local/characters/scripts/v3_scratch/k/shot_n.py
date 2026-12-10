# N2 shots of the R3N actor (ortho, Body+Face only). Globals: G_SHOT (tag or None), G_VIEWS list of (name,yawoff,z,width), then optional G_TAG/G_SET for the NEXT case (set AFTER the shots).
import unreal, sys, math, traceback, os
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3
_K=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/k/'
FR=_K+'n2/frames/'; os.makedirs(FR, exist_ok=True)
LS=[]
if G_SHOT:
    try:
        a=animtest.actor('R3N'); o=a.get_actor_location()
        v3.ensure_capture()
        cap=animtest.actor('Studio_Capture'); comp=cap.capture_component2d
        keep=[c for c in a.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() in ('Body','Face')]
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
        comp.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
        try:
            comp.clear_show_only_components()
            for c in keep: comp.show_only_component(c)
            for nm,off,z,wd in G_VIEWS:
                ang=math.radians(22.2+off); cx,cy=o.x,o.y; zz=z+(o.z-6.0)
                comp.set_editor_property('ortho_width', wd)
                animtest.shoot(FR+'%s_%s.png'%(G_SHOT,nm), unreal.Vector(cx+800*math.cos(ang),cy+800*math.sin(ang),zz), unreal.Vector(cx,cy,zz), 90.0)
                LS.append('shot %s_%s'%(G_SHOT,nm))
        finally:
            comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
            comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
            comp.clear_show_only_components()
    except Exception:
        LS.append(traceback.format_exc())
print('\n'.join(LS)[-600:])
if globals().get('G_SET') is not None:
    exec(open(_K+'n2_set.py').read())
