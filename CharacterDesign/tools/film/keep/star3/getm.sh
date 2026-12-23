cd /path/to/CharacterDesign; ./ue.sh "import unreal,studio,json
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); c=unreal.load_asset('/Game/MetaHumans/Src/$1_R1'); a=studio.find_actor('$1_R1'); K={k.get_name():k.get_skinned_asset() for k in a.get_components_by_class(unreal.SkeletalMeshComponent) if k.get_name() in('Body','Face')}
r=S.get_mesh_for_body_conforming(c,K['Body'],K['Face'],False); j=S.get_joints_for_body_conforming(K['Body']); f=lambda L:[(p.x,p.y,p.z) for p in L]
json.dump(dict(V=f(r[-1]),J=f(j[-1])),open('$2','w'))"
