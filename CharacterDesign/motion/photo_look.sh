# photo_look.sh NAME.. : face look and hair again (looks/NAME.txt), then use photo16.sh
echo "STOP: this script closed the editor on the staged persons. Use photo_restart.sh"; exit 1
cd /path/to/CharacterDesign
for n in $@; do KEEP=$([ $n = Enzo_Q ] && echo Maria40_P || echo Enzo_Q) NOFRONT=1 ./dress.sh $n R1_$n "$(cat looks/$n.txt)" "('front_face',)" | tail -1; done
