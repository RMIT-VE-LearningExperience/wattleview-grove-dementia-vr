import unreal
O=[]
def w(*a): O.append(' '.join(str(x) for x in a))
eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
try:
    w('world', unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
except Exception as e: w('world err', e)
for a in eas.get_all_level_actors():
    L=a.get_actor_label()
    if not (L.startswith(('R3','AnimDriver','TMP_','G_','Studio','Tmp_','DressPH')) or isinstance(a,unreal.Light)): continue
    p=a.get_actor_location(); r=a.get_actor_rotation()
    w('ACTOR',L,a.get_class().get_name(),'loc',round(p.x,2),round(p.y,2),round(p.z,2),'rot',round(r.pitch,1),round(r.yaw,1),round(r.roll,1),'hidEd',a.is_temporarily_hidden_in_editor(),'hidGame',a.is_hidden_ed())
    for c in a.get_components_by_class(unreal.SceneComponent):
        line=['  C',c.get_name(),c.get_class().get_name(),'vis',c.is_visible()]
        if isinstance(c,unreal.SkinnedMeshComponent):
            m=c.get_skinned_asset(); line+=['mesh',m.get_path_name() if m else None]
            try:
                lp=c.get_editor_property('leader_pose_component'); line+=['leader',(lp.get_owner().get_actor_label()+'.'+lp.get_name()) if lp else None]
            except Exception as e: line+=['leaderErr']
            if isinstance(c,unreal.SkeletalMeshComponent):
                line+=['mode',c.get_animation_mode()]
            for i in range(c.get_num_materials()):
                mt=c.get_material(i)
                if mt is None: continue
                s='    M%d %s %s'%(i,mt.get_class().get_name(),mt.get_path_name())
                w(*line) if line else None; line=None
                w(s)
                if isinstance(mt,unreal.MaterialInstanceDynamic):
                    par=mt.get_editor_property('parent')
                    w('      parent',par.get_path_name() if par else None)
                    try:
                        for pv in mt.get_editor_property('scalar_parameter_values'): w('      S',pv.parameter_info.name,round(pv.parameter_value,4))
                        for pv in mt.get_editor_property('vector_parameter_values'): v=pv.parameter_value; w('      V',pv.parameter_info.name,round(v.r,3),round(v.g,3),round(v.b,3),round(v.a,3))
                        for pv in mt.get_editor_property('texture_parameter_values'): w('      T',pv.parameter_info.name,pv.parameter_value.get_path_name() if pv.parameter_value else None)
                    except Exception as e: w('      perr',e)
        if isinstance(c,unreal.LightComponent):
            line+=['int',round(c.get_editor_property('intensity'),3),'col',c.get_editor_property('light_color'),'shadow',c.get_editor_property('cast_shadows')]
            for k in ('attenuation_radius','source_radius','source_width','source_height'):
                try: line+=[k,round(c.get_editor_property(k),2)]
                except Exception: pass
        if isinstance(c,unreal.SceneCaptureComponent2D):
            line+=['fov',round(c.get_editor_property('fov_angle'),3),'tgt',c.get_editor_property('texture_target').get_path_name() if c.get_editor_property('texture_target') else None]
        if line: w(*line)
open(r'C:/Users/homie/AppData/Local/Temp/claude/f769517d8cedc871/67f20437-3f3f-45cc-b4f8-e2f1ca74ff19/scratchpad/v3/dump.txt','w').write('\n'.join(O))
