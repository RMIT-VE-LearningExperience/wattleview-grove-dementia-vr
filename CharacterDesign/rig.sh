#!/bin/zsh
# rig.sh NAME... : free face rig (joints and blend shapes) from Epic, one person at a time (the service answers 'Busy' to parallel requests). Saves each asset.
cd /path/to/CharacterDesign; L=~/Library/Logs/Unreal\ Engine/WattleviewStage1Editor/WattleviewStage1.log
for n in $@; do for try in 1 2 3; do
  k=$(( $(wc -l < "$L") ))
  ./ue.sh "
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); c=unreal.load_asset('/Game/MetaHumans/Src/$n')
if not S.is_object_added_for_editing(c): S.try_add_object_to_edit(c)
p=unreal.MetaHumanCharacterAutoRiggingRequestParams(); p.set_editor_property('rig_type',unreal.MetaHumanRigType.JOINTS_AND_BLEND_SHAPES); S.request_auto_rigging(c,p); print('SENT $n')"
  r=""; for i in {1..90}; do sleep 1; r=$(tail -n +$k "$L" | grep -E "Auto-Rigging finished|Auto-Rigging of Face failed" | tail -1); [ -n "$r" ] && break; done
  echo "$n: $r"; [[ "$r" == *finished* ]] && { ./ue.sh "print('SAVED',unreal.EditorAssetLibrary.save_asset('/Game/MetaHumans/Src/$n',False))"; break; }; sleep 5
done; done
