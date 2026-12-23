#!/bin/zsh
# go.sh SET DIR TAG BRUISE : build, import, dress, capture
cd /path/to/CharacterDesign
./garments/cardigan/fin82.sh $1 $2 | grep -E "band|rror|line [0-9]"
./garments/impset.sh $1 $PWD/garments/cardigan/$2 "['Maria_Cardigan','Maria_Blouse','Maria_Trousers','Maria_Shoes']" "[]" | tail -1
if [ -f garments/bruise/body_bc_bruise$4.png ] && [ ! -f Content/Stage1/Skin/T_Maria82_Body_Bruise$4.uasset ]; then echo > /tmp/star5/imp.log
./ue.sh "import runpy; runpy.run_path('$PWD/garments/bruise/on.py')['imp']('$PWD/garments/bruise/body_bc_bruise$4.png','T_Maria82_Body_Bruise$4')" >/dev/null; for i in $(seq 30); do grep -q "OK\|ERR" /tmp/star5/imp.log && break; sleep 1; done; cat /tmp/star5/imp.log; echo; fi
BRUISE=T_Maria82_Body_Bruise$4 ./full.sh Maria82_A8 $1 "stoop=9,neck=6,sole=2.49,abd=15" $3 "('front_body','three_quarter_body','profile_body','back_body','forearm_r','back_face','armpit')" 2>&1 | grep -E "BRUISE|rror"
P=Captures/persons/$3; python3 _tools/g.py /tmp/star5/b.jpg 500 900 4 ${P}_{front,three_quarter,profile,back}_body.png & python3 _tools/g.py /tmp/star5/k.jpg 800 800 2 ${P}_forearm_r.png ${P}_back_face.png & wait; ./mem.sh
