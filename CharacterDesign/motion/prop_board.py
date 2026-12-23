"""prop_board.py: a clipboard (board, paper, clip) in the hands of David. calc(npz,frame) (plain Python) -> data/board.json; put(label) (Unreal) attaches it to the left hand. Three simple blocks, made here."""
import json,os
H='/path/to/CharacterDesign/motion/'
def calc(npz,f,tilt=28.,along=7.,below=1.3):
    import sys,numpy as np; sys.path.insert(0,H); from act import qm,qi,qr
    z=np.load(npz,allow_pickle=True); ix={n:i for i,n in enumerate(z['N'])}; P=lambda n:z['P'][f,ix[n]]; a,b=P('thumb_03_r'),P('thumb_03_l'); u=(b-a)/np.linalg.norm(b-a); fw=np.cross([0,0,1.],u); fw/=np.linalg.norm(fw); fw*=np.sign(fw[1]); t=np.radians(tilt); v=np.cos(t)*fw+np.sin(t)*np.array([0,0,1.]); v-=u*(u@v); v/=np.linalg.norm(v); n=np.cross(u,v); s=np.sign(n[2]); n=n*s
    c=(a+b)/2-n*below+v*along; g=z['G'][f,ix['hand_l']]; M=np.stack([u,v,np.cross(u,v)],1)
    from scipy.spatial.transform import Rotation as R
    q=R.from_matrix(M).as_quat(); rel=qm(qi(g[None]),q[None])[0]; loc=qr(qi(g[None]),(c-P('hand_l'))[None])[0]; json.dump(dict(loc=loc.tolist(),q=rel.tolist(),up=float(s)),open(H+'data/board.json','w')); print('BOARD thumbs apart %.1f'%np.linalg.norm(b-a),'side',s,'centre',c.round(1))
def put(label):
    import unreal,studio
    J=json.load(open(H+'data/board.json')); E=unreal.get_editor_subsystem(unreal.EditorActorSubsystem); [E.destroy_actor(a) for a in E.get_all_level_actors() if a.get_actor_label().startswith('Prop_Board')]
    body={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}['Body']; m=unreal.load_asset('/Engine/BasicShapes/Cube'); mt=unreal.load_asset('/Engine/BasicShapes/BasicShapeMaterial'); up=J['up']; Q=unreal.Quat(*J['q']); L=unreal.Vector(*J['loc'])
    parts=[('Base',(23,31.5,.35),(0,0,0),(.13,.065,.03)),('Paper',(20.8,28,.12),(0,-1,.24),(.78,.78,.75)),('Clip',(9,2.6,1.),(0,14,.6),(.32,.32,.33))]+[('Line%d'%i,(15 if i%3 else 9,.35,.05),(0 if i%3 else -3,9-i*2.1,.31),(.12,.12,.14)) for i in range(9)]
    for n,s,o,k in parts:
        a=E.spawn_actor_from_class(unreal.StaticMeshActor,unreal.Vector(0,0,0)); a.set_actor_label('Prop_Board_'+n); c=a.static_mesh_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_static_mesh(m); d=c.create_dynamic_material_instance(0,mt); d.set_vector_parameter_value('Color',unreal.LinearColor(*k,1)); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        c.attach_to_component(body,'hand_l',unreal.AttachmentRule.SNAP_TO_TARGET,unreal.AttachmentRule.SNAP_TO_TARGET,unreal.AttachmentRule.KEEP_WORLD,False); p=L+Q.rotate_vector(unreal.Vector(o[0],o[1],o[2]*up)); c.set_relative_location_and_rotation(p,Q.rotator(),False,False); c.set_world_scale3d(unreal.Vector(s[0]/100,s[1]/100,s[2]/100))
    print('BOARD attached',len(parts))
