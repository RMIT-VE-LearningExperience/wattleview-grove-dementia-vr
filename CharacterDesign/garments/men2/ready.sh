#!/bin/zsh
# ready.sh LETTER : men2/*.blend -> neckfix -> FBX -> masks in men2/unreal/LETTER -> import as SD<LETTER> and SE<LETTER>
cd /path/to/CharacterDesign; G=$PWD/garments/men2; D=$G/unreal/$1; mkdir -p $D; B=/Applications/Blender.app/Contents/MacOS/Blender; cp $G/{david,enzo}_{body,face}.png $D/
for w in david enzo; do ( $B -b --factory-startup -P $G/neckfix.py -- $G/$w.blend $D/$w.blend 2>&1 | grep -E "^Q|rror|line"; $B -b --factory-startup -P $G/export.py -- $D/$w.blend $D 2>&1 | grep -E "rror|line" ) & done; wait
$G/masks.sh $D $D
./garments/impset.sh SD$1 $D "['David_Polo','David_Trousers','David_Shoes','David_Badge']" "[]" david_body3.png david_face3.png | grep -E "rror|None|DONE|False"
./garments/impset.sh SE$1 $D "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes']" "${TEXE:-[]}" enzo_body3.png enzo_face3.png | grep -E "rror|None|DONE|False"
