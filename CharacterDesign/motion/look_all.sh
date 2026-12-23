#!/bin/zsh
# look_all.sh PERSON TAKE SOLE : bake the take on the placed person and make the fixed assessment pictures
cd /path/to/CharacterDesign; rm -rf /tmp/assess/$2; mkdir -p /tmp/assess/$2; echo WAIT > Saved/motion.status
./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$2','$PWD/motion/data/take_$2.json','$1')" | grep -E "BAKED|rror|line"
./ue.sh "import runpy; A=runpy.run_path('$PWD/motion/assess.py'); H=None
if '$2'.startswith('David'): P=runpy.run_path('$PWD/motion/scene_david.py')['P']; H=lambda t:P['at']('$1','$2',t)
A['go']('$1','$2',$3,H)" | grep -E "QUEUED|rror" | tail -1; ./motion/wait.sh 100; ./motion/assess.sh $2; ./mem.sh
