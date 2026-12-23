#!/bin/zsh
# refit.sh NAME TARGET : move the face of NAME (a copy, never a chosen version) to the cached shape TARGET and save
cd /path/to/CharacterDesign
./ue.sh "import runpy,studio
for a in unreal.EditorLevelLibrary.get_all_level_actors():
    l=a.get_actor_label()
    if a.get_components_by_class(unreal.SkeletalMeshComponent): studio.remove('/Game/MetaHumans/Src/'+l,l)
m=runpy.run_path('$PWD/Content/Python/claude/11_maria.py'); assert unreal.EditorAssetLibrary.does_asset_exist('/Game/MetaHumans/Src/$1'); print('FIT',m['fit']('$1','$2'),str(m['check']('$1','$2')['head'])[:160])" | grep -E "FIT|rror"
