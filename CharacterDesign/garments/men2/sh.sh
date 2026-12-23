#!/bin/zsh
# sh.sh : shoes only, both men, quick look -> /tmp/men2/a.jpg
cd ${0:a:h}; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python
for w in david enzo; do ($PY shoes.py $w 2>&1 && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build.py -- ${w}_base.blend /tmp/men2/$w.blend work/${(C)w}_Shoes.npz 2>&1 | grep -E "^Q|rror|line [0-9]"; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render.py -- /tmp/men2/$w.blend /tmp/men2/$w ${1:-sl,s90,st,sb} $2 2>&1 | grep -E "rror|line [0-9]") & done; wait
$PY sheet.py /tmp/men2/a.jpg 1600 500 /tmp/men2/david_${^${(s:,:)${1:-sl,s90,st,sb}}}.png / /tmp/men2/enzo_${^${(s:,:)${1:-sl,s90,st,sb}}}.png
