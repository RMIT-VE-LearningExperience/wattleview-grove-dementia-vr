#!/bin/zsh
# test3.sh NAME "[frames]" : bake take NAME3 on NAME_R2 and make test frames (24 per second) -> /tmp/s14/t_NAME.jpg . NOBAKE=1, SIZE=960,540, LIGHT
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; N=$1; K=${N}3; O=$PWD/Captures/clips/test_$K; rm -rf $O; rm -f Saved/motion.status
[ -z "$NOBAKE" ] && ./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$K','$PWD/motion/data/take_$K.json','${N}_R2')" | grep -E "BAKED|rror"
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); s=runpy.run_path('$PWD/motion/perf3.py',run_name='x')['SHOTS2']['$N']; c['light'](${LIGHT}); c['frames']('${N}_R2','$K',s,$2,size=(${SIZE:-960,540}),out='$O/')" | grep -E "FRAMES|rror"
./motion/wait.sh 100; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/s14/t_$N.jpg ${COLS:-4} ${WD:-500} $O/*.png
