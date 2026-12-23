#!/bin/zsh
# bodymix.sh NAME PRESET1 PRESET2 W2 TAG : give NAME (a COPY, not saved) a body between two natural built-in bodies (W2 = part of the second), keep its own face, write the shape to /tmp/star3/TAG.json
cd /path/to/CharacterDesign; ./ue.sh "import runpy,studio,traceback
try:
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l=a.get_actor_label()
        if a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove(('/Game/MetaHumans/Src/' if l.startswith(('Maria','Enzo','David')) else '/MetaHumanCharacter/Optional/Presets/')+l,l)
    N='/Game/MetaHumans/Src/$1'; m=runpy.run_path('$PWD/garments/bodyio.py'); S=m['S']; c=unreal.load_asset(N); S.try_add_object_to_edit(c); R=[]
    for q in ('$2','$3'):
        P='/MetaHumanCharacter/Optional/Presets/'+q; a=studio.place(P,q,yaw=0.0); K={k.get_name():k.get_skinned_asset() for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() in('Body','Face')}
        v=S.get_mesh_for_body_conforming(c,K['Body'],K['Face'],False)[-1]; j=S.get_joints_for_body_conforming(K['Body'])[-1]; R.append(([(p.x,p.y,p.z) for p in v],[(p.x,p.y,p.z) for p in j] if hasattr(j[0],'x') and not hasattr(j[0],'w') else j)); print(q,type(j[0])); studio.remove(P,q)
    w=$4; V=[unreal.Vector(*[x*(1-w)+y*w for x,y in zip(p,q)]) for p,q in zip(R[0][0],R[1][0])]
    def mj(p,q):
        if isinstance(p,tuple): return unreal.Vector(*[x+w*((y-x+180)%360-180) for x,y in zip(p,q)])
        if isinstance(p,unreal.Rotator): return unreal.MathLibrary.r_lerp(p,q,w,True)
        return unreal.MathLibrary.quat_slerp(p,q,w)
    T=type(S.get_joints_for_body_conforming)  # noqa
    print('CONFORM',S.conform_body(c,V,[mj(p,q) for p,q in zip(R[0][1],R[1][1])],False,False)); S.commit_body_state(c)
    studio.remove(N,'$1'); studio.place(N,'$1',yaw=0.0); m['dump']('$1','$5'); print({k:v[0] for k,v in m['measures'](c).items() if k in('Height','Chest','Waist','Hip','Hand Circumference','Neck','Across Shoulder')})
except Exception: print(traceback.format_exc())"
