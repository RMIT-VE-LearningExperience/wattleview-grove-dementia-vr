#!/bin/zsh
# sh.sh : shoes only, both men, quick look -> /tmp/men/a.jpg
cd ${0:a:h}; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
for w in david enzo; do ($PY shoes.py $w 2>&1 && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build.py -- ${w}_base.blend /tmp/men/$w.blend work/${(C)w}_Shoes.npz 2>&1 | grep -E "^Q|rror|line [0-9]"; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render.py -- /tmp/men/$w.blend /tmp/men/$w ${1:-sl,s90,st,sb} $2 2>&1 | grep -E "rror|line [0-9]") & done; wait
$PY sheet.py /tmp/men/a.jpg 1600 500 /tmp/men/david_${^${(s:,:)${1:-sl,s90,st,sb}}}.png / /tmp/men/enzo_${^${(s:,:)${1:-sl,s90,st,sb}}}.png
