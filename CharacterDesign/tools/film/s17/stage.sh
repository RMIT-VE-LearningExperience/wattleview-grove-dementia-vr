cd /path/to/CharacterDesign
./motion/ready.sh Enzo_Q SErc 2.5 | tail -2
KEEP=Enzo_Q ./motion/open.sh Maria40_P | tail -1
KEEP=Enzo_Q NOFRONT=1 ./dress.sh Maria40_P R1_Maria40_P "$(cat looks/Maria40_P.txt)" "('front_face',)" | tail -2
echo PERSONS READY
