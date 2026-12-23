#!/bin/zsh
# fin82.sh SETNAME DIR : finish82 on s82/outfit.blend, export, masks, import
cd /path/to/CharacterDesign/garments/cardigan; B=/Applications/Blender.app/Contents/MacOS/Blender; D=$PWD/$2; mkdir -p $D; R(){ $B -b --factory-startup -P $* 2>&1 | grep -E "^Q (hidden|cuff|hem|nape|armpit|leg|skin|neck|frame|weights|sleeve)|rror|line [0-9]|Error"; }
R finish82.py -- $PWD/s82/outfit.blend $D/outfit.blend; R export.py -- $D/outfit.blend $D & R hidemask.py -- $D/outfit.blend $D/body.png & R hidemask.py -- $D/outfit.blend $D/face.png FaceHead & wait; ls $D | tr '\n' ' '
