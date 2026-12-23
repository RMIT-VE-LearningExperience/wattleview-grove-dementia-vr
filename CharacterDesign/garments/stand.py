"""stand.py (Unreal): dumpref(label) writes the rest joints of the placed character; write(label) makes /Game/Stage1/Pose/AS_<label>_Stand from the result of stand_calc.py and applies it; apply(label,anim,t) plays a pose or an animation frame."""
import unreal,studio,json
EA=unreal.EditorAssetLibrary
def body(label): 
    K={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}; return K['Body'],K['Face']
def dumpref(label):
    b,f=body(label); b.stop(); R=unreal.RelativeTransformSpace.RTS_COMPONENT; k=b.get_skinned_asset(); b.set_skinned_asset_and_update(k,True); N=[str(b.get_bone_name(i)) for i in range(b.get_num_bones())]; T={n:b.get_socket_transform(n,R) for n in N}
    json.dump(dict(N=N,P={n:str(b.get_parent_bone(n)) for n in N},X={n:[t.translation.x,t.translation.y,t.translation.z] for n,t in T.items()},Q={n:[t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w] for n,t in T.items()}),open('/tmp/star3/%s.ref.json'%label,'w'))
def write(label,fixed=False):
    b,f=body(label); O=json.load(open('/tmp/star3/%s.pose.json'%label)); K=json.load(open('/tmp/star3/%s.fix.json'%label)) if fixed else {}; p='/Game/Stage1/Pose/AS_%s_Stand'%label
    if EA.does_asset_exist(p): s=unreal.load_asset(p)
    else:
        fa=unreal.AnimSequenceFactory(); fa.set_editor_property('target_skeleton',b.get_skinned_asset().skeleton); s=unreal.AssetToolsHelpers.get_asset_tools().create_asset('AS_%s_Stand'%label,'/Game/Stage1/Pose',unreal.AnimSequence,fa)
    c=s.controller; c.open_bracket('stand'); c.remove_all_bone_tracks(); c.set_frame_rate(unreal.FrameRate(30,1)); c.set_number_of_frames(unreal.FrameNumber(1)); one=unreal.Vector(1,1,1); ok=0
    for n,v in O.items():
        q=unreal.Quat(*v[3:]); t=unreal.Vector(*K.get(n,v[:3])); c.add_bone_curve(n); ok+=bool(c.set_bone_track_keys(n,[t,t],[q,q],[one,one]))
    c.close_bracket(); EA.save_loaded_asset(s); print('POSE',label,'tracks',ok,'of',len(O)); apply(label)
def apply(label,anim=None,t=0.0):
    b,f=body(label); s=unreal.load_asset(anim or '/Game/Stage1/Pose/AS_%s_Stand'%label)
    for c in(b,f): c.set_update_animation_in_editor(True)
    b.set_editor_property('visibility_based_anim_tick_option',unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES); b.play_animation(s,False); b.set_position(t,False); b.set_play_rate(0.0); f.set_leader_pose_component(b)
def fix(label):
    """The skeleton rule 'animation relative' adds (this body - base body) to each bone offset, but the pose already has the offsets of this body. Measure the result and write /tmp/star3/<label>.fix.json without that difference; then write(label,True)."""
    import os
    b,f=body(label); O=json.load(open('/tmp/star3/%s.pose.json'%label)); q='/tmp/star3/%s.fix.json'%label; G=json.load(open(q)) if label in DONE else {}; R=unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE; K={}; m=[]
    for n,v in O.items():
        o=b.get_socket_transform(n,R).translation; e=[a-c for a,c in zip(v[:3],(o.x,o.y,o.z))]; K[n]=[a+c for a,c in zip(G.get(n,v[:3]),e)]; m.append((sum(x*x for x in e)**.5,n))
    json.dump(K,open(q,'w')); m.sort(); print('OFFSET error cm, largest:',[(n,round(x,2)) for x,n in m[-5:]],'head z %.1f'%b.get_socket_location('head').z)
DONE=set()
def write2(label): write(label,True)
def check(label): DONE.add(label); fix(label)
