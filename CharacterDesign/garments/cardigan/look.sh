#!/bin/zsh
# look.sh FILE(no .blend) views... : render the views in parallel and join them
cd /path/to/CharacterDesign/garments/cardigan; T=$1; shift; f=()
for v in $*; do /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P render.py -- $T.blend $PWD/shots/$T $v 2>&1 | grep -E "rror|Trace" & f+=(shots/${T}_$v.png); done; wait
~/Documents/Unreal-Projects/_facefit/.venv/bin/python /tmp/star3/g.py $PWD/shots/$T.jpg 660 660 3 $f
