#!/bin/zsh
# var.sh IN OUT "build options" views... : build, blouse and look for one variant
cd /path/to/CharacterDesign/garments/cardigan; B=/Applications/Blender.app/Contents/MacOS/Blender; I=$1; O=$2; o=(${=3}); shift 3
$B -b --factory-startup -P build.py -- $PWD/$I.blend $PWD/${O}k.blend $o 2>&1 | grep -E "rror|sim|stretch" | cut -c1-120
$B -b --factory-startup -P blouse.py -- $PWD/${O}k.blend $PWD/$O.blend point=.018 fall=.050 ${=BL} 2>&1 | grep -E "rror|lift"; ./look.sh $O $*
