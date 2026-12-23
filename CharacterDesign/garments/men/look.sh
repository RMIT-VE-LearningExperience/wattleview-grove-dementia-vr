#!/bin/zsh
# look.sh david "0,40" [clay] : build + pictures (views in one process for each comma group)
cd ${0:a:h}; W=$1; shift; B=/Applications/Blender.app/Contents/MacOS/Blender; f=(); C=$2; n=0
for g in ${(s: :)1}; do $B -b --factory-startup -P render.py -- $W.blend $PWD/shots/$W $g $C 2>&1 | grep -E "^Q|rror|line [0-9]" & for v in ${(s:,:)g}; do f+=(shots/${W}_$v.png); done; done; wait
~/Documents/Unreal-Projects/_facefit/.venv/bin/python sheet.py shots/$W.jpg 1700 ${H:-620} $f
