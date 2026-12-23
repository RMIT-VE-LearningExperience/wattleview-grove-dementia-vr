#!/bin/zsh
# hair.sh VERSION "opts"
cd /path/to/CharacterDesign/garments/hair; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P makehair.py -- data/Enzo_F5.verts.json $PWD/data/hairE$1.abc /tmp/star5/hE.png "$2" 2>&1 | grep -E "^Q|rror|line [0-9]"; cd ../..; python3 _tools/g.py /tmp/star5/hE.jpg 600 640 4 /tmp/star5/hE_{front,q,side,back}.png
