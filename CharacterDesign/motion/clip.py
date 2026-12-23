"""clip.py (Unreal): dark cinematic studio and the three shots of a person.
light(kind) sets the lights; frames(label,name,which,size,warm) renders frames of /Game/Stage1/Motion/AS_<name>_{Body,Face}: which = list of frame numbers (24 per second) or None for all."""
import unreal,studio,math,runpy,json,importlib
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py'); FPS=24
V=unreal.Vector
FRONT=90.   # the placed person looks to +Y; all places below are written for a person that looks to +X, then turned
def light(scale=1.0,sky=.22,key=1.0,rim=1.0,fill=1.0,keyz=215,back=1.0,wallx=-430):
    # soft shadows without grain (session only, not saved): more rays for each light
    for c in('r.Shadow.Virtual.SMRT.RayCountLocal 48','r.Shadow.Virtual.SMRT.SamplesPerRayLocal 16','r.Shadow.Virtual.SMRT.AdaptiveRayCount 0'): unreal.SystemLibrary.execute_console_command(None,c)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() in('Studio_Key','Studio_Fill','Studio_Rim','Studio_Rim2','Studio_Back'): unreal.EditorLevelLibrary.destroy_actor(a)
    # label, place, aim, candela, cone, source radius, colour. The person stands at 0,0 and looks to +X; +Y is the right side of the person in the picture from the front (camera left = +Y is to be seen in the test frame)
    for n,p,t,cd,cone,rad,c in(('Studio_Key',(210,-190,keyz),(0,0,130),62*key,46,55,(1,.86,.70)),('Studio_Fill',(260,260,150),(0,0,110),9*fill,48,90,(.72,.84,1)),('Studio_Rim',(-190,150,250),(0,0,130),70*rim,44,22,(1,.80,.58)),('Studio_Rim2',(-200,-170,220),(0,0,125),38*rim,44,22,(.70,.84,1)),('Studio_Back',(-230,0,20),(-300,0,150),7*back,70,40,(1,.88,.74))):
        l=studio._spawn(unreal.SpotLight,p,label=n); l.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(V(*p),V(*t)),False); k=l.light_component; k.set_mobility(unreal.ComponentMobility.MOVABLE); k.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); k.set_intensity(cd*scale); k.set_outer_cone_angle(cone); k.set_inner_cone_angle(cone*.45); k.set_editor_property('source_radius',rad); k.set_editor_property('attenuation_radius',2500.); k.set_light_color(unreal.LinearColor(*c,1.)); k.set_editor_property('use_temperature',False)
    studio.find_actor('Studio_Sky').light_component.set_intensity(sky); R=unreal.Rotator
    B=[(a,a.get_actor_location(),a.get_actor_rotation()) for a in(studio.find_actor(n) for n in('Studio_Key','Studio_Fill','Studio_Rim','Studio_Rim2','Studio_Back'))]+[(studio.find_actor(n),V(*p),R(pitch=q[0],yaw=q[1],roll=q[2])) for n,p,q in(('Studio_BackWall',(wallx,0,500),(90,0,0)),('Studio_WallLeft',(0,-1500,500),(0,0,90)),('Studio_WallRight',(0,1500,500),(0,0,-90)))]
    studio._turn_set(B,FRONT)
def pp(fstop,focus,near=12.):
    def f(k,loc,T):
        s=k.get_editor_property('post_process_settings'); d=focus if focus else (T-loc).length()-near   # near: cm in front of the aim point (12 = clothes, 3 = eyes)
        for n,v in(('depth_of_field_fstop',fstop),('depth_of_field_focal_distance',d),('depth_of_field_sensor_width',36.),('vignette_intensity',.45),('film_grain_intensity',0.),('bloom_intensity',.25)): s.set_editor_property('override_'+n,True); s.set_editor_property(n,v)
        k.set_editor_property('post_process_settings',s); k.set_editor_property('post_process_blend_weight',1.0)
    return f
sm=lambda x:x*x*(3-2*x)
def cam(shot,u,o=(0.,0.,0.)):
    """shot: dict(a=(from,to) angle, d=(..), z=(..) aim height, up camera above aim, x side aim, fov=(..))"""
    e=.35*u+.65*sm(u); q=lambda k,d=0.:(lambda v:v[0]+(v[1]-v[0])*e if isinstance(v,(tuple,list)) else v)(shot.get(k,d)); a=math.radians(q('a')+FRONT); T=V(q('x')+o[0],q('y')+o[1],q('z')+o[2]); d=q('d'); return (T.x+d*math.cos(a),T.y+d*math.sin(a),T.z+q('up')),(T.x,T.y,T.z),q('fov')
def frames(label,name,shots,which=None,size=(1920,1080),warm=8,out=None):
    tk=None; js=R+'motion/data/track_%s.json'%name
    if any('track' in s for s in shots): tk=json.load(open(js))   # track=share: the aim follows the head by this share of its movement (perf.py writes the soft path)
    B='/Game/Stage1/Motion/AS_%s_Body'%name; F='/Game/Stage1/Motion/AS_%s_Face'%name; J=[]; i=0
    for s in shots:
        n=int(round((s['t'][1]-s['t'][0])*FPS))
        for k in range(n):
            if which is None or i in which:
                u=k/(n-1); t=s['t'][0]+k/FPS; g=min(int(round(t*tk['fps'])),len(tk['P'])-1) if tk else 0; o=[a*s.get('track',0.) for a in tk['P'][g]] if tk and s.get('track') else (0.,0.,0.); loc,T,fov=cam(s,u,o); J.append(dict(body=(B,t),face=(F,t),cam=(loc,T,fov),pp=pp(s.get('f',4.),None,s.get('near',12.)),out=(out or R+'Captures/clips/%s/'%name)+'%04d.png'%i))
            i+=1
    M['run'](label,J,size=size,warm=warm); print('FRAMES',len(J),'of',i)
