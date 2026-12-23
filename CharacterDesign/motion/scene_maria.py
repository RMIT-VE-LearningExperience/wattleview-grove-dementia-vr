"""Maria, 0:00 of the script: by her chair, looks at the framed photograph; "Maria? Morning"; she turns, her eyes search the face of David."""
import unreal,runpy; F=runpy.run_path('/path/to/CharacterDesign/motion/film.py'); mesh=F['mesh']; H=F['H']; C='/Engine/BasicShapes/'
CH=150.   # chair turned to the room
PH=(-8.,170.,146.); W,HT=36.,26.6
def picture(at=PH,w=W,h=HT,tex='/Game/Stage1/Garden/T_G_photo'):
    """photograph in an old wooden frame on the front wall (the picture looks to -Y)"""
    p='/Game/Stage1/Garden/M_Photo'; X=unreal.EditorAssetLibrary; L=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty
    if X.does_asset_exist(p): m=unreal.load_asset(p)
    else:
        m=unreal.AssetToolsHelpers.get_asset_tools().create_asset('M_Photo','/Game/Stage1/Garden',unreal.Material,unreal.MaterialFactoryNew()); t=L.create_material_expression(m,unreal.MaterialExpressionTextureSample,-400,0); t.set_editor_property('texture',unreal.load_asset(tex)); L.connect_material_property(t,'RGB',P.MP_BASE_COLOR)
        c=L.create_material_expression(m,unreal.MaterialExpressionConstant,-400,300); c.set_editor_property('r',.42); L.connect_material_property(c,'',P.MP_ROUGHNESS); L.recompile_material(m); X.save_loaded_asset(m)
    # the picture file holds the wooden frame too; a thin wooden box behind it gives the sides. yaw 180 + roll 90: faces -Y, upright, not mirrored
    x,y,z=at; W2,H2=w+7.2,(w+7.2)*2223/2858; a=mesh(C+'Plane.Plane',(x,y-3.1,z),s=(W2/100,H2/100,1),mat=m,label='Photo'); a.set_actor_rotation(unreal.Rotator(roll=90,pitch=0,yaw=180),False)
    mesh(C+'Cube.Cube',(x,y-1.5,z),s=(W2/100,.03,H2/100),mat=unreal.load_asset('/Game/Stage1/Garden/M_G_frame'),label='Frame')
def tmat(n,tex,emit=0.,rough=.55):
    # material of one picture on /Game/Stage1/Film (a screen: emit > 0)
    p='/Game/Stage1/Film/'+n; X=unreal.EditorAssetLibrary; L=unreal.MaterialEditingLibrary; P=unreal.MaterialProperty
    if X.does_asset_exist(p): return unreal.load_asset(p)
    m=unreal.AssetToolsHelpers.get_asset_tools().create_asset(n,'/Game/Stage1/Film',unreal.Material,unreal.MaterialFactoryNew()); t=L.create_material_expression(m,unreal.MaterialExpressionTextureSample,-600,0); t.set_editor_property('texture',unreal.load_asset(tex)); L.connect_material_property(t,'RGB',P.MP_BASE_COLOR)
    c=L.create_material_expression(m,unreal.MaterialExpressionConstant,-400,300); c.set_editor_property('r',rough); L.connect_material_property(c,'',P.MP_ROUGHNESS)
    if emit: k=L.create_material_expression(m,unreal.MaterialExpressionConstant,-600,450); k.set_editor_property('r',emit); u=L.create_material_expression(m,unreal.MaterialExpressionMultiply,-350,450); L.connect_material_expressions(t,'RGB',u,'A'); L.connect_material_expressions(k,'',u,'B'); L.connect_material_property(u,'',P.MP_EMISSIVE_COLOR)
    L.recompile_material(m); X.save_loaded_asset(m); return m
CAL=(-71.,167.2,141.,40.,53.3); CLK=(-71.,167.2,177.,24.,16.)   # x, wall y, z, width, height
def wallthings():
    # calendar with sticky notes and day-date clock (script 0:00); made with wallprops.py
    for n,(x,y,z,w,h),mt,dp in(('Calendar',CAL,tmat('M_Calendar','/Game/Stage1/Film/T_Calendar',rough=.8),.6),('DayClock',CLK,tmat('M_DayClock','/Game/Stage1/Film/T_DayClock',.35,.3),3.)):
        a=mesh(C+'Plane.Plane',(x,y-dp-.1,z),s=(w/100,h/100,1),mat=mt,label=n); a.set_actor_rotation(unreal.Rotator(roll=90,pitch=0,yaw=180),False); mesh(C+'Cube.Cube',(x,y-dp/2,z),s=(w/100,dp/100,h/100),mat=F['flat']('M_PropWhite',(.72,.70,.66),.5),label=n+'Body')
def imp():
    # one time: textures in, in a Slate tick (a direct call stops the editor)
    st={'i':0}; T=unreal.AssetToolsHelpers.get_asset_tools(); D=F['R']+'Saved/star17/wall/'; unreal.SystemLibrary.execute_console_command(None,'Interchange.FeatureFlags.Import.PNG 0')
    def tick(dt):
        if st.get('b'): return
        st['b']=True; i=st['i']; st['i']+=1
        if i>1: unreal.unregister_slate_post_tick_callback(st['h']); open('/tmp/s17/imp.log','w').write('DONE'); return
        n=('T_Calendar','T_DayClock')[i]; t=unreal.AssetImportTask(); t.set_editor_property('factory',unreal.TextureFactory()); [t.set_editor_property(k,v) for k,v in dict(filename=D+n+'.png',destination_path='/Game/Stage1/Film',destination_name=n,replace_existing=True,automated=True,save=True).items()]; T.import_asset_tasks([t]); st['b']=False
    st['h']=unreal.register_slate_post_tick_callback(tick)
def room(**k):
    m=F['room'](by=-425,**k)
    for x in range(-500,501,200): mesh(H+'tile_wall',(x,176,0),yaw=180,mat=m['wall'])
    mesh(H+'chair',(-98,116,61.3),yaw=CH,s=(.75,.75,.75),mat=m['wood'],label='Chair'); picture(); wallthings()
def lights():
    F['lights'](key=70,fill=3.5,back=1.1,eye=0.,slash=.35); F['rect']((-88,128,172),(0,0,150),5.,24,24,k=5600,label='EyeM'); F['rect']((120,60,215),(-8,176,146),2.4,50,50,k=5400,label='PhotoL',barn=30,spec=.1)
K='/Game/Fab/Modular_3D_hospital_environment/'
def scene(**k):
    room(**k); lights(); mesh(K+'Door/bed1',(178,-120,33),yaw=180,s=(.66,.66,.66),label='Bed'); F['outside'](); F['rect']((-300,40,205),(0,0,95),6.,150,120,k=5600,label='Room',spec=.3)
# slow camera; the whole person, head to shoes, from behind with her wall, then from the front as she turns
SHOTS=[dict(t=(.4,4.2),p=((-172,-326,114),(-163,-303,113)),a=((-32,60,82),(-32,60,82)),mm=24,f=4.,focus=F['rack']((0,0,120),(-20,120,130),2.,1.4)),
 dict(t=(4.2,5.9),p=((-31.5,37,151.1),(-29,44,150.1)),a=((-8,174,146),(-8,174,146)),mm=45,f=4.,focus=(-8,174,146)),
 dict(t=(5.9,8.9),p=((-346,128,112),(-328,121,111)),a=((-6,2,78),(-6,2,78)),mm=26,f=4.,focus=(0,4,120)),
 dict(t=(8.9,14.4),p=((-122,150,150),(-109,135,150)),a=((-2,2,142.5),(-2,2,143.5)),mm=68,f=5.,focus=(-4,8,149),settle=True)]
def go(**k): F['render']('Maria82_R2','Maria1',SHOTS,held=False,**k)
