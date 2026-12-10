# globals: G_TAG, G_VIEWS = list of (name, yawoff, z, width)
import unreal, sys, json, math, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3
H=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/v3h/'
D=H+'frames/'
L=[]
try:
    r3=animtest.actor('R3')
    v3.ensure_capture()
    cap=animtest.actor('Studio_Capture'); comp=cap.capture_component2d
    keep=[c for c in r3.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() in ('Body','Face')]
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.set_editor_property('projection_type', unreal.CameraProjectionMode.ORTHOGRAPHIC)
    try:
        comp.clear_show_only_components()
        for c in keep: comp.show_only_component(c)
        for nm,off,z,wd,cx,cy in G_VIEWS:
            a=math.radians(22.2+off)
            loc=(cx+800*math.cos(a),cy+800*math.sin(a),z)
            comp.set_editor_property('ortho_width', wd)
            animtest.shoot(D+G_TAG+'_'+nm+'.png', unreal.Vector(*loc), unreal.Vector(cx,cy,z), 90.0)
            L.append('shot '+G_TAG+'_'+nm)
    finally:
        comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
except Exception:
    L.append(traceback.format_exc())
open(H+'log.txt','a').write('\n'.join(L)+'\n')
