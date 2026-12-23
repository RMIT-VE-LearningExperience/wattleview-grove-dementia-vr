cd /path/to/CharacterDesign; T=$1; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; PT=.004 PS=.004 $PY garments/posedrape.py david $2 /tmp/s15/$T.npz 2>&1 | grep -E "rror|line|taut|folds"
B=(/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garments/drapepic.py -- /tmp/s15/$T.npz)
./garments/newdrape.sh david sf /tmp/s15/$T.npz | grep SEEN & $B /tmp/s15/q1.png 1.0 1.5 0,-35,35,180 2>&1 | grep -i error & wait; cp $T.npz Saved/star15/drape/ 2>/dev/null || cp /tmp/s15/$T.npz Saved/star15/drape/
