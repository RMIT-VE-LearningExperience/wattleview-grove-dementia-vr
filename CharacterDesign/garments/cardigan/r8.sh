#!/bin/zsh
# r.sh OUT "roundneck options" views... : refit k3 to the new body, round-neck top, look
cd /path/to/CharacterDesign/garments/cardigan; B=/Applications/Blender.app/Contents/MacOS/Blender; O=$1; o=(${=2}); shift 2
$B -b --factory-startup -P ../refit.py -- $PWD/k3.blend $PWD/r8b.blend $PWD/../../_tools/A6old.json $PWD/../../_tools/A8.json 2>&1 | grep -E "^Q|rror|line [0-9]"
$B -b --factory-startup -P roundneck.py -- $PWD/r8b.blend $PWD/$O.blend $o 2>&1 | grep -E "^Q|rror|line [0-9]"; ./look.sh $O $*
