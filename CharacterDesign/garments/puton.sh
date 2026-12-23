#!/bin/zsh
# puton.sh NAME SET : put a clothes set and its masks on a person who is already placed (the pose stays)
cd /path/to/CharacterDesign; ./ue.sh "import runpy,traceback
try:
    m=runpy.run_path('$PWD/garments/wear.py'); m['dress_set']('$2',runpy.run_path('$PWD/garments/sets.py')['SETS']['$2']); m['wear_set']('$1','$2'); m['skin']('$1',mask='T_$2_BodyHide',fmask='T_$2_FaceHide',$(cat looks/$1.skin))
except Exception: print(traceback.format_exc())" | grep -E "rror|NO MAT"; sleep 2
