#!/bin/zsh
# ready_m2.sh LETTER_MEN LETTER_G : collarfix.py on the motion weights (work_m0 = after motionfix.py) -> work_m -> FBX, masks (covmask.py), import as SD/SE<LETTER_MEN> and SG<LETTER_G>. New letters only: the approved sets stay.
cd ${0:a:h}/..; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; export IT=5 K=4
for f in men2 gardener; do [ -d $f/work_m0 ] || cp -R $f/work_m $f/work_m0; done
SL=1 $PY men2/collarfix.py men2 david men2/work_m0/David_Polo.npz men2/work_m men2/work_m0/David_Badge.npz & $PY men2/collarfix.py men2 enzo men2/work_m0/Enzo_Shirt.npz men2/work_m & $PY men2/collarfix.py gardener enzo gardener/work_m0/Enzo_Shirt.npz gardener/work_m gardener/work/Enzo_Apron.npz & wait
(NOIMP=1 men2/ready_m.sh $1 & NOIMP=1 gardener/pack_m.sh $2 & wait) | grep -E "rror|points put|seen"
men2/cov.sh $1 $2; T=$PWD/men2/unreal/$1
IMPONLY=1 gardener/pack_m.sh $2; ./impset.sh SD$1 $T "['David_Polo','David_Trousers','David_Shoes','David_Badge']" "[]" david_body3.png david_face4.png | tail -1; ./impset.sh SE$1 $T "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes']" "[]" enzo_body3.png enzo_face4.png | tail -1
