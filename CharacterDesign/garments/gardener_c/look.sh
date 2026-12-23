#!/bin/zsh
# look.sh "views" OUT.jpg W H npz... : build enzo_base + parts and render each view in its own Blender (parallel)
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; mkdir -p /tmp/gard; V=$1; O=$2; W=$3; H=$4; shift 4
$B -b --factory-startup -P build.py -- enzo_base.blend /tmp/gard/enzo.blend $@ 2>&1 | grep -E "rror|line [0-9]"; p=()
for v in ${=V}; do $B -b --factory-startup -P render.py -- /tmp/gard/enzo.blend /tmp/gard/enzo $v 2>&1 | grep -E "rror|line [0-9]" & p+=(/tmp/gard/enzo_$v.png); done; wait; $PY sheet.py $O $W $H $p
