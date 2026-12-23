#!/bin/zsh
# go.sh david "l0,l40 l90,l180" "Shoes Trousers" [clay] : assemble the parts in work/ and look -> /tmp/men2/WHO.jpg
cd ${0:a:h}; w=$1; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; B=/Applications/Blender.app/Contents/MacOS/Blender; f=(); for p in ${(s: :)3}; do f+=(work/${(C)w}_$p.npz); done
$B -b --factory-startup -P build.py -- ${w}_base.blend /tmp/men2/$w.blend $f 2>&1 | grep -E "^Q|rror|line [0-9]"; p=()
for g in ${(s: :)2}; do $B -b --factory-startup -P render.py -- /tmp/men2/$w.blend /tmp/men2/$w $g $4 2>&1 | grep -E "rror|line [0-9]" & for v in ${(s:,:)g}; do p+=(/tmp/men2/${w}_$v.png); done; done; wait; $PY sheet.py /tmp/men2/$w.jpg ${W:-1700} ${H:-800} $p
