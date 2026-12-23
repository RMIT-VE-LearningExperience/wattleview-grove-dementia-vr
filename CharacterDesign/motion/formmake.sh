#!/bin/zsh
# formmake.sh NAME [KEEP=.25] : measure the placed person (not yet corrected), calculate the smooth wrist form, put it on. KEEP = part of the bone bump that stays
cd /path/to/CharacterDesign; ./ue.sh "import unreal,studio,json
S=unreal.get_editor_subsystem(unreal.MetaHumanCharacterEditorSubsystem); c=unreal.load_asset('/Game/MetaHumans/Src/$1_R1'); C={k.get_name():k for k in studio.find_actor('$1_R1').get_components_by_class(unreal.SkeletalMeshComponent)}; b=C['Body']
r=S.get_mesh_for_body_conforming(c,b.get_skinned_asset(),C['Face'].get_skinned_asset(),False); json.dump(dict(V=[(p.x,p.y,p.z) for p in r[-1]]),open('/tmp/star3/cfm_$1.json','w')); f=lambda t:[t.translation.x,t.translation.y,t.translation.z,t.rotation.x,t.rotation.y,t.rotation.z,t.rotation.w]
json.dump({str(b.get_bone_name(i)):f(b.get_ref_pose_transform(i)) for i in range(b.get_num_bones())},open('/tmp/star3/ref_$1.json','w')); print('MEASURED',len(r[-1]))" | grep -E "MEAS|rror"
~/Documents/Unreal-Projects/_facefit/.venv/bin/python motion/formmake.py $1 /tmp/star3/cfm_$1.json /tmp/star3/ref_$1.json $2 && ./motion/formon.sh $1
