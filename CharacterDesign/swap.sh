#!/bin/zsh
# swap.sh NAME SET : other clothes on the character that is already placed and in the pose (no new placement)
cd /path/to/CharacterDesign
./ue.sh "import runpy,traceback
unreal.SystemLibrary.execute_console_command(None,'r.Streaming.FullyLoadUsedTextures 1')
try:
    m=runpy.run_path('$PWD/garments/wear.py'); m['dress_set']('$2',runpy.run_path('$PWD/garments/sets.py')['SETS']['$2']); m['wear_set']('$1','$2'); m['skin']('$1',mask='T_$2_BodyHide',fmask='T_$2_FaceHide',$(cat looks/$1.skin))
except Exception: print(traceback.format_exc())" | grep -E "rror|xcept|NO MAT|line"; sleep 2
