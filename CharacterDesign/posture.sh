#!/bin/zsh
# posture.sh NAME "hip=..,s1=..,.." TAG ["(views)"] : idle pose + posture correction (garments/posture_calc.py) + pictures. The person must be dressed (ready.sh).
cd /path/to/CharacterDesign; U(){ ./ue.sh "import runpy,traceback
m=runpy.run_path('$PWD/garments/posture.py')
try: m['$1']('$2'${3:+,$3})
except Exception: print(traceback.format_exc())" | grep -E "DUMP|OFFSET|rror"; }
mkdir -p /tmp/star3
if [ ! -f /tmp/star3/$1.idle.json ]; then U idle $1; sleep 1.2; U dump $1; fi
python3 garments/posture_calc.py $1 "$2" || exit 1
U write $1; sleep .9; U fix $1; U write $1 1; sleep .9; U fix $1 1; sleep .5
V="('front_body','three_quarter_body','profile_body')"; [ -n "$4" ] && V="$4"
./ue.sh "import studio
studio.capture('$1','warm','$PWD/Captures/persons',only=('front_body',)); print(studio.capture('$1','$3','$PWD/Captures/persons',only=$V))" | tail -1
