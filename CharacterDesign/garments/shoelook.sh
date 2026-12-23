#!/bin/zsh
# shoelook.sh DIR WHO OUT views.. : shoes (TR=1: also trousers) from work/ in Blender, one process for each view
cd /path/to/CharacterDesign/garments/$1; w=$2; O=/tmp/star11/sl_$1_$w${TR:+_tr}; mkdir -p $O; B=/Applications/Blender.app/Contents/MacOS/Blender; f=(${SH:-work/${(C)w}_Shoes.npz}); [ -n "$TR" ] && f+=(work/${(C)w}_Trousers.npz)
$B -b --factory-startup -P build.py -- ${w}_base.blend $O/$w.blend $f 2>&1 | grep -E "rror|line [0-9]"; p=(); for x in ${@:4}; do $B -b --factory-startup -P render.py -- $O/$w.blend $O/$w $x 2>&1 | grep -E "rror|line [0-9]" & p+=($O/${w}_$x.png); done; wait
~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py $3 3 660 $p </dev/null
