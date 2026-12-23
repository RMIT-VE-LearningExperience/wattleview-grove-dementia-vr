#!/bin/zsh
# newsetE.sh KEY TRYTAG [TEX=1] : Saved/star13/TRYTAG/enzo.blend -> Unreal set SE<KEY>
cd /path/to/CharacterDesign; D=$PWD/garments/men2_c/unreal/e$1; F=$PWD/garments/men2_c/fabrics; mkdir -p $D; cp Saved/star13/$2/enzo.blend $D/; cp garments/men2_c/unreal/ew/enzo_{body3,face4}.png $D/
[ -n "$FACE" ] && cp "$FACE" $D/enzo_face4.png  # own face mask (collar_low.py + facemask_fill.py)
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P garments/men2_c/export.py -- $D/enzo.blend $D 2>&1 | grep -E "rror|line [0-9]"
T="[]"; [ -n "$TEX" ] && T="[('$F/Plaid3_Colour.png','MPlaid3_Colour','C'),('$F/Plaid3_NormalDX.png','MPlaid3_NormalDX','N'),('$F/Plaid3_Surface.png','MPlaid3_Surface','M')]"
./garments/impset.sh SE$1 $D "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes']" "$T" enzo_body3.png enzo_face4.png | tail -1
