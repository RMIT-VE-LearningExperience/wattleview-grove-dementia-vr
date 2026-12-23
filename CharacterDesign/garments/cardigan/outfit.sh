#!/bin/zsh
# outfit.sh BODY SETDIR "roundneck options" HEM_RAISE : full outfit for a woman. BODY = _tools/BODY.json. Result garments/cardigan/SETDIR/{outfit.blend,Maria_*.fbx,body.png,face.png}
cd /path/to/CharacterDesign/garments/cardigan; B=/Applications/Blender.app/Contents/MacOS/Blender; D=$PWD/$2; mkdir -p $D; R(){ $B -b --factory-startup -P $* 2>&1 | grep -E "^Q (hidden|joints|top|trouser|sole under)|rror|line [0-9]"; }
R ../refit.py -- $PWD/k3.blend $D/a.blend $PWD/../../_tools/A6old.json $PWD/../../_tools/$1.json; R roundneck.py -- $D/a.blend $D/b.blend ${=3}; R ../shoes/fitshoes.py -- $D/b.blend $D/outfit.blend ${4:-.022}
R export.py -- $D/outfit.blend $D & R hidemask.py -- $D/outfit.blend $D/body.png & R hidemask.py -- $D/outfit.blend $D/face.png FaceHead & wait; rm -f $D/a.blend* $D/b.blend*; ls $D | tr '\n' ' '
