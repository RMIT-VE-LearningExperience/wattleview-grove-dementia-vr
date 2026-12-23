"""garden.py (Unreal): the garden of the film scenes; build('photo') = backyard of the photograph, build('bed') = raised bed of Wattleview Grove. Persons stand at 0,0 and look to +Y."""
import unreal,runpy,random,math
F=runpy.run_path('/path/to/CharacterDesign/motion/film.py'); E=F['E']; V=unreal.Vector; mesh=F['mesh']; G='/Game/Stage1/Garden/'; C='/Engine/BasicShapes/'
def g(n): return unreal.load_asset(G+'M_'+n)
CM=('TomatoB','TomatoH','FigB','BasilB')   # made in cm (garden/plants_film.py): they keep their stalks and fruit
def plant(n,x,y,z=0,yaw=0,s=1.,tilt=0): k=s if n.startswith(CM) else s*100; return mesh(G+'SM_'+n,(x,y,z),yaw=yaw,s=(k,k,k),roll=tilt,label='G_'+n)
def quiet(a): a.static_mesh_component.set_editor_property('affect_dynamic_indirect_lighting',False)   # no green light from the leaves on his shirt
def fence(y,x0,x1,h=175,r=random.Random(4),step=15.2,yaw=0,at=None,mat='G_fence'):
    k=0
    for i in range(int((x1-x0)/step)): x=x0+i*step; p=(x,y,h/2+r.uniform(-1.5,1.5)) if yaw==0 else (at,x,h/2+r.uniform(-1.5,1.5)); a=mesh(C+'Cube.Cube',p,yaw=yaw+r.uniform(-.8,.8),s=(.145,.02,h/100),mat=g(mat),label='Fence'); k+=1
def box(x0,x1,y0,y1,h,z=0):
    w=g('G_fence'); n=max(1,int(h/20)); b=h/n
    for i in range(n):
        zc=z+b*(i+.5)
        for y in(y0,y1): mesh(C+'Cube.Cube',((x0+x1)/2,y,zc),s=((x1-x0)/100,.045,b/100-.006),mat=w,label='BedL')
        for x in(x0,x1): mesh(C+'Cube.Cube',(x,(y0+y1)/2,zc),s=(.045,(y1-y0)/100,b/100-.006),mat=w,label='BedS')
    mesh(C+'Plane.Plane',((x0+x1)/2,(y0+y1)/2,z+h-5),s=((x1-x0)/100,(y1-y0)/100,1),mat=g('G_soil'),label='Soil')
def ground(x0,x1,y0,y1,near=None,r=random.Random(2)):
    mesh(C+'Plane.Plane',(0,0,0),s=(80,80,1),mat=g('G_ground'),label='Ground')
    for x in range(x0,x1,90):
        for y in range(y0,y1,90): plant('Grass',x,y,-.5,yaw=90*r.randint(0,3),s=r.uniform(1.,1.35))
def sun(yaw,pitch,lux=30.,k=4600,sky=1.,soft=.8,fog=None):
    a=E.spawn_actor_from_class(unreal.DirectionalLight,V(0,0,500),unreal.Rotator(roll=0,pitch=pitch,yaw=yaw)); c=a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(lux); c.set_editor_property('use_temperature',True); c.set_temperature(k); c.set_editor_property('light_source_angle',soft); c.set_editor_property('atmosphere_sun_light',True); a.set_actor_label('Film_SunD')
    b=E.spawn_actor_from_class(unreal.SkyAtmosphere,V(0,0,0)); b.set_actor_label('Film_Sky')
    s=E.spawn_actor_from_class(unreal.SkyLight,V(0,0,300)); q=s.light_component; q.set_mobility(unreal.ComponentMobility.MOVABLE); q.set_editor_property('real_time_capture',True); q.set_intensity(sky); s.set_actor_label('Film_SkyLight'); L=[a,b,s]
    if fog:
        f=E.spawn_actor_from_class(unreal.ExponentialHeightFog,V(0,0,0)); x=f.component; x.set_editor_property('fog_density',fog); x.set_editor_property('enable_volumetric_fog',True); x.set_editor_property('volumetric_fog_scattering_distribution',.75); f.set_actor_label('Film_Fog'); L.append(f); c.set_editor_property('volumetric_scattering_intensity',1.)
    for x in L: x.tags=[F['TAG']]
def hedge(x0,x1,y,s=1.6,r=random.Random(9),step=70,kind='Fig'):
    for x in range(x0,x1,step): plant(kind,x+r.uniform(-15,15),y+r.uniform(-20,20),-60*s,yaw=r.uniform(0,360),s=s*r.uniform(.85,1.2))
def photo():
    """backyard of the photograph (camera at +Y): tomato trellis at the left of the picture (-X), fig tree at the right, fence and trees behind"""
    F['clear'](); F['studio_off'](); F['cvars'](); r=random.Random(1); w=g('G_stakeP')
    ground(-360,400,-520,120); fence(-330,-620,640,h=158,mat='G_fenceP')
    for i,(x,y,z,k) in enumerate(((-470,-600,40,1.9),(-390,-640,90,1.8),(-330,-590,20,1.9),(-270,-650,100,1.7),(-215,-600,40,1.8),(-150,-660,60,1.6),(-105,-620,-10,1.5),(150,-640,-20,1.6),(215,-600,30,1.8),(290,-650,80,1.8),(350,-600,20,1.9),(430,-640,70,1.9))):
        for t in(0,120,240): plant('Fig',x+12*math.cos(t),y+12*math.sin(t),z-15,yaw=47*i+t,s=k)
    box(-170,-52,-112,-14,20); q=random.Random(5)
    def fruit(x,y,z,m,d): plant({'G_red':'FruitR','G_orange':'FruitO','G_green':'FruitG'}[m],x,y,z+d*.4,yaw=q.uniform(0,360),s=d/720,tilt=q.uniform(-14,14))
    for i,x in enumerate(range(-142,-50,13)): plant('TomatoP_%d'%(i%4+1),x,-52+r.uniform(-10,10),12,yaw=r.uniform(0,360),s=r.uniform(.78,.95))
    for i,x in enumerate(range(-150,-46,14)): plant('TomatoP_%d'%((i+2)%4+1),x,-90+r.uniform(-10,10),10,yaw=r.uniform(0,360),s=r.uniform(1.0,1.15))
    for x,z in((-88,108),(-81,102),(-90,99),(-66,90),(-59,95),(-62,83),(-93,80),(-70,124),(-64,119),(-76,72),(-84,68),(-55,74)): fruit(x,-36+q.uniform(-4,3),z,q.choice(('G_red','G_red','G_red','G_orange','G_green')),q.uniform(6.2,8.))
    for x in range(-128,-54,13): plant('Basil',x,-26+r.uniform(-4,4),15,yaw=r.uniform(0,360),s=r.uniform(1.0,1.5))
    for x,t in((-128,7),(-119,-7),(-58,6),(-50,-6)): mesh(C+'Cylinder.Cylinder',(x,-70,88),s=(.019,.019,1.75),pitch=t,mat=w,label='Stake')
    mesh(C+'Cylinder.Cylinder',(-88,-69,158),s=(.017,.017,.95),pitch=90,mat=w,label='StakeH')
    plant('Fig',98,-200,0,yaw=200,s=.95); plant('Fig',150,-270,0,yaw=70,s=1.0)
    for x,y in((66,-150),(94,-140)): mesh(C+'Cylinder.Cylinder',(x,y,14),s=(.27,.27,.28),mat=g('G_pot') if unreal.EditorAssetLibrary.does_asset_exist(G+'M_G_pot') else g('G_orange'),label='Pot'); plant('Basil',x,y,26,yaw=x,s=1.5)
    box(66,150,-60,-8,24)
    for i,(x,y) in enumerate(((74,-22),(88,-34),(102,-24),(116,-38))): plant('TomatoP_%d'%(i%4+1),x,y,14,yaw=70*i,s=.62+.05*i)
    for x,z in((74,60),(81,54),(79,66),(88,74),(94,69)): fruit(x,-12,z,q.choice(('G_red','G_red','G_orange')),q.uniform(6.2,7.6))
HELD=[110,.74]   # turn and size of the stem that he holds: lower than his chin
def bed():
    """raised beds of the facility. The gardener stands at the open end of his bed (x > -16), so that his legs and shoes show from the path."""
    F['clear'](); F['studio_off'](); F['cvars'](); r=random.Random(3)
    ground(-420,790,-420,330); fence(-420,-700,760); fence(0,-420,420,yaw=90,at=760); hedge(-640,900,-540,2.1,step=80,kind='FigB')
    for y in range(-500,460,80): plant('FigB',880+r.uniform(-20,20),y,-120,yaw=r.uniform(0,360),s=2.1*r.uniform(.85,1.2))
    box(-16,234,27,96,46); box(-340,-150,27,96,46); box(120,370,-250,-180,46)
    quiet(plant('TomatoH',3,47,40,yaw=HELD[0],s=HELD[1]))   # the stem that he holds (take Garden2: STEM 3,47)
    for i,x in enumerate((44,78,112,146,180,214)): a=plant('TomatoB_%d'%(i%4+1),x,66+r.uniform(-6,6),40,yaw=r.uniform(0,360),s=r.uniform(.95,1.05)); quiet(a) if i<2 else None
    for x in(30,58,90,122,156,190,218): plant('BasilB',x,38+r.uniform(-3,3),41,yaw=r.uniform(0,360),s=r.uniform(.9,1.15))
    for i,x in enumerate((-322,-290,-258,-226,-194,-168)): plant('TomatoB_%d'%((i+1)%4+1),x,62+r.uniform(-6,6),40,yaw=r.uniform(0,360),s=r.uniform(.8,.95))
    for i,x in enumerate((140,175,210,245,280,315,350)): plant('TomatoB_%d'%((i+2)%4+1),x,-215+r.uniform(-8,8),40,yaw=r.uniform(0,360),s=r.uniform(.9,1.05))
