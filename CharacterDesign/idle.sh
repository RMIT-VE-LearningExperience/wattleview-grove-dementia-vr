#!/bin/zsh
# idle.sh NAME SET SOLE_CM TAG "(views)" [TIME] : MetaHuman's OWN calm idle pose (mhc_mh001_fmn_b_idle), then the clothes set, skin and masks, then pictures.
# The character must be placed (dress.sh). SOLE_CM lifts the person so that the shoes stand on the floor.
cd /path/to/CharacterDesign; N=$1
./ue.sh "import runpy,traceback,studio
unreal.SystemLibrary.execute_console_command(None,'r.Streaming.FullyLoadUsedTextures 1')
try:
    runpy.run_path('$PWD/garments/stand.py')['apply']('$N','/MetaHumanCharacter/Optional/Animation/TemplateAnimations/Technical_Loops/Idle/mhc_mh001_fmn_b_idle',${6:-1.0})
    a=studio.find_actor('$N'); l=a.get_actor_location(); a.set_actor_location(unreal.Vector(l.x,l.y,$3),False,False)
    m=runpy.run_path('$PWD/garments/wear.py'); m['dress_set']('$2',runpy.run_path('$PWD/garments/sets.py')['SETS']['$2']); m['wear_set']('$N','$2'); m['skin']('$N',mask='T_$2_BodyHide',fmask='T_$2_FaceHide',$(cat looks/$N.skin))
except Exception: print(traceback.format_exc())" | grep -E "rror|xcept|NO MAT|line"; sleep 2
./ue.sh "import studio
studio.capture('$N','warm','$PWD/Captures/persons',only=('front_body',)); print(studio.capture('$N','$4','$PWD/Captures/persons',only=$5))" | tail -1
