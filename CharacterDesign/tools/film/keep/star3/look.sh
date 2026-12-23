#!/bin/zsh
# look.sh DIR WHO OUT views : build from work/ and render views in 2 groups
cd /path/to/CharacterDesign/garments/$1; w=$2; O=/tmp/star3/col/L_$1_$w; mkdir -p $O; B=/Applications/Blender.app/Contents/MacOS/Blender
f=(work/${(C)w}_Trousers.npz work/${(C)w}_$([ $w = david ] && echo Polo || echo Shirt).npz); [ $1 = gardener_c ] && [ -f work/Enzo_Apron.npz ] && [ -n "$AP" ] && f+=(work/Enzo_Apron.npz)
$B -b --factory-startup -P build.py -- ${w}_base.blend $O/$w.blend $f 2>&1 | grep -E "rror|line [0-9]"
ls -la $O/$w.blend >&2; v=(${@:4}); p=(); for x in $v; do $B -b --factory-startup -P render.py -- $O/$w.blend $O/$w $x 2>&1 | grep -E "rror|line [0-9]" & p+=($O/${w}_$x.png); done; wait
~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py $3 3 660 $p
