cd /path/to/CharacterDesign; B=/Applications/Blender.app/Contents/MacOS/Blender; T=$1
( source Saved/star13/tools/david_shape.env; zsh Saved/star13/tools/try.sh $T .5 .3 ); grep -vE "badge|shoe" Saved/star13/$T/log.txt | cut -c1-200
mkdir -p Saved/star13/${T}f; F=$PWD/Saved/star13/${T}f/david.blend; $B -b --factory-startup -P Saved/star13/tools/fly.py -- $PWD/Saved/star13/$T/david.blend $F 2>&1 | grep -E "points in|rror"
$B -b --factory-startup -P /tmp/s14/wid.py -- $F 2>&1 | grep -E "^z12[69]|^z13|leg|rror" &
$B -b --factory-startup -P Saved/star13/tools/see.py -- $F /tmp/s14/legs.png .1 .45 Trousers,Shoes >/dev/null 2>&1 &
$B -b --factory-startup -P Saved/star13/tools/see.py -- $F /tmp/s14/top.png 1.3 .7 Polo,Trousers >/dev/null 2>&1 &
$B -b --factory-startup -P Saved/star13/tools/see.py -- $F /tmp/s14/leg.png .55 1.15 Trousers,Shoes >/dev/null 2>&1 & wait
cd /tmp/s14; ffmpeg -v error -y -i legs_0.png -i legs_1.png -i legs_2.png -i top_0.png -i top_1.png -i top_2.png -i leg_0.png -i leg_1.png -i leg_2.png -filter_complex "[0][1][2]hstack=3[a];[3][4][5]hstack=3[b];[6][7][8]hstack=3[c];[a][b][c]vstack=3,scale=1400:-1" see_$T.jpg
