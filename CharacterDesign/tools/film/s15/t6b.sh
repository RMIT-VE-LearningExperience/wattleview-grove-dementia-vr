#!/bin/zsh
# still frames of the film shots and test views
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; rm -rf /tmp/s15/d9 /tmp/s15/look6
echo WAIT > Saved/motion.status; ./ue.sh "exec(open('/tmp/s15/d9.py').read())" | tail -1; ./motion/wait.sh 60; echo WAIT > Saved/motion.status; ./ue.sh "exec(open('/tmp/s15/look6b.py').read())" | tail -1; ./motion/wait.sh 40
$PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/s15/d9.jpg 3 660 /tmp/s15/d9/*.png; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/s15/look6.jpg 3 640 /tmp/s15/look6/*.png
