#!/bin/zsh
# post.sh SET(small letters, e.g. s82s) : post82 on s82p, export, import, put on Maria in her present pose
cd /path/to/CharacterDesign/garments; B=/Applications/Blender.app/Contents/MacOS/Blender; D=$PWD/cardigan/$1; U=${(U)1[1]}${1[2,-1]}; mkdir -p $D
$B -b --factory-startup -P cardigan/post82.py -- $PWD/cardigan/s82p/outfit.blend $D/outfit.blend 2>&1 | grep -E "^Q (turned|hem)|rror|line"; $B -b --factory-startup -P cardigan/export.py -- $D/outfit.blend $D 2>&1 | grep -E "rror|line"; cp cardigan/s82p/body.png cardigan/s82p/face.png $D/
cd ..; ./garments/impset.sh $U $D "['Maria_Cardigan','Maria_Blouse','Maria_Trousers','Maria_Shoes']" "[]" | tail -1; ./swap.sh Maria82_A8 $U
