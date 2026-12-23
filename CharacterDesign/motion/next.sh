#!/bin/zsh
# next.sh NAME SET SOLE : restart, place and dress, skeleton to motion/data, collar pictures in the idle -> /tmp/star3/c_NAME.jpg
cd /path/to/CharacterDesign; ./restart.sh ${DISC} || exit 1; ./motion/ready.sh $1${SFX:-_R1} $2 $3 || exit 1
./ue.sh "import runpy; runpy.run_path('$PWD/motion/dump.py')['skeleton']('$1${SFX:-_R1}','$PWD/motion/data/$1_skel.json')" | grep -E "SKEL|rror"; ./motion/neck.sh $1${SFX:-_R1} c_$1 | tail -1
./motion/formon.sh $1
