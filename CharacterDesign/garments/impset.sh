#!/bin/zsh
# impset.sh SET FOLDER "[files]" "[(png,name,kind),..]" [body.png] [face.png] : import an outfit, wait for the result
cd /path/to/CharacterDesign
./ue.sh "import runpy
runpy.run_path('$PWD/garments/import.py')['outfit']('$1','$2',$3,{'Body':'${5:-body.png}','Face':'${6:-face.png}'},${4:-[]})" >/dev/null
for i in $(seq 60); do grep -q DONE /tmp/wg_garments.log 2>/dev/null && break; sleep 1; done; cat /tmp/wg_garments.log
