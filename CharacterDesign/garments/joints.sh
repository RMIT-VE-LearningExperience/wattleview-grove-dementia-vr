#!/bin/zsh
# joints.sh PERSON TAKE KEY : reference joints of the placed person and the real joints of the take (bake + live.py) -> Saved/star15/drape/KEY_ref.json, KEY_live.json
cd /path/to/CharacterDesign; O=$PWD/Saved/star15/drape; rm -f $O/$3_live.json; echo WAIT > Saved/motion.status
./ue.sh "import runpy; runpy.run_path('$PWD/garments/refbones.py')['go']('$1','$O/$3_ref.json'); b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('$2','$PWD/motion/data/take_$2.json','$1')
p=runpy.run_path('$PWD/motion/live.py'); p['go']('$1','$O/$3_live.json',[(str(f),'/Game/Stage1/Motion/AS_$2_Body',f/30) for f in range(0,346,15)])" | grep -E "REF|BAKED|rror|QUEUED|line"; ./motion/wait.sh 40; ls $O | grep $3
