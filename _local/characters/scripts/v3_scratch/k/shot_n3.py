# N3 shots: perspective, studio panels + one actor's Body/Face (show-only list), other actor's Body/Face hidden.
# Globals: G_POSE (tag), G_ACTS (labels), G_VIEWS list of (name, yawoff, z, width, dist), optional G_OUTD
import unreal, sys, math, traceback, os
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
        for lab in G_ACTS:
            for o in ALL:
                for c in bf(o): c.set_visibility(o==lab, False)
            comp.clear_show_only_components()
            for c in bf(lab): comp.show_only_component(c)
            for p in PANELS:
                pa=animtest.actor(p)
                if pa: comp.show_only_component(pa.static_mesh_component)
            o=animtest.actor(lab).get_actor_location()
            for nm,off,z,wd,dist in G_VIEWS:
                ang=math.radians(22.2+off); zz=z+(o.z-6.0)
                fov=math.degrees(2*math.atan(wd/2.0/dist))
                loc=unreal.Vector(o.x+dist*math.cos(ang),o.y+dist*math.sin(ang),zz)
                animtest.shoot(OUTD+'N3_%s_%s_%s.png'%(G_POSE,lab,nm), loc, unreal.Vector(o.x,o.y,zz), fov, warm=10)
                LS.append('shot %s_%s_%s'%(G_POSE,lab,nm))
    finally:
        comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
        comp.clear_show_only_components()
        for o in ALL:
            for c in bf(o): c.set_visibility(True, False)
except Exception:
    LS.append(traceback.format_exc())
print('\n'.join(LS)[-800:])
