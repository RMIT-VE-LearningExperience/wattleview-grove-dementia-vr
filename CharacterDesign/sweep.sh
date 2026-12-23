#!/bin/zsh
# sweep.sh NAME u v rough idx idx ... : front capture per skin texture (not saved to the asset)
cd /path/to/CharacterDesign; N=$1 U=$2 V=$3 R=$4; shift 4; O=$PWD/Captures/sweep
./cap.sh $N "('front_face',)" >/dev/null
for i in $*; do ./ue.sh "import make_identity as mi,round1
mi.apply_skin(round1.editable(unreal.load_asset('/Game/MetaHumans/Src/$N')),dict(u=$U,v=$V,face_texture_index=$i,roughness=$R))" >/dev/null; sleep .6
./ue.sh "import studio
studio.capture('$N','${N}_t$i','$O',only=('front_face',),warm=6)" >/dev/null; done
