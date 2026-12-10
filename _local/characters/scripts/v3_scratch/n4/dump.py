import unreal, traceback
O=r'C:/Users/homie/Documents/Unreal Projects/WattleviewGrove/_local/characters/scripts/v3_scratch/data/n4/live_dump.txt'
L=[]
def gp(o,p):
    try: return o.get_editor_property(p)
    except Exception: return '-'
try:
    eas=unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    acts=eas.get_all_level_actors()
    for a in acts:
        lab=a.get_actor_label()
        if not lab.startswith(('Studio_','N3_','R3','AnimDriver','Tmp_','TMP_','G_','DressPH')): continue
        try:
            t=a.get_actor_location(); r=a.get_actor_rotation()
            s='%s [%s] loc(%.2f,%.2f,%.2f) rot(p%.2f y%.2f r%.2f) hiddenEd=%s'%(lab,a.get_class().get_name(),t.x,t.y,t.z,r.pitch,r.yaw,r.roll,a.is_temporarily_hidden_in_editor())
            for lc in a.get_components_by_class(unreal.LightComponent):
                c=gp(lc,'light_color')
                s+='\n   light %s int=%s units=%s col=(%s,%s,%s) useTemp=%s temp=%s shadow=%s visible=%s'%(lc.get_class().get_name(),gp(lc,'intensity'),gp(lc,'intensity_units'),getattr(c,'r','-'),getattr(c,'g','-'),getattr(c,'b','-'),gp(lc,'use_temperature'),gp(lc,'temperature'),gp(lc,'cast_shadows'),lc.is_visible())
                for p in ('attenuation_radius','source_radius','soft_source_radius','source_length','inner_cone_angle','outer_cone_angle','source_width','source_height','barn_door_angle','barn_door_length','specular_scale','affects_world'):
                    v=gp(lc,p)
                    if v!='-': s+=' %s=%s'%(p,v)
            for sl in a.get_components_by_class(unreal.SkyLightComponent):
                s+='\n   skylight int=%s source=%s cubemap=%s visible=%s'%(gp(sl,'intensity'),gp(sl,'source_type'),gp(sl,'cubemap'),sl.is_visible())
            if lab=='Studio_Capture':
                c=a.capture_component2d
                for p in ('fov_angle','projection_type','capture_source','primitive_render_mode','ortho_width','capture_every_frame','capture_on_movement'):
                    s+=' %s=%s'%(p,gp(c,p))
                rt=gp(c,'texture_target')
                s+=' rt=%s'%((gp(rt,'size_x'),gp(rt,'size_y'),gp(rt,'render_target_format')) if rt and rt!='-' else None)
            for sc in a.get_components_by_class(unreal.SkinnedMeshComponent):
                m=sc.get_skinned_asset(); ld=gp(sc,'leader_pose_component')
                ldn=ld.get_owner().get_actor_label()+'.'+ld.get_name() if ld and ld!='-' else None
                s+='\n   comp %s mesh=%s leader=%s visible=%s'%(sc.get_name(),m.get_path_name() if m else None,ldn,sc.is_visible())
                if isinstance(sc,unreal.SkeletalMeshComponent):
                    s+=' animMode=%s anim=%s'%(gp(sc,'animation_mode'),(lambda x: x.get_path_name() if x and x!='-' else x)(gp(gp(sc,'animation_data'),'anim_to_play') if gp(sc,'animation_data')!='-' else '-'))
                    s+=' animClass=%s'%gp(sc,'anim_class')
                    try: s+=' ppABP=%s'%sc.get_post_process_instance()
                    except Exception: pass
                if sc.get_name()=='Body' and lab.startswith('R3'):
                    try:
                        mi=sc.get_materials()[0]
                        s+='\n   bodymat0=%s mul=%s sat=%s'%(mi.get_name(),mi.get_vector_parameter_value('Basecolor Global Multiply'),mi.get_scalar_parameter_value('Basecolor Global Saturation'))
                    except Exception as e: s+=' materr %s'%e
            if lab=='Studio_PostProcess':
                s+=' enabled=%s unbound=%s'%(gp(a,'enabled'),gp(a,'unbound'))
            L.append(s)
        except Exception:
            L.append(lab+' ERR '+traceback.format_exc()[-300:])
    w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    L.append('world %s'%w.get_path_name())
except Exception:
    L.append(traceback.format_exc())
open(O,'w').write('\n'.join(L))
print('lines %d'%len(L))
