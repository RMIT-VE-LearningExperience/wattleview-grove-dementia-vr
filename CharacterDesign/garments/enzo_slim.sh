#!/bin/zsh
# enzo_slim.sh TAG : slim shirt for Enzo (tucked, small ease; env SEW waist, SEB belt, SEC chest, SHANG, SHANGB, SFOLD) + the trousers, belt and shoes of set SErc -> Saved/star13/TAG/enzo.blend, clay picture /tmp/s13/K_TAG.png. Then: garments/enzo_tools/newsetE.sh KEY TAG
cd /path/to/CharacterDesign; B=/Applications/Blender.app/Contents/MacOS/Blender; S=$PWD/Saved/star13; mkdir -p $S/$1 /tmp/s13
export SHAPE=1 RISE=6.2 BELT=.85 SIDE=1 TUCKE=.6 UNDER=.2 TAILL=.4 FOLD=${SFOLD:-.8} LEG=.5 TORSO=.3 EW=${SEW:-1.} EB=${SEB:-1.7} EC=${SEC:-1.} HANG=${SHANG:-.12} HANGB=${SHANGB:-.35}
$B -b --factory-startup -P garments/rebody.py -- $PWD/garments/men2_c/unreal/ew/enzo.blend $S/Enzo_old_body.json $S/Enzo_R2_body.json $S/$1/shirt.blend 2>&1 | grep -E "^Q (Shirt|ringcut|side)|rror|line [0-9]"
$B -b --factory-startup -P garments/enzo_tools/enzo_join.py -- $S/$1/shirt.blend $S/${TR:-ec}/tr.blend $S/$1/enzo.blend 2>&1 | grep -E "rror|line [0-9]"
[ -n "$FLY" ] && { $B -b --factory-startup -P garments/enzo_tools/fly.py -- $S/$1/enzo.blend $S/$1/f.blend 2>&1 | grep -E "rror|line [0-9]"; mv $S/$1/f.blend $S/$1/enzo.blend; }
$B -b --factory-startup -P garments/enzo_tools/clay.py -- $S/$1/enzo.blend /tmp/s13/k_$1.png 2>&1 | grep -E "rror"; ffmpeg -v error -y -i /tmp/s13/k_$1_0.png -i /tmp/s13/k_$1_1.png -i /tmp/s13/k_$1_2.png -i /tmp/s13/k_$1_3.png -filter_complex hstack=4 /tmp/s13/K_$1.png
