#!/bin/zsh
# full.sh NAME SET "stoop=..,neck=..,drop=..,sole=.." TAG "(views)" [dress|nodress] : look + hair, pose, clothes set, skin tint and masks, then the pictures
cd /path/to/CharacterDesign; N=$1; O=$PWD/Captures/persons
[ "$6" = nodress ] || NOFRONT=1 ./dress.sh $N dress "$(cat looks/$N.txt)" "('front_face',)"
[ "$6" = nodress ] || ./pose.sh $N "$3" | grep -iE "rror|xcept"
./ue.sh "import runpy,traceback,studio
unreal.SystemLibrary.execute_console_command(None,'r.Streaming.FullyLoadUsedTextures 1')
try:
    m=runpy.run_path('$PWD/garments/wear.py'); m['dress_set']('$2',runpy.run_path('$PWD/garments/sets.py')['SETS']['$2']); m['wear_set']('$N','$2'); m['skin']('$N',mask='T_$2_BodyHide',fmask='T_$2_FaceHide',$(cat looks/$N.skin)); [runpy.run_path('$PWD/garments/bruise/on.py')['put']('$N',x) for x in '$BRUISE'.split()]; studio.capture('$N','warm','$O',only=('front_body','front_face'))
except Exception: print(traceback.format_exc())" | grep -E "rror|xcept|ON|BRUISE|NO MAT|SKIN"; sleep 3
./ue.sh "import studio
print(studio.capture('$N','$4','$O',only=$5))" | tail -1
