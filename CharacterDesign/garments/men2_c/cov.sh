#!/bin/zsh
# cov.sh : covmask.py on the three motion sets (men2/unreal/t -> *_face4.png, gardener/unreal/e -> face4.png)
cd ${0:a:h}/..; B=/Applications/Blender.app/Contents/MacOS/Blender; r(){ $B -b --factory-startup -P men2/covmask.py -- $1 $2 $3 2>&1 | grep -E "^Q|rror|line"; }; T=men2/unreal/$1; Q=gardener/unreal/$2
r $Q/gardener.blend gardener/unreal/d/face.png $Q/face4.png & r $T/enzo.blend $T/enzo_face3.png $T/enzo_face4.png & r $T/david.blend $T/david_face3.png $T/david_face4.png & wait
