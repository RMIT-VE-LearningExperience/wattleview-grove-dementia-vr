#!/bin/zsh
# t.sh NAME TAG : the clothes test of the person that is ready: 33 pictures and 3 sheets /tmp/star3/{walk,rom,idle}_TAG.jpg
cd /path/to/CharacterDesign; rm -f Captures/motion/$2_*(N)
./ue.sh "import runpy
runpy.run_path('$PWD/motion/test.py')['T']('$1','$2')"; ./motion/wait.sh 60
P=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; S=~/Documents/Unreal-Projects/_facefit/sheet.py; C=Captures/motion/$2
$P $S /tmp/star3/walk_$2.jpg 6 330 ${C}_walk_*.png & $P $S /tmp/star3/rom_$2.jpg 6 330 ${C}_rom_*.png & $P $S /tmp/star3/idle_$2.jpg 3 500 ${C}_idle_*.png; wait
