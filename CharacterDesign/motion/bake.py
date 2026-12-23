"""bake.py (Unreal): curves(path,out) float curves of a face animation -> json; bake(name,json) -> /Game/Stage1/Motion/AS_<name>_Body and _Face (body tracks, and the same neck and head tracks plus the face curves)."""
import unreal,json
EA=unreal.EditorAssetLibrary; AL=unreal.AnimationLibrary; DIR='/Game/Stage1/Motion'; FLT=unreal.RawCurveTrackTypes.RCT_FLOAT
def curves(path,out):
    s=unreal.load_asset(path); D={}
    for n in AL.get_animation_curve_names(s,FLT):
        t,v=AL.get_float_keys(s,n); D[str(n)]=[[round(x,4) for x in t],[round(x,5) for x in v]]
    json.dump(dict(len=s.get_play_length(),D=D),open(out,'w')); print('CURVES',path.split('/')[-1],len(D),'keys',sum(len(v[0]) for v in D.values()))
def seq(n,skel):
    p=DIR+'/'+n
    if EA.does_asset_exist(p): return unreal.load_asset(p)
    f=unreal.AnimSequenceFactory(); f.set_editor_property('target_skeleton',skel); return unreal.AssetToolsHelpers.get_asset_tools().create_asset(n,DIR,unreal.AnimSequence,f)
def tracks(s,O,names,face=False):
    c=s.controller; c.open_bracket('bake'); c.remove_all_bone_tracks(); c.set_frame_rate(unreal.FrameRate(int(O['fps']),1)); c.set_number_of_frames(unreal.FrameNumber(O['n']-1)); one=[unreal.Vector(1,1,1)]*O['n']; k=0; SC=O.get('scale',{}) if face else {}
    for n in names:
        v=O['bones'][n]; c.add_bone_curve(n); k+=bool(c.set_bone_track_keys(n,[unreal.Vector(*q[:3]) for q in v],[unreal.Quat(*q[3:]) for q in v],[unreal.Vector(*SC[n])]*O['n'] if n in SC else one))
    c.close_bracket(); return k
def bake(name,js,label):
    import studio
    K={c.get_name():c for c in studio.find_actor(label).get_components_by_class(unreal.SkeletalMeshComponent)}; O=json.load(open(js)); bs=K['Body'].get_skinned_asset().skeleton; fs=K['Face'].get_skinned_asset().skeleton
    for c in(K['Body'],K['Face']): c.stop()
    b=seq('AS_%s_Body'%name,bs); k=tracks(b,O,list(O['bones'])); EA.save_loaded_asset(b); f=seq('AS_%s_Face'%name,fs); FN={str(K['Face'].get_bone_name(i)) for i in range(K['Face'].get_num_bones())}; kf=tracks(f,O,[n for n in O['bones'] if n in FN],True)
    AL.remove_all_curve_data(f); T=[i/O['fps'] for i in range(O['n'])]
    f.controller.open_bracket('curves')   # without the bracket Unreal compresses the sequence again for each key (minutes)
    for n,v in O['curves'].items():
        if max(v)-min(v)<1e-4 and abs(v[0])<1e-3: continue
        AL.add_curve(f,n,FLT,False); AL.add_float_curve_keys(f,n,T,v)
    f.controller.close_bracket()
    EA.save_loaded_asset(f); print('BAKED',name,'body tracks',k,'face tracks',kf,'curves',len(O['curves']),'length %.2f %.2f'%(b.get_play_length(),f.get_play_length()))
