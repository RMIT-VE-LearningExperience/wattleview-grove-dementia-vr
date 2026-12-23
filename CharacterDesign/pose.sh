#!/bin/zsh
# pose.sh NAME "stoop=..,neck=..,.." : build the calm standing pose of the placed character (stand_calc.py) and put it in the pose. First use after a placement only (the character must be in the rest pose).
cd /path/to/CharacterDesign; U(){ ./ue.sh "import runpy,traceback
try: runpy.run_path('$PWD/garments/stand.py')['$1']('$2')
except Exception: print(traceback.format_exc())"; }
U dumpref $1; python3 garments/stand_calc.py $1 "$2" && U write $1; sleep 1.5; U fix $1; U write2 $1; sleep 1.5; U check $1   # the second line must say an error near 0
