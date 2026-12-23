"""Capture a virtual skin image (NORMAL) from a flat plane, because a canvas draw does not load its detail. run(name,type,dir)"""
import unreal
MEL=unreal.MaterialEditingLibrary; R=unreal.RenderingLibrary
def tex(name,typ):
    c=unreal.load_asset('/Game/MetaHumans/Src/'+name)
    return [t for k,t in c.synthesized_face_textures.items() if str(k).split('.')[-1].split(':')[0]==typ][0]
def setup(name,typ):
    sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_actor_label().startswith('TexPlane'): sub.destroy_actor(a)
    t=tex(name,typ)
    m=unreal.Material(outer=unreal.load_package('/Engine/Transient'),name='M_TexPlane_'+typ)
    m.set_editor_property('shading_model',unreal.MaterialShadingModel.MSM_UNLIT)
    s=MEL.create_material_expression(m,unreal.MaterialExpressionTextureSampleParameter2D,-400,0)
    s.set_editor_property('parameter_name','T'); s.set_editor_property('texture',t)
    s.set_editor_property('sampler_type',getattr(unreal.MaterialSamplerType,'SAMPLERTYPE_'+('VIRTUAL_' if t.get_editor_property('virtual_texture_streaming') else '')+('NORMAL' if typ=='NORMAL' else 'COLOR')))
    if typ=='NORMAL':
        k=MEL.create_material_expression(m,unreal.MaterialExpressionConstantBiasScale,-150,0); k.set_editor_property('bias',1.0); k.set_editor_property('scale',.5)
        MEL.connect_material_expressions(s,'RGB',k,''); MEL.connect_material_property(k,'',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    else: MEL.connect_material_property(s,'RGB',unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    MEL.recompile_material(m)
    p=sub.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,5000)); p.set_actor_label('TexPlane'); p.static_mesh_component.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Plane')); p.static_mesh_component.set_material(0,m)
    p.static_mesh_component.set_cast_shadow(False)
    q=sub.spawn_actor_from_class(unreal.SceneCapture2D,unreal.Vector(0,0,5100)); q.set_actor_label('TexPlaneCam'); q.set_actor_rotation(unreal.Rotator(roll=0,pitch=-90,yaw=-90),False)
    c=q.capture_component2d; c.set_editor_property('projection_type',unreal.CameraProjectionMode.ORTHOGRAPHIC); c.set_editor_property('ortho_width',100.0)
    c.set_editor_property('capture_source',unreal.SceneCaptureSource.SCS_SCENE_COLOR_HDR); c.set_editor_property('capture_every_frame',False); c.set_editor_property('capture_on_movement',False)
    w=p.get_world(); c.set_editor_property('texture_target',R.create_render_target2d(w,2048,2048,unreal.TextureRenderTargetFormat.RTF_RGBA8))
    return 'ok'
def shoot(out,fn,n=6):
    a=[x for x in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if x.get_actor_label()=='TexPlaneCam'][0]; c=a.capture_component2d
    for _ in range(n): c.capture_scene()
    R.export_render_target(a.get_world(),c.texture_target,out,fn); return fn
def clean():
    sub=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in sub.get_all_level_actors():
        if a.get_actor_label().startswith('TexPlane'): sub.destroy_actor(a)
