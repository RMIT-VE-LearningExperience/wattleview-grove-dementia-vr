#!/bin/zsh
# ready_m.sh LETTER : men2 with the motion weights (work_m, motionfix.py) -> men2/unreal/LETTER -> import as SD<LETTER> and SE<LETTER>. The approved sets (s) stay.
cd /path/to/CharacterDesign; G=$PWD/garments/men2_c; D=$G/unreal/$1; mkdir -p $D; B=/Applications/Blender.app/Contents/MacOS/Blender; cp $PWD/garments/men2/unreal/s/{david,enzo}_{body,face}.png $D/; export MG=${MG:-.5}
one() { w=$1; shift; mkdir -p $D/b; $B -b --factory-startup -P $G/build.py -- $G/${w}_base.blend $D/b/$w.blend $@; $B -b --factory-startup -P $G/neckfix.py -- $D/b/$w.blend $D/$w.blend; $B -b --factory-startup -P $G/export.py -- $D/$w.blend $D; }
one david $G/work/David_{Shoes,Trousers}.npz $G/work_m/David_{Polo,Badge}.npz 2>&1 | grep -E "rror|line [0-9]" & one enzo $G/work/Enzo_{Shoes,Trousers}.npz $G/work_m/Enzo_Shirt.npz 2>&1 | grep -E "rror|line [0-9]" & wait
$G/masks.sh $D $D | grep -E "seen|done|rror"
[ -n "$NOIMP" ] && exit
./garments/impset.sh SD$1 $D "['David_Polo','David_Trousers','David_Shoes','David_Badge']" "[]" david_body3.png david_face3.png | grep -E "rror|None|DONE|False"
./garments/impset.sh SE$1 $D "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes']" "[]" enzo_body3.png enzo_face3.png | grep -E "rror|None|DONE|False"
