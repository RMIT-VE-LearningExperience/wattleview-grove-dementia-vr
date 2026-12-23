#!/bin/zsh
# pytry.sh NAME TAG "python that uses p (asset path), round1, variants" ... : quick value tests on the character in the studio, one front capture each (TAG_1, TAG_2 ...). Not saved.
cd /path/to/CharacterDesign; N=$1 T=$2; shift 2; i=0
for s in "$@"; do i=$((i+1)); ./ue.sh "import variants,round1,studio
p='/Game/MetaHumans/Src/$N'
$s
studio.capture('$N','${T}_$i','$PWD/Captures/persons',only=('front_face',),warm=10)" | grep -E "rror"; done; true
