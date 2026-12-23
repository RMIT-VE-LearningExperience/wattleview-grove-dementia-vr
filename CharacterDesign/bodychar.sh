#!/bin/zsh
# bodychar.sh NAME SOURCE TAG : give NAME (a COPY) the body of our own character SOURCE (/Game/MetaHumans/Src), keep its own face; write the shape to /tmp/star3/TAG.json. SOURCE is not changed or saved.
cd /path/to/CharacterDesign; mkdir -p /tmp/star3; ./ue.sh "import runpy,studio,traceback
try:
    X='/Game/MetaHumans/Src/'
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        l=a.get_actor_label()
        if a.get_components_by_class(unreal.SkeletalMeshComponent): (a.destroy_actor() if l.startswith('G_') else studio.remove(X+l,l))
    P=X+'$2'; N=X+'$1'; m=runpy.run_path('$PWD/garments/bodyio.py'); S=m['S']
    a=studio.place(P,'$2',yaw=0.0); m['dump']('$2','$3_src'); K={c.get_name():c.get_skinned_asset() for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() in('Body','Face')}; print(K)
    c=unreal.load_asset(N); S.try_add_object_to_edit(c)
    r=S.get_mesh_for_body_conforming(c,K['Body'],K['Face'],False); j=S.get_joints_for_body_conforming(K['Body']); r=r if isinstance(r,tuple) else (None,r); j=j if isinstance(j,tuple) else (j,); print('MESH',r[0],len(r[1]),'J',[x if not hasattr(x,'__len__') else len(x) for x in j])
    print('CONFORM',S.conform_body(c,r[1],j[-1],False,False)); S.commit_body_state(c); studio.remove(P,'$2')
    studio.remove(N,'$1'); studio.place(N,'$1',yaw=0.0); m['dump']('$1','$3'); print({k:v[0] for k,v in m['measures'](c).items()})
except Exception: print(traceback.format_exc())"
