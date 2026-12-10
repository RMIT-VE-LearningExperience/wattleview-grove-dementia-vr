# N5 tone shots (copy of n4/shot.py, prefix N5_): show-only R3N Body/Face + studio panels. Globals: G_TAG, G_VIEWS [(name,(loc),(aim),fov)]
import unreal, sys, traceback, os
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, v3
OUTD=globals().get('G_OUTD', r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/')
LS=[]
PANELS=('Studio_Floor','Studio_BackWall','Studio_WallLeft','Studio_WallRight')
ALL=('R3','R3N','R3N_B')
def bf(lab):
    a=animtest.actor(lab)
    return [c for c in a.get_components_by_class(unreal.PrimitiveComponent) if c.get_name() in ('Body','Face')] if a else []
try:
    v3.ensure_capture()
    cap=animtest.actor('Studio_Capture'); comp=cap.capture_component2d
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.set_editor_property('projection_type', unreal.CameraProjectionMode.PERSPECTIVE)
    try:
        for o in ALL:
            for c in bf(o): c.set_visibility(o=='R3N', False)
        comp.clear_show_only_components()
        for c in bf('R3N'): comp.show_only_component(c)
        for p in PANELS:
            pa=animtest.actor(p)
            if pa: comp.show_only_component(pa.static_mesh_component)
        for nm,loc,aim,fov in G_VIEWS:
            fn=OUTD+'N5_%s_%s.png'%(G_TAG,nm)
            animtest.shoot(fn, unreal.Vector(*loc), unreal.Vector(*aim), fov, warm=10)
            LS.append('shot '+fn)
    finally:
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
        for o in ALL:
            for c in bf(o): c.set_visibility(True, False)
except Exception:
    LS.append(traceback.format_exc())
print('\n'.join(LS)[-800:])
