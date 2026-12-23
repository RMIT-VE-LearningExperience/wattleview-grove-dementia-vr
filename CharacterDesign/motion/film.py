"""film.py (Unreal): the film scenes. room(): Maria's room from the team's hospital set, with window light. Real lenses (Super 35 film back 23.76 x 13.365 mm).
shot = dict(t=(from,to) take time, p=(pos0,pos1), a=(aim0,aim1), mm=(..) or value, f=stop, focus=point or 'aim', hand=share of small movement, default .15 = a dolly; settle=True: the move comes to rest). Rule: slow, 4 to 9 cm per second, no zoom with travel. render(label,take,shots,which,size,warm,out,hook).
A take with hands on an object needs a good gate file (gate.py): without it the render stops here."""
import unreal,studio,math,runpy,json,importlib.util
R='/path/to/CharacterDesign/'; M=runpy.run_path(R+'motion/motion.py'); FPS=24; FB=23.76; V=unreal.Vector; TAG='Film'
E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); H='/Game/HospitalPack/'
def cvars():
    for c in('r.Shadow.Virtual.SMRT.RayCountLocal 24','r.Shadow.Virtual.SMRT.SamplesPerRayLocal 8','r.Shadow.Virtual.SMRT.AdaptiveRayCount 0','r.Shadow.Virtual.ResolutionLodBiasLocal -2','r.SSS.HalfRes 0','r.SkeletalMeshLODBias -10','r.DOF.Gather.RingCount 5','r.DOF.Scatter.MaxSpriteRatio .2'): unreal.SystemLibrary.execute_console_command(None,c)
def clear():
    [E.destroy_actor(a) for a in E.get_all_level_actors() if TAG in [str(t) for t in a.tags]]
def studio_off(off=True):
    for a in E.get_all_level_actors():
        n=a.get_actor_label()
        if n.startswith('Studio_') and n!='Studio_Capture':
            for c in a.get_components_by_class(unreal.PrimitiveComponent)+a.get_components_by_class(unreal.LightComponentBase): c.set_visibility(not off)
def mesh(path,p,yaw=0.,s=(1,1,1),label='',mat=None,pitch=0.,roll=0.):
    a=E.spawn_actor_from_object(unreal.load_asset(path),V(*p),unreal.Rotator(roll=roll,pitch=pitch,yaw=yaw)); a.set_actor_scale3d(V(*s)); a.tags=[TAG]; a.set_actor_label('Film_'+(label or path.split('/')[-1].split('.')[0]))
    if mat: [a.static_mesh_component.set_material(i,mat) for i in range(a.static_mesh_component.get_num_materials())]
    return a
def rect(p,t,cd,w,h,k=None,rgb=None,label='Key',barn=88.,radius=1500.,spec=1.,shadow=True):
    a=E.spawn_actor_from_class(unreal.RectLight,V(*p),unreal.MathLibrary.find_look_at_rotation(V(*p),V(*t))); a.tags=[TAG]; a.set_actor_label('Film_'+label); c=a.get_component_by_class(unreal.RectLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); c.set_intensity(cd); c.set_source_width(w); c.set_source_height(h); c.set_barn_door_angle(barn); c.set_attenuation_radius(radius); c.set_editor_property('specular_scale',spec); c.set_cast_shadows(shadow)
    if k: c.set_editor_property('use_temperature',True); c.set_temperature(k)
    if rgb: c.set_light_color(unreal.LinearColor(*rgb,1.))
    return a
def flat(name,rgb,rough=.8,emit=0.):
    p='/Game/Stage1/Film/'+name
    if unreal.EditorAssetLibrary.does_asset_exist(p): return unreal.load_asset(p)
    L=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty; m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Stage1/Film',unreal.Material,unreal.MaterialFactoryNew()); x=L.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-300,0); x.set_editor_property('constant',unreal.LinearColor(*rgb,1)); L.connect_material_property(x,'',P.MP_BASE_COLOR)
    c=L.create_material_expression(m,unreal.MaterialExpressionConstant,-300,200); c.set_editor_property('r',rough); L.connect_material_property(c,'',P.MP_ROUGHNESS)
    if emit: e=L.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-300,300); e.set_editor_property('constant',unreal.LinearColor(*[v*emit for v in rgb],1)); L.connect_material_property(e,'',P.MP_EMISSIVE_COLOR)
    L.recompile_material(m); unreal.EditorAssetLibrary.save_loaded_asset(m); return m
FB_='/Game/Fab/Modular_3D_hospital_environment/'
def graded(name,tex,sat=.6,tint=(.6,.6,.6),rough=1.,remake=False,maps=True):
    """film copy of a room material: same texture, less colour, darker, with its normal and roughness maps"""
    p='/Game/Stage1/Film/'+name; X=unreal.EditorAssetLibrary
    if X.does_asset_exist(p):
        if not remake: return unreal.load_asset(p)
        X.delete_asset(p)
    L=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty; m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(name,'/Game/Stage1/Film',unreal.Material,unreal.MaterialFactoryNew()); N=lambda c,x,y:L.create_material_expression(m,c,x,y); C=L.connect_material_expressions
    t=N(unreal.MaterialExpressionTextureSample,-900,0); t.set_editor_property('texture',unreal.load_asset(FB_+tex+'_BaseColor')); d=N(unreal.MaterialExpressionDesaturation,-600,0); f=N(unreal.MaterialExpressionConstant,-800,150); f.set_editor_property('r',1-sat); C(t,'RGB',d,''); C(f,'',d,'Fraction')
    k=N(unreal.MaterialExpressionConstant3Vector,-600,150); k.set_editor_property('constant',unreal.LinearColor(*tint,1)); u=N(unreal.MaterialExpressionMultiply,-350,0); C(d,'',u,'A'); C(k,'',u,'B'); L.connect_material_property(u,'',P.MP_BASE_COLOR)
    n=unreal.load_asset(FB_+tex+'_Normal') if X.does_asset_exist(FB_+tex+'_Normal') and maps else None; o=unreal.load_asset(FB_+tex+'_OcclusionRoughnessMetallic') if X.does_asset_exist(FB_+tex+'_OcclusionRoughnessMetallic') and maps else None
    if n: q=N(unreal.MaterialExpressionTextureSample,-900,300); q.set_editor_property('texture',n); q.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL); L.connect_material_property(q,'RGB',P.MP_NORMAL)
    if o: q=N(unreal.MaterialExpressionTextureSample,-900,600); q.set_editor_property('texture',o); q.set_editor_property('sampler_type',unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR if not o.get_editor_property('srgb') else unreal.MaterialSamplerType.SAMPLERTYPE_COLOR); r=N(unreal.MaterialExpressionConstant,-600,700); r.set_editor_property('r',rough); v=N(unreal.MaterialExpressionMultiply,-350,600); C(q,'G',v,'A'); C(r,'',v,'B'); L.connect_material_property(v,'',P.MP_ROUGHNESS)
    if not o: r=N(unreal.MaterialExpressionConstant,-350,600); r.set_editor_property('r',rough); L.connect_material_property(r,'',P.MP_ROUGHNESS)
    print(name,bool(n),bool(o)); L.recompile_material(m); X.save_loaded_asset(m); return m
def mats(remake=False):
    return dict(wall=graded('MF_Wall','Walls/hospital_Walls_1',.55,(.50,.485,.455),.7,remake,False),frame=graded('MF_Frame','Walls/Doorway_1',.55,(.50,.485,.455),.7,remake,False),door=graded('MF_Door','Door/Door_1',.55,(.46,.40,.35),.5,remake,False),wood=graded('MF_Wood','Table/Chairs_tables_1',.36,(.34,.31,.28),.5,remake,False),floor=graded('MF_Floor','Floor/Floors_1',.35,(.44,.42,.38),.35,remake,False))
def lamp(p,cd=9.):
    """bedside lamp: a warm practical light in the picture"""
    C='/Engine/BasicShapes/'; x,y,z=p; mesh(C+'Cylinder.Cylinder',(x,y,z+11),s=(.09,.09,.22),mat=flat('M_LampBase',(.30,.22,.15),.35),label='LampBase'); mesh(C+'Cylinder.Cylinder',(x,y,z+31),s=(.24,.24,.18),mat=flat('M_LampShade',(1.,.62,.30),emit=2.6),label='LampShade').static_mesh_component.set_cast_shadow(False)
    a=E.spawn_actor_from_class(unreal.PointLight,V(x,y,z+31)); a.tags=[TAG]; a.set_actor_label('Film_Lamp'); c=a.point_light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); c.set_intensity(cd); c.set_editor_property('use_temperature',True); c.set_temperature(2900); c.set_source_radius(9); c.set_attenuation_radius(500)
def room(bx=230,by=-340,lx=-370,door=130,remake=False):
    """person at 0,0 looks to +Y. Window wall on the person's left (+X), door wall behind."""
    clear(); studio_off(); cvars(); m=mats(remake); w,f=m['wall'],m['floor']
    for x in range(-500,501,200):
        for y in range(-900,901,200): mesh(H+'floor_tile_1',(x,y,-10),mat=f)
    mesh(H+'tile_wall',(door-350,by,0),s=(2.5,1,1),mat=w); mesh(H+'tile_wall',(door+200,by,0),mat=w)   # one long wall: no joint in the picture
    mesh(H+'tile_doorway_1',(door,by,0),mat=m['frame']); mesh(H+'door_2',(door+48,by+4,0),yaw=72,mat=m['door'])
    for y in range(by+100,900,200):
        if y in(by+300,by+500): a=mesh(H+'tile_window',(bx,y,0),yaw=90); a.static_mesh_component.set_material(0,w)
        else: mesh(H+'tile_wall',(bx,y,0),yaw=90,mat=w)
        mesh(H+'tile_wall',(lx,y,0),yaw=-90,mat=w)
    for x in range(-500,501,200): mesh(H+'tile_wall',(x,by-230,0),mat=w); mesh(H+'tile_wall',(x,900,0),yaw=180,mat=w)
    mesh('/Engine/BasicShapes/Plane.Plane',(0,150,252),s=(12,24,1),roll=180,mat=flat('M_Ceiling2',(.42,.40,.37)),label='Ceiling')
    mesh('/Engine/BasicShapes/Plane.Plane',(bx+260,60,160),s=(9,14,1),pitch=90,mat=flat('M_SkyCard',(.62,.78,1.),emit=6.),label='SkyCard')
    mesh(H+'cabinet_1',(-130,by+75,45),yaw=180,mat=m['wood']); lamp((-165,by+62,85))
    return m
def lights(key=74,fill=5.,back=1.,warm=1.,eye=3.2,slash=.55):
    """morning window from the person's left; warm lamp in the corridor; the camera side stays dark"""
    rect((205,95,190),(0,0,140),key,120,160,k=5900,label='Key',barn=58); rect((-300,330,170),(0,0,120),fill,160,160,k=6500,label='Fill',spec=.2)
    rect((130,-455,240),(130,-430,0),24*warm,110,60,k=3700,label='Corridor'); rect((-35,300,172),(0,0,168),eye,26,26,k=5600,label='Eye')
    rect((-200,-150,235),(-10,-6,140),9*back,60,60,k=4800,label='Hair',barn=50,spec=.6)
    if slash:   # low sun through the window on the back wall
        a=E.spawn_actor_from_class(unreal.SpotLight,V(660,250,330),unreal.MathLibrary.find_look_at_rotation(V(660,250,330),V(-60,-340,120))); a.tags=[TAG]; a.set_actor_label('Film_Sun'); c=a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units',unreal.LightUnits.CANDELAS); c.set_intensity(1500*slash); c.set_outer_cone_angle(22); c.set_inner_cone_angle(20); c.set_attenuation_radius(2500); c.set_editor_property('source_radius',7.); c.set_editor_property('use_temperature',True); c.set_temperature(4300)
        [x.static_mesh_component.set_cast_shadow(False) for x in E.get_all_level_actors() if x.get_actor_label()=='Film_SkyCard']
def outside(bx=230,r=None):
    """garden behind the windows (no shadow, so the sun keeps its form on the wall)"""
    import random; r=random.Random(7)
    for i in range(26):
        s=r.uniform(1.2,1.9); a=mesh('/Game/Stage1/Garden/SM_Fig',(bx+r.uniform(120,215),-430+i*38,r.uniform(-150,-95)+20*math.sin(i*.8)),yaw=r.uniform(0,360),s=(s*100,)*3,label='OutPlant'); a.static_mesh_component.set_cast_shadow(False)
    rect((bx+40,-60,420),(bx+170,-60,90),60,700,60,k=5200,label='OutL',radius=900.,spec=.2,shadow=False)
sm=lambda x:x*x*(3-2*x)
def noise(t,s): return sum(a*math.sin(2*math.pi*f*t+p+s*k) for a,f,p,k in((.55,.33,0.,1.7),(.30,.61,1.3,2.9),(.15,1.07,2.1,4.1)))
def lens(mm): return math.degrees(2*math.atan(FB/2/mm))
def cam(s,u,t):
    e=1-(1-u)**1.7 if s.get('settle') else u; q=lambda v:v if not isinstance(v,(tuple,list)) else v[0]+(v[1]-v[0])*e; p,a=[[x+(y-x)*e for x,y in zip(*s[k])] for k in('p','a')]; h=s.get('hand',.15); mm=q(s['mm']); d=math.dist(p,a)
    t=t*.5; p=[x+.35*h*noise(t,i) for i,x in enumerate(p)]; g=math.radians(.16*h)*d; a=[x+g*noise(t+9,i+5) for i,x in enumerate(a)]; return p,a,mm
def pp(s,fp):
    def f(k,loc,T):
        x=k.get_editor_property('post_process_settings'); n=(T-loc).normal(); d=(V(*fp)-loc).dot(n)
        for a,v in dict(depth_of_field_fstop=s.get('f',2.8),depth_of_field_focal_distance=d,depth_of_field_sensor_width=FB,depth_of_field_min_fstop=1.2,depth_of_field_blade_count=9,vignette_intensity=.28,film_grain_intensity=0.,bloom_intensity=.3,auto_exposure_bias=s.get('ev',0.),film_slope=.86,film_toe=.55,film_shoulder=.27,white_temp=s.get('wb',6000.)).items(): x.set_editor_property('override_'+a,True); x.set_editor_property(a,v)
        k.set_editor_property('post_process_settings',x)
    return f
def rack(p0,p1,t0,d=1.):
    """slow pull of the focus from p0 to p1"""
    return lambda t:tuple(a+(b-a)*sm(min(1,max(0,(t-t0)/d))) for a,b in zip(p0,p1))
def gate(take):
    s=importlib.util.spec_from_file_location('gate',R+'motion/gate.py'); g=importlib.util.module_from_spec(s); s.loader.exec_module(g); return g.ok(take)
def render(label,take,shots,which=None,size=(1920,1080),warm=6,first=40,out='/tmp/s15/film/',hook=None,held=True,face=True,ext=None):
    if held and not gate(take): raise RuntimeError('GATE: hands of take %s did not pass, no film'%take)
    B='/Game/Stage1/Motion/AS_%s_Body'%take; J=[]; i=0; last=None
    for s in shots:
        n=int(round((s['t'][1]-s['t'][0])*FPS))
        for k in range(n):
            if which is None or i in which:
                u=k/max(n-1,1); t=s['t'][0]+k/FPS; p,a,mm=cam(s,u,i/FPS); fp=s.get('focus') or s['a'][1]; fp=fp(t) if callable(fp) else fp
                J.append(dict(body=(B,t),face=(B.replace('Body','Face'),t) if face else None,cam=(p,a,lens(mm)),pp=pp(s,fp),hook=(lambda j,t=t:hook(t)) if hook else None,cut=last!=i-1 or k==0,out=out+'%04d.png'%i)); last=i
            i+=1
    M['run'](label,J,size=size,warm=warm,film=True,first=first); print('FRAMES',len(J),'of',i)
