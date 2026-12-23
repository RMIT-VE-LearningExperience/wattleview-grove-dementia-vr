import unreal,studio,runpy,os
R='/path/to/CharacterDesign/'; c=runpy.run_path(R+'motion/clip.py'); M=c['M']; s=runpy.run_path(R+'motion/perf3.py',run_name='x')['SHOTS2']['David']; J=[]
def run2(label,jobs,size,warm):
    j=jobs[0]; b,f=M['start'](label); w=unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); studio.prepare(); cap=studio.find_actor('Studio_Capture'); k=cap.capture_component2d; rt=unreal.RenderingLibrary.create_render_target2d(w,size[0],size[1],unreal.TextureRenderTargetFormat.RTF_RGBA8); k.set_editor_property('texture_target',rt); M['pose'](b,f,j); st=dict(n=0); ST=R+'Saved/motion.status'; open(ST,'w').write('RUN')
    def tick(dt):
        st['n']+=1
        if st['n']<12: return
        loc,T,fov=M['camera'](label,b,j); cap.set_actor_location_and_rotation(loc,unreal.MathLibrary.find_look_at_rotation(loc,T),False,False); k.set_editor_property('fov_angle',fov); j['pp'](k,loc,T); k.capture_scene()
        if st['n']>=12+10: unreal.RenderingLibrary.export_render_target(w,rt,'/tmp/s14/r','f_0081.png'); unreal.unregister_slate_post_tick_callback(st['h']); k.set_editor_property('texture_target',None); open(ST,'w').write('DONE')
    st['h']=unreal.register_slate_post_tick_callback(tick)
g=c['frames'].__globals__; o=M['run']; g['M']=dict(M,run=lambda l,J,size,warm:run2(l,J,size,warm)); c['light'](scale=2.0,keyz=185,fill=4.5,rim=.3,sky=.5,back=1.6); c['frames']('David_R2','David3',s,[81],size=(3840,2160))
