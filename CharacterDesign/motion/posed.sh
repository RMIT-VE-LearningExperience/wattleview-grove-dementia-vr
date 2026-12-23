#!/bin/zsh
# posed.sh NAME TAKE T OUT.json : put the person in the pose of a take (already baked) at time T, dump the posed meshes
cd /path/to/CharacterDesign; COLS=1 W=400 SIZE=400,400 NOBAKE=1 ./motion/tb.sh $1 $2 "[$3]" "[(${CAM:-0},95,143,26)]" >/dev/null
./ue.sh "import runpy,traceback
try: m=runpy.run_path('$PWD/motion/posed.py'); m['dump']('$1${SFX:-_R1}','$4'); m['joints']('$1${SFX:-_R1}','$4.j')
except Exception: print(traceback.format_exc()[-1200:])" | grep -v '^$'
