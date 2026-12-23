#!/bin/zsh
# all.sh [david enzo] : everything again from WHO_base.blend. Steps can be left out: SKIP="fit" keeps the simulated clothes in work/, SKIP="fit draw" also leaves the pictures out
cd ${0:a:h}; PY=${PY:-~/Documents/Unreal-Projects/_facefit/.venv/bin/python}; PY=${~PY}; B=/Applications/Blender.app/Contents/MacOS/Blender; mkdir -p work fbx shots /tmp/men2; W=(${@:-david enzo}); [[ $# = 0 ]] && W=(david enzo)
bl() { $B -b --factory-startup -P $@ 2>&1 | grep -E "^Q|rror|line [0-9]"; }
one() { [[ -n $ONLY ]] && echo; w=$1; n=${(C)w}; top=Polo; ex=(work/David_Badge.npz); [[ $w = enzo ]] && top=Shirt && ex=()
  if [[ $SKIP != *fit* ]]; then $PY pose.py $w; $PY shoes.py $w; $PY trousers.py $w; $PY shirt.py $w; [[ $w = david ]] && $PY badge.py david; fi
  bl build.py -- ${w}_base.blend $w.blend work/${n}_Shoes.npz work/${n}_Trousers.npz work/${n}_$top.npz $ex
  bl hidemask.py -- $w.blend ${w}_body.png ${w}_face.png; bl export.py -- $w.blend fbx
  if [[ $SKIP != *draw* ]]; then bl render.py -- $w.blend /tmp/men2/$w 0,40,90,180 mask; bl render.py -- $w.blend /tmp/men2/$w t0,n,n40,n90,nb,sl,st,e,h mask; q=/tmp/men2/${w}_; $PY sheet.py shots/${w}_sheet.jpg 1800 1400 ${q}0.png ${q}40.png ${q}90.png ${q}180.png / ${q}t0.png ${q}n40.png ${q}nb.png / ${q}n.png ${q}sl.png ${q}st.png; fi }
if [[ $SKIP != *fit* && -z $NODUMP ]]; then for w in david enzo; do bl dump.py -- ${w}_base.blend work/$w.npz; done; $PY headfix.py enzo david; fi
for w in $W; do one $w > /tmp/men2/all_$w.log 2>&1 & done; wait; for w in $W; do cat /tmp/men2/all_$w.log; done
