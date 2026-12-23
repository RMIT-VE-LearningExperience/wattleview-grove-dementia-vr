#!/bin/zsh
# hairin.sh VERSION WIDTH "colour" : import the hair and capture Enzo
cd /path/to/CharacterDesign; D=$PWD/garments/hair; : > /tmp/wg_hair.log
./ue.sh "import runpy; runpy.run_path('$D/importhair.py')['go']('Hair_Enzo_v$1','$D/data/hairE$1.abc',$2)" >/dev/null; for i in $(seq 90); do grep -q DONE /tmp/wg_hair.log && break; sleep 1; done; grep -iE "error|Trace|ITEM" /tmp/wg_hair.log | cut -c1-200
