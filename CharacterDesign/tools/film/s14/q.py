import unreal,studio
a=studio.find_actor('David_R2'); print('ACT',a, [x.get_actor_label() for x in unreal.EditorLevelLibrary.get_all_level_actors() if '_R2' in x.get_actor_label()])
tgt=a or studio.find_actor('Maria82_R2')
for c in tgt.get_components_by_class(unreal.SkeletalMeshComponent):
    m=c.get_skinned_asset()
    if not m: continue
    d={}
    for p in('post_process_anim_blueprint','post_process_anim_bp_lod_threshold'):
        try: d[p]=str(m.get_editor_property(p))
        except Exception as e: d[p]='?'+str(e)[:60]
    print('C',c.get_name(),m.get_path_name(),d,'disablePP',c.get_editor_property('disable_post_process_blueprint'),'mode',c.get_animation_mode(),'upd',c.get_editor_property('update_animation_in_editor'),'leader',c.get_editor_property('leader_pose_component') if hasattr(c,'leader_pose_component') else '')
for v in('r.ScreenPercentage','r.AntiAliasingMethod','r.TSR.History.ScreenPercentage','r.Lumen.ScreenProbeGather.DownsampleFactor','r.Shadow.Virtual.ResolutionLodBiasLocal','sg.GlobalIlluminationQuality','sg.ShadowQuality','r.HairStrands.Voxelization','r.DOF.TemporalAAQuality','r.SSGI.Quality','r.Lumen.HardwareRayTracing','r.RayTracing','r.SubsurfaceScattering','r.SSS.Quality','r.SSS.SampleSet','r.MegaLights.Allowed','r.SkinCache.CompileShaders'):
    print('V',v,unreal.SystemLibrary.get_console_variable_string_value(v))
