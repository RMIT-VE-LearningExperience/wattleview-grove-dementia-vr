#!/bin/zsh
# ready.sh NAME SET SOLE_CM : place, look, hair, clothes and masks of one person, ready for motion.py
cd /path/to/CharacterDesign; mkdir -p /tmp/star3
./ue.sh "import studio
if studio.find_actor('Studio_Key') is None: studio.build(new_level=True)" | grep -E "rror"

./motion/open.sh $1 | grep "True" || { echo "OPEN FAILED"; exit 1; }
NOFRONT=1 ./dress.sh $1 R1_$1 "$(cat looks/$1.txt)" "('front_face',)" | grep -E "GROOMS|rror|WARN"; ./idle.sh $1 $2 $3 R1_$1 "('front_body',)"
[ -n "$BRUISE" ] && ./ue.sh "import runpy; runpy.run_path('$PWD/garments/bruise/on.py')['put']('$1','$BRUISE')" | grep BRUISE; ./mem.sh
