#!/bin/zsh
# seen.sh KEY POSED.npz TAG [z0 z1] : visible skin through the clothes, 7 frames x 8 sides -> /tmp/seen/TAG
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; mkdir -p /tmp/seen; $PY garments/seen_pose.py $1 $2 /tmp/seen/$3.npz && /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garments/seen.py -- /tmp/seen/$3.npz /tmp/seen/$3 $4 $5 2>&1 | grep -E "SEEN|rror" | sed "s/^/$3 /"
