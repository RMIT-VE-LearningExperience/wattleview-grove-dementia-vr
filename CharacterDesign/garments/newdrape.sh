#!/bin/zsh
# newdrape.sh david|maria|garden KEY POSED.npz : draped clothes -> masks -> visible-skin test -> blend -> FBX (files only; import with IMP=1). Sets SD<KEY>, S82<KEY>, SG<KEY>.
cd /path/to/CharacterDesign; PY=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; BL="/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup"; N=$3
case $1 in
 david) S=SD$2; D=$PWD/garments/men2_c/unreal/$2; I=Saved/star13/w6f/david.blend; O=garments/men2_c/unreal/ra/david_body3.png; F=garments/men2_c/unreal/ra/david_face4.png; X=garments/men2_c/export.py; L="['David_Polo','David_Trousers','David_Shoes','David_Badge']";;
 maria) S=S82$2; D=$PWD/garments/cardigan/s82$2; I=garments/cardigan/s82zm/outfit.blend; O=garments/cardigan/s82zm/body.png; F=garments/cardigan/s82zm/face4.png; X=garments/cardigan/export.py; L="['Maria_Cardigan','Maria_Blouse','Maria_Trousers','Maria_Shoes']";;
 garden) S=SG$2; D=$PWD/garments/gardener_c/unreal/$2; I=garments/gardener_c/unreal/h/gardener.blend; O=garments/gardener_c/unreal/h/body.png; F=garments/gardener_c/unreal/h/face4.png; X=garments/gardener_c/export.py; L="['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes','Enzo_Apron','Enzo_Hat','Enzo_Gloves']";;
esac
if [ -z "$IMPONLY" ]; then
mkdir -p $D /tmp/s15/nd_$1; cp $F $D/face4.png; OLD=$O MARGIN=${MARGIN:-.016} $PY garments/masks.py $1 $N $D/face4.png /tmp/s15/nd_$1; cp /tmp/s15/nd_$1/body_d.png $D/body.png
[ $1 = maria ] && $PY garments/neckmask.py $N $D ${NW:-.055} | cut -c1-200
./garments/seen.sh $1 $N nd_$1 & ${=BL} -P garments/drapeback.py -- $PWD/$I $N $D/outfit.blend 2>&1 | grep -E "rror|line [0-9]"; ${=BL} -P $X -- $D/outfit.blend $D 2>&1 | grep -E "rror|line [0-9]"; wait; ls $D
fi
[ -n "$IMP$IMPONLY" ] && ./garments/impset.sh $S $D "$L" "[]" body.png face4.png | tail -1
