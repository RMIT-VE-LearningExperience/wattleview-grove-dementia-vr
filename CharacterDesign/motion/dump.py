"""dump.py (Unreal): skeleton(label,out) rest joints of the placed person; anim(path,out,fps) local bone transforms of a sequence -> npz-ready json (numpy is not needed here)."""
import unreal,studio,json
def skeleton(label,out):
    b=[c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name()=='Body'][0]; N=[str(b.get_bone_name(i)) for i in range(b.get_num_bones())]; R=unreal.RelativeTransformSpace.RTS_COMPONENT; P=unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE
    f=lambda n,s:(lambda t:[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w])(b.get_socket_transform(n,s))
    json.dump(dict(N=N,par=[str(b.get_parent_bone(n)) for n in N],now={n:f(n,R) for n in N},loc={n:f(n,P) for n in N},actor=str(studio.find_actor(label).get_actor_transform()),comp=str(b.get_world_transform())),open(out,'w')); print('SKEL',len(N))
def anim(path,out,t0,t1,fps=30,bones=None):
    s=unreal.load_asset(path); E=unreal.AnimPoseExtensions; o=unreal.AnimPoseEvaluationOptions(); o.set_editor_property('evaluation_type',unreal.AnimDataEvalType.RAW); n=int(round((t1-t0)*fps))+1; ts=[t0+i/fps for i in range(n)]; L=s.get_play_length(); D={}; po=E.get_anim_pose_at_time(s,ts[0],o); N=[str(x) for x in E.get_bone_names(po)]; use=[b for b in N if bones is None or b in bones]; D={b:[] for b in use}
    for t in ts:
        po=E.get_anim_pose_at_time(s,min(t,L),o)
        for b in use: q=E.get_bone_pose(po,b,unreal.AnimPoseSpaces.LOCAL); D[b].append([round(v,6) for v in(q.translation.x,q.translation.y,q.translation.z,q.rotation.x,q.rotation.y,q.rotation.z,q.rotation.w)])
    json.dump(dict(fps=fps,t0=t0,len=L,D=D),open(out,'w')); print('ANIM',path.split('/')[-1],'len %.2f'%L,'frames',n,'bones',len(use))
