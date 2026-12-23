cd /tmp/s17/p; S=/path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; B="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P /tmp/s17/view.py --"
$PY $S/motion/stripfix.py $S/Saved/star15/pd31.npz b.npz 30; $PY /tmp/s17/pose.py b.npz bp.npz 30,60,210 | grep rror
${=B} bp.npz /tmp/s17/p/b0.png 0 -.03 1.5 .24 >/dev/null 2>&1 & ${=B} bp.npz /tmp/s17/p/b1.png 1 -.03 1.5 .24 > /dev/null 2>&1 & ${=B} bp.npz /tmp/s17/p/b2.png 2 -.03 1.5 .24 >/dev/null 2>&1 & wait; ffmpeg -v error -y -i b0.png -i b1.png -i b2.png -filter_complex hstack=3 B.png
C="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P /tmp/s17/view2.py --"
${=C} bp.npz /tmp/s17/p/c0.png 1 -.045 1.545 .12 -1.0 >/dev/null 2>&1 & ${=C} bp.npz /tmp/s17/p/c1.png 1 -.03 1.54 .15 .2 >/dev/null 2>&1 & wait; ffmpeg -v error -y -i c0.png -i c1.png -filter_complex hstack=2 C.png
