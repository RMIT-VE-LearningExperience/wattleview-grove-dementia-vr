#!/bin/zsh
# masks.sh FOLDER : FOLDER holds {david,enzo}_{body,face}.png of hidemask.py ; result {david,enzo}_{body3,face3}.png
cd /path/to/CharacterDesign; D=$1; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; T=$(mktemp -d)
for w in david enzo; do ( $PY garments/men2/bodymask.py $w $D/${w}_body.png $D/${w}_body2.png; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garments/men2/manmask.py -- ${2:-$PWD/garments/men2}/$w.blend $D/${w}_body2.png $D/${w}_body3.png $D/${w}_face3.png 2>&1 | grep -E "^Q|rror|line"; $PY garments/men2/clean.py $D/${w}_body3.png $D/${w}_face3.png; echo $w done ) > $T/$w & done; wait; cat $T/*
