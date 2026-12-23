#!/bin/zsh
# cmp3.sh OUT.png NPZ... : David's polo offline, front and picture-right shoulder, one column for each file
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; BL=/Applications/Blender.app/Contents/MacOS/Blender
o=$1; shift; i=0; a=(); b=()
one() { TRUE=/tmp/s17/trued SOLE=.025 $PY /tmp/s17/pose_t.py $1 /tmp/s17/v_$2.npz 30,120 >/tmp/s17/pt_$2.log 2>&1; $BL -b --factory-startup -P /tmp/s17/view4.py -- /tmp/s17/v_$2.npz /tmp/s17/v_$2f.png 0 0 1.42 .46 0 >/tmp/s17/bl_$2.log 2>&1; $BL -b --factory-startup -P /tmp/s17/view4.py -- /tmp/s17/v_$2.npz /tmp/s17/v_$2s.png 0 -.08 1.44 .34 -.9 >>/tmp/s17/bl_$2.log 2>&1; }
for f in $@; do i=$((i+1)); rm -f /tmp/s17/v_$i[fs].png; one $f $i & a+=(/tmp/s17/v_${i}f.png); b+=(/tmp/s17/v_${i}s.png); done; wait
$PY /tmp/s17/crop.py $o 0,0,900,900 .7 $i $a $b
