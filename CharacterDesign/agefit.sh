#!/bin/zsh
# agefit.sh NAME TARGET : fit and capture without hair change
cd /path/to/CharacterDesign
./ue.sh "import runpy,unreal,studio
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    l=a.get_actor_label()
    if a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
m=runpy.run_path('$PWD/Content/Python/claude/11_maria.py'); m['dup']('$1','Maria82_F2'); print(m['fit']('$1','$2')); print(m['check']('$1','$2')['head'])" | tail -2
