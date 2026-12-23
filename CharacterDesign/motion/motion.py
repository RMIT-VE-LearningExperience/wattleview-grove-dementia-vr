"""motion.py (Unreal): frame-by-frame pictures of the placed and dressed person in motion.
run(label, jobs, size, warm): each job = dict(body=(anim,t), face=(anim,t) or None, cam=(loc,target,fov) or (angle,dist,height,fov), out=path, hook(job) = more objects to move with the pose).
film=True: one capture for each editor tick with edge smoothing and bounce light (Lumen); warm = ticks for each frame (first: ticks for the first frame of a shot, j['cut']).
Runs on the Slate tick (hair and clothes follow only after an editor tick). Writes Saved/motion.status when it ends."""
import unreal,studio,math,os,time
ROOT='/path/to/CharacterDesign'; ST=ROOT+'/Saved/motion.status'; A='/MetaHumanCharacter/Optional/Animation/'
IDLE_B=A+'TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle'; IDLE_F=A+'TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_f_idle'
WALK=A+'UEFNAnimPreset/Locomotion/AS_MH_Neutral_Walk_Loop_F'; ROM=A+'TemplateAnimations/Technical_Loops/BodyROM/mhc_body_rom_body'
_c={}
def load(p):
    if p not in _c: _c[p]=unreal.load_asset(p)
    return _c[p]
def comps(label):
    K={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}; return K['Body'],K['Face']
def start(label):
    b,f=comps(label)
    for c in(b,f):
        c.set_update_animation_in_editor(True); c.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    return b,f
_now={}
_base=[]
def play(c,key,anim,t):
    k=(c.get_path_name(),anim)
    if _now.get(key)!=k: c.play_animation(load(anim),False); _now[key]=k
    c.set_play_rate(0.0); c.set_position(t,False)
def pose(b,f,j):
    play(b,'b',*j['body'])
    if j.get('face'): f.set_leader_pose_component(None) if _now.get('lead') else None; _now['lead']=False; play(f,'f',*j['face'])
    else: f.set_leader_pose_component(b); _now['lead']=True; _now.pop('f',None)
def camera(label,b,j):
    c=j['cam']
    if len(c)==4:
        an,d,h,fov=c; fr=studio.find_actor(label).get_actor_rotation().yaw+90+an; p=b.get_socket_location('pelvis'); z0=studio.find_actor(label).get_actor_location().z; T=unreal.Vector(p.x,p.y,z0+h); r=math.radians(fr)
        if _now.get('turn')!=fr: studio._turn_set(_base,fr); _now['turn']=fr
        return unreal.Vector(T.x+d*math.cos(r),T.y+d*math.sin(r),T.z+d*.05),T,fov
    return unreal.Vector(*c[0]),unreal.Vector(*c[1]),c[2]
def film_flags(k):
    """the capture has its own settings: without these there is no bounce light and no edge smoothing"""
    F=[]
    for n in('AntiAliasing','TemporalAA','GlobalIllumination','LumenGlobalIllumination','LumenReflections','ScreenSpaceReflections','AmbientOcclusion','ContactShadows','DepthOfField','Bloom','EyeAdaptation','SubsurfaceScattering'):
        x=unreal.EngineShowFlagsSetting(); x.set_editor_property('show_flag_name',n); x.set_editor_property('enabled',n!='EyeAdaptation'); F.append(x)
    k.set_editor_property('show_flag_settings',F); s=k.get_editor_property('post_process_settings')
    for n,v in(('dynamic_global_illumination_method',unreal.DynamicGlobalIlluminationMethod.LUMEN),('reflection_method',unreal.ReflectionMethod.LUMEN),('lumen_surface_cache_resolution',1.),('lumen_scene_detail',2.),('lumen_final_gather_quality',2.),('lumen_final_gather_lighting_update_speed',1.),('auto_exposure_method',unreal.AutoExposureMethod.AEM_MANUAL),('auto_exposure_apply_physical_camera_exposure',False),('auto_exposure_bias',0.),('motion_blur_amount',0.)): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
    k.set_editor_property('post_process_settings',s); k.set_editor_property('post_process_blend_weight',1.)
def run(label,jobs,size=(540,960),warm=10,settle=2,film=False,first=40):
    unreal.SystemLibrary.collect_garbage(); studio.prepare(); b,f=start(label); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); _now.clear(); _now['lead']=True; _base[:]=[(a,a.get_actor_location(),a.get_actor_rotation()) for a in (studio.find_actor(n) for n in studio.TURNING) if a]
    cap=studio.find_actor('Studio_Capture') or studio._spawn(unreal.SceneCapture2D,(300,0,150),label='Studio_Capture'); k=cap.capture_component2d
    for n,v in(('capture_source',unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR),('capture_every_frame',False),('capture_on_movement',False),('always_persist_rendering_state',True)): k.set_editor_property(n,v)
    rt=unreal.RenderingLibrary.create_render_target2d(w,size[0],size[1],unreal.TextureRenderTargetFormat.RTF_RGBA8); k.set_editor_property('texture_target',rt)
    film_flags(k) if film else None; s=dict(i=0,n=0,t=time.time(),busy=False); open(ST,'w').write('RUN 0/%d'%len(jobs))
    def end(m): studio._turn_set(_base,0.0); unreal.unregister_slate_post_tick_callback(s['h']); k.set_editor_property('texture_target',None); open(ST,'w').write(m)
    def tick(dt):
        if s['busy']: return
        s['busy']=True
        try:
            if os.path.exists(ST+'.stop'): os.remove(ST+'.stop'); end('DONE stopped at %d'%s['i']); return
            if s['i']>=len(jobs): end('DONE %d in %.0f s'%(len(jobs),time.time()-s['t'])); return
            j=jobs[s['i']]
            if s['n']==0:
                pose(b,f,j)
                if j.get('hook'): j['hook'](j)
            s['n']+=1
            if s['n']<=settle+(8 if s['i']==0 else 0): unreal.EditorLevelLibrary.editor_invalidate_viewports(); return
            loc,T,fov=camera(label,b,j); cap.set_actor_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,T),False,False); k.set_editor_property('fov_angle',fov)
            if 'pp' in j: j['pp'](k,loc,T)
            if film:   # one capture for each editor tick, the pose stays the same
                k.capture_scene()
                if s['n']<settle+(8 if s['i']==0 else 0)+(first if s['i']==0 or j.get('cut') else warm): unreal.EditorLevelLibrary.editor_invalidate_viewports(); return
            else:
                for _ in range(warm): k.capture_scene()
            d,n=os.path.split(j['out']); os.makedirs(d,exist_ok=True); unreal.RenderingLibrary.export_render_target(w,rt,d,n); s['i']+=1; s['n']=0
            if s['i']%20==0: unreal.SystemLibrary.collect_garbage()
            if s['i']%10==0: open(ST,'w').write('RUN %d/%d'%(s['i'],len(jobs)))
        except Exception as e:
            import traceback; end('FAIL '+traceback.format_exc())
        finally: s['busy']=False
    s['h']=unreal.register_slate_post_tick_callback(tick); print('QUEUED',len(jobs))
