#!/bin/zsh
# ready_c.sh LETTER_MEN LETTER_G : the clothes with the new collars (men2_c, gardener_c): collarfix -> work_m -> FBX, masks -> import as NEW sets SD/SE<LETTER_MEN>, SG<LETTER_G>. NOIMP=1: files only
cd ${0:a:h}; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; export IT=5 K=4; mkdir -p men2_c/work_m gardener_c/work_m; T=$PWD/men2_c/unreal/$1; Q=$PWD/gardener_c/unreal/$2; mkdir -p $T $Q
SL=1 $PY men2_c/collarfix.py men2_c david men2_c/work_m0/David_Polo.npz men2_c/work_m men2_c/work_m0/David_Badge.npz & $PY men2_c/collarfix.py men2_c enzo men2_c/work_m0/Enzo_Shirt.npz men2_c/work_m & $PY men2_c/collarfix.py gardener_c enzo gardener_c/work_m0/Enzo_Shirt.npz gardener_c/work_m gardener_c/work/Enzo_Apron.npz & wait
(NOIMP=1 men2_c/ready_m.sh $1 & NOIMP=1 gardener_c/pack_m.sh $2 & wait) | grep -E "rror|points put|seen"
B=/Applications/Blender.app/Contents/MacOS/Blender; r(){ $B -b --factory-startup -P men2_c/covmask.py -- $1 $2 $3 2>&1 | grep -E "^Q|rror|line"; }
r $Q/gardener.blend gardener/unreal/d/face.png $Q/face4.png & r $T/enzo.blend $T/enzo_face3.png $T/enzo_face4.png & r $T/david.blend $T/david_face3.png $T/david_face4.png & wait
[ -n "$NOIMP" ] && exit

IMPONLY=1 gardener_c/pack_m.sh $2; ./impset.sh SD$1 $T "['David_Polo','David_Trousers','David_Shoes','David_Badge']" "[]" david_body3.png david_face4.png | tail -1; ./impset.sh SE$1 $T "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes']" "[]" enzo_body3.png enzo_face4.png | tail -1
