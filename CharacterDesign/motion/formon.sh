#!/bin/zsh
# formon.sh NAME [LABEL] : corrected wrist form (motion/forms/NAME.json) on the placed person, for this session; see formon.py
cd /path/to/CharacterDesign; [ -f motion/forms/$1.json ] || { echo "no form for $1"; exit 0; }
./ue.sh "import runpy,traceback
try: runpy.run_path('$PWD/motion/formon.py')['on']('${2:-$1_R1}','$PWD/motion/forms/$1.json',${NEW:-False})
except Exception: print(traceback.format_exc()[-900:])" | grep -vE '^$'
