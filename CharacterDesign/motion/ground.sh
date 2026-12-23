#!/bin/zsh
# ground.sh NAME SET Z_CM : height of a dressed person; the clothes are separate actors, so put them on again. Maria's take uses her stand pose, which contains the sole: Z 0
cd /path/to/CharacterDesign; ./ue.sh "import studio,runpy
a=studio.find_actor('$1'); a.set_actor_location(unreal.Vector(0,0,$3),False,False)
m=runpy.run_path('$PWD/garments/wear.py'); m['wear_set']('$1','$2'); m['skin']('$1',mask='T_$2_BodyHide',fmask='T_$2_FaceHide',$(cat looks/$1.skin))" | grep -E "rror|SKIN"
