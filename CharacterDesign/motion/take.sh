#!/bin/zsh
# take.sh NAME "[frames]" : solve the take, bake it, set the lights, test frames (list of frame numbers at 24 per second) -> /tmp/star3/take_NAME.jpg . NOBAKE=1: pictures only. SIZE=1920,1080
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; N=$1
if [ -z "$NOBAKE" ]; then $PY motion/takes.py $N || exit 1; time ./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$N','$PWD/motion/data/take_$N.json','${N}${SFX:-_R1}')" | grep -E "BAKED|rror"; fi
rm -rf Captures/clips/test_$N; rm -f Saved/motion.status
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); s=runpy.run_path('$PWD/motion/takes.py',run_name='x')['SHOTS']['$N']; s=${SHOT:-s}; c['light'](${LIGHT}); c['frames']('${N}${SFX:-_R1}','$N',s,$2,size=(${SIZE:-960,540}),out='$PWD/Captures/clips/test_$N/')" | grep -E "FRAMES|rror"
./motion/wait.sh 60; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/take_$N.jpg ${COLS:-3} ${W:-640} Captures/clips/test_$N/*.png
