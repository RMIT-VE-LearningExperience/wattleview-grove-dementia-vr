#!/bin/zsh
# pack_m.sh LETTER : the gardener with the motion weights (work_m) -> unreal/LETTER -> import as SG<LETTER> (NOIMP=1: files only). The approved set SGd stays.
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; D=$PWD/unreal/$1; mkdir -p $D; cp ../gardener/unreal/d/{body,face}.png $D/
if [ -z "$IMPONLY" ]; then
W=(); for p in Shirt Trousers Shoes Apron Hat Gloves; do f=work/Enzo_$p.npz; [ -f work_m/Enzo_$p.npz ] && f=work_m/Enzo_$p.npz; W+=($f); done; echo $W
$B -b --factory-startup -P build.py -- enzo_base.blend $D/g0.blend $W 2>&1 | grep -E "rror|line"; $B -b --factory-startup -P neckfix.py -- $D/g0.blend $D/g1.blend 2>&1 | grep -E "rror"; $B -b --factory-startup -P rebone.py -- $D/g1.blend $D/gardener.blend work/GA.json 2>&1 | grep -E "^Q|rror|line"; $B -b --factory-startup -P export.py -- $D/gardener.blend $D 2>&1 | grep -E "rror"
fi
[ -n "$NOIMP" ] || ../impset.sh SG$1 $D "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes','Enzo_Apron','Enzo_Hat','Enzo_Gloves']" "[]" body.png $([ -f $D/face4.png ] && echo face4.png || echo face.png) | grep -E "rror|None|DONE|False"
