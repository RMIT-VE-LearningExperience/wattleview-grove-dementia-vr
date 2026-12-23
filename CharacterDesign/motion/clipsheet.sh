#!/bin/zsh
# clipsheet.sh NAME [step] : contact sheet of the rendered frames -> /tmp/star3/sheet_NAME.jpg
cd /path/to/CharacterDesign; L=(); i=0; for f in Captures/clips/$1/*.png; do (( i % ${2:-12} == 0 )) && L+=($f); ((i++)); done
~/Documents/Unreal-Projects/_facefit/.venv/bin/python ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/sheet_$1.jpg 5 390 $L
