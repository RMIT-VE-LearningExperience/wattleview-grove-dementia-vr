#!/bin/zsh
# tb.sh NAME TAKE "[times s]" "[cams: (a,d,z,fov)]" : bake data/take_TAKE.json as TAKE, picture at each time (camera i of the list goes with time i) -> /tmp/star3/tb_TAKE.jpg . LIGHT, NOBAKE as in take.sh
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; N=$1; K=$2
if [ -z "$NOBAKE" ]; then ./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$K','$PWD/motion/data/take_$K.json','${N}${SFX:-_R1}')" | grep -E "BAKED|rror"; fi
rm -rf Captures/clips/test_$K; rm -f Saved/motion.status
./ue.sh "import runpy
c=runpy.run_path('$PWD/motion/clip.py'); T=$3; C=$4; C=(C*99)[:len(T)]; s=[dict(t=(t,t+2/24.),a=c_[0],d=c_[1],z=c_[2],fov=c_[3],x=(c_[4] if len(c_)>4 else 0.),up=0,f=8.) for t,c_ in zip(T,C)]; c['light'](${LIGHT}); c['frames']('${N}${SFX:-_R1}','$K',s,[2*i for i in range(len(T))],size=(${SIZE:-800,800}),out='$PWD/Captures/clips/test_$K/')" | grep -E "FRAMES|rror"
./motion/wait.sh 90; $PY ~/Documents/Unreal-Projects/_facefit/sheet.py /tmp/star3/tb_$K.jpg ${COLS:-4} ${W:-470} Captures/clips/test_$K/*.png
