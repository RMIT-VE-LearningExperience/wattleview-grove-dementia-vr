#!/bin/zsh
# perf.sh NAME [frames|all "FILE NAME"] : solve and bake take <NAME>2; test frames -> /tmp/star3/take_NAME2.jpg, or "all": full render -> Clips/. LIGHT as in take.sh; NOBAKE=1
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; N=$1; K=${N}2; O=$PWD/Captures/clips
if [ -z "$NOBAKE" ]; then $PY motion/perf.py $N $K || exit 1; ./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$K','$PWD/motion/data/take_$K.json','${N}${SFX:-_R1}')" | grep -E "BAKED|rror"; fi
rm -f Saved/motion.status; if [ "$2" = all ]; then W=${WHICH:-None}; D=$O/$K; S=${SIZE:-1920,1080}; [ -z "$WHICH" ] && rm -rf $D; else W=$2; D=$O/test_$K; S=${SIZE:-960,540}; rm -rf $D; fi
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); s=runpy.run_path('$PWD/motion/perf.py',run_name='x')['SHOTS2']['$N']; c['light'](${LIGHT}); c['frames']('${N}${SFX:-_R1}','$K',s,$W,size=($S),out='$D/')" | grep -E "FRAMES|rror"
[ "$2" = all ] && exit 0
./motion/wait.sh 90; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/take_$K.jpg ${COLS:-4} ${WD:-470} $D/*.png
