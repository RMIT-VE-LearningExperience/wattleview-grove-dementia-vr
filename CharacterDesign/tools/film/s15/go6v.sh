#!/bin/zsh
# go4.sh : bake take David6, real joints of Unreal -> compare with the calculation
cd /path/to/CharacterDesign; rm -f /tmp/s15/live.json; echo WAIT > Saved/motion.status; ./ue.sh "import runpy; b=runpy.run_path('$PWD/motion/bake.py'); b['bake']('David6','$PWD/motion/data/take_David6.json','David_R2')
p=runpy.run_path('$PWD/motion/live.py'); p['go']('David_R2','/tmp/s15/live.json',[(str(f),'/Game/Stage1/Motion/AS_David6_Body',f/30) for f in range(0,366,15)])"; ./motion/wait.sh 40
