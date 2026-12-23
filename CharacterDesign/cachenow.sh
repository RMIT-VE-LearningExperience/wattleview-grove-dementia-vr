#!/bin/zsh
# cachenow.sh NAME ... : save the present face shape of each character to cache/verts_NAME.json
cd /path/to/CharacterDesign
for n in $*; do ./ue.sh "import studio,vfit
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    l=a.get_actor_label()
    if a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
studio.place('/Game/MetaHumans/Src/$n','$n',yaw=0.0); print('CACHED','$n',vfit.cache_actor('$n','$n'))" | grep -E "CACHED|rror"; done
