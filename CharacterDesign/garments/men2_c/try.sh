#!/bin/zsh
# try.sh david|enzo [views] : finish the shirt from the stored simulation and look at the collar -> /tmp/star3/col/try_WHO.jpg (run in men2_c or gardener_c)
D=$PWD; w=$1; V=${2:-n n40 n90 nb}; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; B=/Applications/Blender.app/Contents/MacOS/Blender; O=/tmp/star3/col/b_$w; mkdir -p $O
$PY shirt.py $w ${SIM:-nosim} 2>&1 | grep -E "rror|line|design|scale"; f=(work/${(C)w}_Trousers.npz work/${(C)w}_$([ $w = david ] && echo Polo || echo Shirt).npz)
$B -b --factory-startup -P build.py -- ${w}_base.blend $O/$w.blend $f 2>&1 | grep -E "rror|line [0-9]"; p=()
for v in ${=V}; do $B -b --factory-startup -P render.py -- $O/$w.blend $O/$w $v 2>&1 | grep -E "rror|line [0-9]" & p+=($O/${w}_$v.png); done; wait; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/col/try_$w.jpg 4 500 $p
