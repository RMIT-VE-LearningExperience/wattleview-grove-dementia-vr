#!/bin/zsh
# assess.sh TAKE : contact sheets of /tmp/assess/TAKE -> TAKE_body.jpg, TAKE_near.jpg, TAKE_later.jpg
P=~/Documents/Unreal-Projects/_facefit/.venv/bin/python; S=~/Documents/Unreal-Projects/_facefit/sheet.py; D=/tmp/assess/$1; O=/tmp/assess/$1
$P $S ${O}_body.jpg 3 640 $D/0_*_body*.png & $P $S ${O}_near.jpg 4 500 $D/0_*_{face,face45,upper,upperback,arm_r,armback_r,arm_l,armback_l}.png & $P $S ${O}_near2.jpg 4 500 $D/0_*_{hand_r,hand2_r,hand_l,hand2_l,belt,beltside,hips,feet}.png & $P $S ${O}_later.jpg 5 400 $D/[12]_*.png & wait
