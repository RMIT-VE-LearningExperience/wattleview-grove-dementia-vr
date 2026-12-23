#!/bin/zsh
# hairsweep.sh NAME "colour dict" item item ... : one front and three-quarter capture for each hair item
cd /path/to/CharacterDesign; N=$1 C=$2; shift 2; B=$(cat looks/$N.txt)
for h in $*; do L=$(echo "$B" | sed -E "s#Hair/WI_Hair_[A-Za-z_0-9]+#Hair/WI_Hair_$h#; s#colour=dict\([^)]*\)#colour=dict($C)#")
NOFRONT=1 ./dress.sh $N H_${N}_$h "$L" "('front_face','three_quarter_face')" | grep -E "rror|WARN"; done
F=~/Documents/Unreal-Projects/_facefit; $F/.venv/bin/python $F/sheet.py /tmp/maria/hair_$N.jpg $(($# * 2)) 260 $(for h in $*; do echo Captures/persons/H_${N}_${h}_front_face.png Captures/persons/H_${N}_${h}_three_quarter_face.png; done)
