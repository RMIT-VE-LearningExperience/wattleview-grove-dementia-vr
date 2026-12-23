#!/bin/zsh
# cap.sh NAME [views] : place one character alone (bald, as saved) and capture it. No look change.
cd /path/to/CharacterDesign; O=$PWD/Captures/persons; V=${2:-"('front_face','three_quarter_face','profile_face')"}
./ue.sh "import studio
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    l=a.get_actor_label()
    if l.startswith('Stock_') or l.endswith('_Built'): unreal.EditorLevelLibrary.destroy_actor(a)
    elif a.get_components_by_class(unreal.SkeletalMeshComponent) and l!='$1': studio.remove('/Game/MetaHumans/Src/'+l,l)
if not studio.find_actor('$1'): studio.place('/Game/MetaHumans/Src/$1','$1',yaw=0.0)
studio.capture('$1','warm','$O',only=('front_face',),warm=2)" | grep -E "rror|xception"
sleep 1
./ue.sh "import studio
print(studio.capture('$1','$1','$O',only=$V))" | tail -1
