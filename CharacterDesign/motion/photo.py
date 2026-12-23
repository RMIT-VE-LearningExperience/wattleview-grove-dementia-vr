"""photo.py (Unreal): the photograph of young Maria and young Enzo in their backyard. stand(): both persons with clothes and poses; shot(out): one picture."""
import unreal,studio,runpy,math
R='/path/to/CharacterDesign/'; F=runpy.run_path(R+'motion/film.py'); M=F['M']; V=unreal.Vector; B='/Game/Stage1/Motion/AS_%s_%s'
WHO=dict(Maria40_P=('PhotoM','S40dr',(-26.0,-8.,6.5),-30.),Enzo_Q=('PhotoE','SErc',(16.,0.,0.),12.)); PRE=dict(Maria40_P='PM_',Enzo_Q='PE_')
def play(label,t=.03):
    b,f=M['start'](label); f.set_leader_pose_component(None)
    for c,k in((b,'Body'),(f,'Face')): c.play_animation(unreal.load_asset(B%(WHO[label][0],k)),False); c.set_play_rate(0.); c.set_position(t,False)
def stand(who=None,bake=True,clothes=True):
    w=runpy.run_path(R+'garments/wear.py'); S=runpy.run_path(R+'garments/sets.py')['SETS']; bk=runpy.run_path(R+'motion/bake.py')
    for l,(tk,st,p,yaw) in WHO.items():
        if who and l not in who: continue
        if bake: bk['bake'](tk,R+'motion/data/take_%s.json'%tk,l)
        a=studio.find_actor(l); old=(a.get_actor_location(),a.get_actor_rotation()); a.set_actor_location_and_rotation(V(*p),unreal.Rotator(roll=0,pitch=0,yaw=yaw),False,False)
        A=unreal.EditorLevelLibrary.get_all_level_actors()
        for x in A:   # the clothes are actors of their own: they go to the same place as the person
            if x.get_actor_label().startswith(PRE[l]): x.set_actor_location_and_rotation(V(*p),unreal.Rotator(roll=0,pitch=0,yaw=yaw),False,False)
        if clothes:
            [unreal.EditorLevelLibrary.destroy_actor(x) for x in A if x.get_actor_label().startswith((PRE[l],'G_'))]; w['dress_set'](st,S[st]); w['wear_set'](l,st)
            for x in unreal.EditorLevelLibrary.get_all_level_actors():
                if x.get_actor_label().startswith('G_'): x.set_actor_label(PRE[l]+x.get_actor_label()[2:])
        fit(l); w['skin'](l,mask='T_%s_BodyHide'%st,fmask='NONE' if l=='Enzo_Q' else 'T_%s_FaceHide'%st,**eval('dict(%s)'%open(R+'looks/%s.skin'%l).read())); play(l)
def fit(l,K=.94,H=1.045,UP=3.0):
    """Enzo only: a body of 175 cm with the head in its own size; UP = longer neck: the head mesh with the neck stands higher, its lower edge is under the shirt (bone scale has no effect in Unreal) (story: a small age and height difference to Maria)"""
    if l!='Enzo_Q': return
    import json; a=studio.find_actor(l); a.set_actor_scale3d(V(K,K,K)); n=json.load(open(R+'motion/data/photo_neck.json')); [x.set_actor_scale3d(V(K,K,K)) for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label().startswith('PE_')]
    f=[c for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Face'][0]; f.set_relative_scale3d(V(H,H,H)); f.set_relative_location(V(*[x*(1-H)+u for x,u in zip(n,(0,-.4,UP))]),False,False); print('FIT',f.get_relative_transform() if hasattr(f,'get_relative_transform') else '')
def brows(l,width=.17,dye=(.03,.022,.016)):
    """darker, fuller eyebrows: the thin hairs let too much light through"""
    for c in studio.find_actor(l).get_components_by_class(unreal.GroomComponent):
        if c.get_name()=='Eyebrows':
            D=[]
            for x in c.get_editor_property('groom_groups_desc'):
                y=x.copy(); [y.set_editor_property(k,v) for k,v in dict(hair_width=width,hair_width_override=True,scatter_scene_lighting=False,scatter_scene_lighting_override=True).items()]; D.append(y)
            c.set_editor_property('groom_groups_desc',D); print('BROW',l,[x.get_editor_property('hair_width') for x in c.get_editor_property('groom_groups_desc')])
            for i in range(c.get_num_materials()): m=c.get_material(i); m.set_vector_parameter_value('hairDye',unreal.LinearColor(*dye,1)); m.set_scalar_parameter_value('RIntensity',.3)
    studio.reset_grooms(l,('Eyebrows',)); studio.wake_hair()
def garden(yaw=-140,pitch=-38,lux=9.,k=4900,sky=1.,**kw): g=runpy.run_path(R+'motion/garden.py'); g['photo'](); g['sun'](yaw,pitch,lux,k,sky,**kw)
def fill(cd=20.): F['rect']((60,330,190),(0,0,140),cd,160,160,k=5600,label='Fill',spec=.4)
def shot(out,p=(4,405,150),a=(-4,0,133),mm=55,f=5.6,ev=0.,size=(1662,1200),wb=6000.,first=60):
    s=dict(f=f,ev=ev,wb=wb); fov=math.degrees(2*math.atan(13.365*size[0]/size[1]*1.24/2/mm)); play('Enzo_Q',.03); x=('PhotoM',)
    M['run']('Maria40_P',[dict(body=(B%('PhotoM','Body'),.03),face=(B%('PhotoM','Face'),.03),cam=(p,a,fov),pp=F['pp'](s,(0,4,150)),hook=None,cut=True,out=out)],size=size,warm=first,film=True,first=first)
