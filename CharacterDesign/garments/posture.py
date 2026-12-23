"""posture.py (Unreal): correct the posture of MetaHuman's idle. dump(label,anim,t) writes the local transforms of the pose; write(label) makes /Game/Stage1/Pose/AS_<label>_Posture from posture_calc.py and applies it. Used by posture.sh."""
import unreal,studio,json,os,runpy
EA=unreal.EditorAssetLibrary; T='/tmp/star3/'; IDLE='/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle'
S=runpy.run_path(os.path.dirname(os.path.abspath(__file__))+'/stand.py'); body=S['body']; RP=unreal.RelativeTransformSpace.RTS_PARENT_BONE_SPACE
def loc(b,N): return {n:[(lambda t:[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w])(b.get_socket_transform(n,RP))][0] for n in N}
def idle(label,t=1.0): S['apply'](label,IDLE,float(t))
def dump(label):
    b,f=body(label); N=[str(b.get_bone_name(i)) for i in range(b.get_num_bones())]; json.dump(dict(N=N,P={n:str(b.get_parent_bone(n)) for n in N},L=loc(b,N)),open(T+label+'.idle.json','w')); print('DUMP',label,len(N))
def write(label,again=0):
    b,f=body(label); O=json.load(open(T+label+'.posture.json')); K=json.load(open(T+label+'.pfix.json')) if int(again) else {}; p='/Game/Stage1/Pose/AS_%s_Posture'%label
    if EA.does_asset_exist(p): s=unreal.load_asset(p)
    else:
        fa=unreal.AnimSequenceFactory(); fa.set_editor_property('target_skeleton',b.get_skinned_asset().skeleton); s=unreal.AssetToolsHelpers.get_asset_tools().create_asset('AS_%s_Posture'%label,'/Game/Stage1/Pose',unreal.AnimSequence,fa)
    c=s.controller; c.open_bracket('p'); c.remove_all_bone_tracks(); c.set_frame_rate(unreal.FrameRate(30,1)); c.set_number_of_frames(unreal.FrameNumber(1)); one=unreal.Vector(1,1,1)
    for n,v in O.items():
        q=unreal.Quat(*v[3:]); t=unreal.Vector(*K.get(n,v[:3])); c.add_bone_curve(n); c.set_bone_track_keys(n,[t,t],[q,q],[one,one])
    c.close_bracket(); EA.save_loaded_asset(s); S['apply'](label,p,0.0)
def fix(label,again=0):
    b,f=body(label); O=json.load(open(T+label+'.posture.json')); q=T+label+'.pfix.json'; G=json.load(open(q)) if int(again) else {}; now=loc(b,O); K={}; m=[]
    for n,v in O.items(): e=[a-c for a,c in zip(v[:3],now[n][:3])]; K[n]=[a+c for a,c in zip(G.get(n,v[:3]),e)]; m.append((sum(x*x for x in e)**.5,n))
    json.dump(K,open(q,'w')); m.sort(); print('OFFSET error cm, largest:',[(n,round(x,2)) for x,n in m[-3:]])
