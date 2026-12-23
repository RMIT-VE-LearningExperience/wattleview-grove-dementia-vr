#!/bin/zsh
# go.sh TAG [build options]: build the cardigan and render five views into shots/TAG.jpg
cd /path/to/CharacterDesign/garments/cardigan; T=$1; shift; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p shots
$B -b --factory-startup -P build.py -- ~/Documents/Unreal-Projects/WattleviewGrove-cast/_local/characters/export/garments/v21/v21_work.blend $PWD/$T.blend $* 2>&1 | grep -E "^Q |rror|File \"|line"
[ -f $T.blend ] || exit 1
for v in ${=V:-0,40 n,c nb,180}; do $B -b --factory-startup -P render.py -- $T.blend $PWD/shots/$T $v 2>&1 | grep -E "rror|Trace" & done; wait
~/Documents/Unreal-Projects/_facefit/.venv/bin/python /tmp/star3/g.py $PWD/shots/$T.jpg 660 660 3 shots/${T}_0.png shots/${T}_40.png shots/${T}_180.png shots/${T}_c.png shots/${T}_n.png shots/${T}_nb.png
