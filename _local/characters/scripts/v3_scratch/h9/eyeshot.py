# H9 close eye shot. Aim = G_ES_AIM (x,y,z) or the Face eye midpoint (if the sockets are off the origin).
# Camera at az G_ES_AZ (deg, 0 = front +X), dist G_ES_D cm, hfov G_ES_FOV. Show-only list = Maria + garments + grooms + panels.
import unreal, sys, os, math, traceback
sys.path.insert(0, r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts')
import animtest, studio
OUT = r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/drafts/animtest/' + G_ES_FILE
GAR = ('H4_Trousers', 'H4_Blouse', 'H4_Cardigan')
PANELS = ('Studio_Floor', 'Studio_BackWall', 'Studio_WallLeft', 'Studio_WallRight')
L = []
a = animtest.actor('R3N')
sk = {c.get_name(): c for c in a.get_components_by_class(unreal.SkeletalMeshComponent)}
comp = animtest.actor('Studio_Capture').capture_component2d
try:
    studio.prepare()
    ps = [sk['Face'].get_socket_location(b) for b in ('FACIAL_L_Eye', 'FACIAL_R_Eye')]
    eye = unreal.Vector((ps[0].x + ps[1].x) / 2, (ps[0].y + ps[1].y) / 2, (ps[0].z + ps[1].z) / 2)
    L.append('eye sockets mid %s' % eye)
    if globals().get('G_ES_AIM'):
        eye = unreal.Vector(*G_ES_AIM)
    r = math.radians(globals().get('G_ES_AZ', -15.0)); d = globals().get('G_ES_D', 70.0)
    loc = unreal.Vector(eye.x + d * math.cos(r), eye.y + d * math.sin(r), eye.z)
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_USE_SHOW_ONLY_LIST)
    comp.clear_show_only_components()
    for c in (sk['Body'], sk['Face']): comp.show_only_component(c)
    for g in a.get_components_by_class(unreal.GroomComponent):
        if g.groom_asset: comp.show_only_component(g)
    for lab in GAR: comp.show_only_component(animtest.actor(lab).skeletal_mesh_component)
    for p in PANELS:
        pa = animtest.actor(p)
        if pa: comp.show_only_component(pa.static_mesh_component)
    animtest.shoot(OUT, loc, eye, globals().get('G_ES_FOV', 16.0), warm=16)
    L.append('shot %s aim %s' % (OUT, eye))
except Exception:
    L.append(traceback.format_exc())
finally:
    comp.set_editor_property('primitive_render_mode', unreal.SceneCapturePrimitiveRenderMode.PRM_RENDER_SCENE_PRIMITIVES)
    comp.clear_show_only_components()
print('\n'.join(L))
