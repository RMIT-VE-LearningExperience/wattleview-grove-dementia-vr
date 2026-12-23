#!/bin/zsh
# pack.sh LETTER : parts -> blend -> gardener's bones -> FBX -> import as SG<LETTER>
cd ${0:a:h}; B=/Applications/Blender.app/Contents/MacOS/Blender; D=$PWD/unreal/$1; mkdir -p $D; cp -n unreal/a/{body,face}.png $D/ 2>/dev/null
$B -b --factory-startup -P build.py -- enzo_base.blend $D/g0.blend work/Enzo_{Shirt,Trousers,Shoes,Apron,Hat,Gloves}.npz 2>&1 | grep -E "rror|line"; $B -b --factory-startup -P neckfix.py -- $D/g0.blend $D/g1.blend 2>&1 | grep -E "rror"; $B -b --factory-startup -P rebone.py -- $D/g1.blend $D/gardener.blend work/GA.json 2>&1 | grep -E "^Q|rror|line"; $B -b --factory-startup -P export.py -- $D/gardener.blend $D 2>&1 | grep -E "rror"
T=$PWD/tex; TX="[$(for n in ${=2}; do for k in Colour:C NormalDX:N Surface:M; do echo -n "('$T/${n}_${k%:*}.png','${n}_${k%:*}','${k#*:}'),"; done; done)]"
../impset.sh SG$1 $D "['Enzo_Shirt','Enzo_Trousers','Enzo_Shoes','Enzo_Apron','Enzo_Hat','Enzo_Gloves']" "$TX" | grep -E "rror|None|DONE|False"
